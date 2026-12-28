"""Thí nghiệm riêng với ảnh mặt tiền và thuộc tính của cùng một căn nhà."""
import json
from io import BytesIO
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import numpy as np
import torch
from catboost import CatBoostRegressor
from PIL import Image
from sklearn.linear_model import Lasso, Ridge
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, r2_score
from sklearn.model_selection import train_test_split
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "houses.zip"
SOURCE = "https://codeload.github.com/emanhamed/Houses-dataset/zip/5e148219500558089cf5cf121b626b17fdde9b92"
WEIGHTS = ROOT / "models/houses_cnn.pt"


def photo(file):
    with Image.open(file) as image:
        pixels = np.array(image.convert("RGB").resize((48, 48)))
    return torch.from_numpy(pixels).permute(2, 0, 1).float() / 255


class HouseCNN(nn.Module):
    def __init__(self, num_features):
        super().__init__()
        self.image = nn.Sequential(
            nn.Conv2d(3, 8, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(8, 16, kernel_size=3), nn.ReLU(), nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
        )
        self.price = nn.Sequential(nn.Linear(num_features + 16, 32), nn.ReLU(), nn.Linear(32, 1))

    def forward(self, table, images):
        combined = torch.cat([table, self.image(images)], dim=1)
        return self.price(combined).squeeze(1)


def features(rows, stats):
    # Chuẩn hóa 3 số đo và mã hóa mỗi zipcode thành một cột 0/1.
    values = (rows[:, :3] - stats["mean"]) / stats["std"]
    zipcodes = rows[:, 3:4] == stats["zipcodes"]
    return torch.cat([values, zipcodes], dim=1)


def train():
    if not ARCHIVE.exists():
        print("Đang tải Houses Dataset...")
        temp = ARCHIVE.with_suffix(".part")
        urlretrieve(SOURCE, temp)
        temp.replace(ARCHIVE)

    with ZipFile(ARCHIVE) as archive:
        folder = archive.namelist()[0] + "Houses Dataset/"
        rows = torch.tensor(np.loadtxt(archive.open(folder + "HousesInfo.txt")), dtype=torch.float32)
        # Dòng thứ i trong HousesInfo.txt ứng với i_frontal.jpg, đếm từ 1.
        images = torch.stack([
            photo(BytesIO(archive.read(folder + f"{i}_frontal.jpg")))
            for i in range(1, len(rows) + 1)
        ])

    train_ids, test_ids = train_test_split(np.arange(len(rows)), test_size=0.2, random_state=42)
    train_rows = rows[train_ids]
    stats = {
        "mean": train_rows[:, :3].mean(0),
        "std": train_rows[:, :3].std(0),
        "zipcodes": train_rows[:, 3].unique(),
        "log_mean": train_rows[:, 4].log().mean(),
    }
    x = features(rows, stats)
    prices = rows[:, 4]
    target = prices.log() - stats["log_mean"]
    results = {}

    def evaluate(name, prediction):
        actual = prices[test_ids].numpy()
        results[name] = {
            "MAE": round(float(mean_absolute_error(actual, prediction)), 2),
            "MAPE_pct": round(float(mean_absolute_percentage_error(actual, prediction)) * 100, 2),
            "R2": round(float(r2_score(actual, prediction)), 4),
        }

    for name, model in {
        "Ridge": Ridge(),
        "Lasso": Lasso(alpha=0.001),
        "CatBoost": CatBoostRegressor(iterations=200, random_seed=42, thread_count=2,
                                      verbose=False, allow_writing_files=False),
    }.items():
        model.fit(x[train_ids].numpy(), target[train_ids].numpy())
        pred = model.predict(x[test_ids].numpy())
        evaluate(name, np.exp(pred + stats["log_mean"].item()))

    torch.manual_seed(42)
    torch.set_num_threads(2)
    net = HouseCNN(x.shape[1])
    optimizer = torch.optim.Adam(net.parameters(), lr=0.005)
    loss_fn = nn.MSELoss()
    for _ in range(40):
        for batch in torch.tensor(train_ids)[torch.randperm(len(train_ids))].split(32):
            loss = loss_fn(net(x[batch], images[batch]), target[batch])
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

    net.eval()
    with torch.no_grad():
        pred = net(x[test_ids], images[test_ids]) + stats["log_mean"]
        evaluate("Tabular + CNN", pred.exp().numpy())
    torch.save({"weights": net.state_dict(), "stats": stats}, WEIGHTS)
    report = {"train": len(train_ids), "test": len(test_ids), "results": results}
    WEIGHTS.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report)


def predict(file, bedrooms, bathrooms, area, zipcode):
    checkpoint = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
    stats = checkpoint["stats"]
    row = torch.tensor([[bedrooms, bathrooms, area, zipcode]], dtype=torch.float32)
    x = features(row, stats)
    net = HouseCNN(x.shape[1])
    net.load_state_dict(checkpoint["weights"])
    net.eval()
    with torch.no_grad():
        return (net(x, photo(file).unsqueeze(0)) + stats["log_mean"]).exp().item()


if __name__ == "__main__":
    train()

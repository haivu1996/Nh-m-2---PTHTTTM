"""Vẽ hai sơ đồ trong chương 2 bằng Matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

CHARTS_DIR = Path(__file__).resolve().parents[1] / "outputs" / "charts"


def diagram(rows, filename):
    """Mỗi cột là một luồng. Đọc các bước từ trên xuống."""
    fig, ax = plt.subplots(figsize=(10, 1.28 * len(rows)))
    ax.set_xlim(0, 2)
    ax.set_ylim(0, len(rows))
    ax.axis("off")
    for i, row in enumerate(rows):
        y = len(rows) - i - 0.5
        for j, (title, detail) in enumerate(row):
            x = j + 0.5
            dark, light = [("#1B365D", "#EDF3FB"), ("#00615C", "#EAF7F3")][j]
            box = FancyBboxPatch((x - .475, y - .35), .95, .7, boxstyle="round,pad=0.01,rounding_size=0.04",
                                 fc=dark if i == 0 else light, ec=dark, lw=1.4)
            ax.add_patch(box)
            ax.text(x, y + .125, title, ha="center", va="center", fontsize=15, weight="bold",
                    color="white" if i == 0 else dark)
            ax.text(x, y - .14, detail, ha="center", va="center", fontsize=12.5,
                    color="white" if i == 0 else "#172E41")
            if i:
                ax.annotate("", xy=(x, y + .37), xytext=(x, y + .64),
                            arrowprops=dict(arrowstyle="-|>", color=dark, lw=1.8, mutation_scale=14))
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(CHARTS_DIR / filename, dpi=180, bbox_inches="tight", pad_inches=.03)
    plt.close(fig)


def generate_workflow_diagram():
    diagram([
        (("King County", "Giao dịch và tọa độ"), ("Houses Dataset", "Thuộc tính và ảnh mặt tiền")),
        (("Làm sạch dữ liệu", "Giữ lần bán gần nhất của từng căn"), ("Ghép dữ liệu", "Dòng i ứng với ảnh i_frontal.jpg")),
        (("Tạo đặc trưng", "Diện tích, vị trí, tuổi nhà…"), ("Kết hợp hai đầu vào", "Thông tin nhà và đặc trưng ảnh CNN")),
        (("Đánh giá trên King County", "So sánh các cấu hình hồi quy"), ("Đánh giá trên Houses", "So sánh với Ridge, Lasso và CatBoost")),
    ], "00_system_workflow.png")


def generate_architecture_diagram():
    diagram([
        (("Cập nhật King County", "Dịch vụ trainer trong Docker Compose"), ("Tra cứu trên web", "Dịch vụ web trong Docker Compose")),
        (("Scrapy và Python", "Tải CSV, xử lý và huấn luyện"), ("Streamlit", "Nhận thông số nhà hoặc ảnh mặt tiền")),
        (("Kiểm tra phiên bản", "R² > 0,88 và MAPE < 15%"), ("Đọc mô hình", "XGBoost theo phiên bản hoặc CNN có sẵn")),
        (("Thư mục dùng chung runs/", "Chỉ đổi current.txt khi đạt cả hai ngưỡng"), ("Kết quả tra cứu", "Giá dự đoán, bản đồ và lịch sử chạy")),
    ], "00_system_architecture.png")


if __name__ == "__main__":
    generate_workflow_diagram()
    generate_architecture_diagram()

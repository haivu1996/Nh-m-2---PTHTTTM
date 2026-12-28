"""Kiểm tra nhanh các chức năng cần cho buổi demo."""
from io import BytesIO
from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest

from houses_cnn import predict

app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60)
app.run()
assert not app.exception and not app.error, (app.exception, app.error)
assert len(app.tabs) == 3
assert "heatLayer" in app.get("iframe")[0].proto.srcdoc
assert {"Lasso Regression", "CatBoost"} <= set(app.dataframe[1].value["Mô hình"])


def prediction():
    return next(m.value for m in app.markdown if 'class="prediction-price"' in m.value)


initial = prediction()
app.number_input[0].set_value(3000).run()
assert not app.exception and prediction() != initial
app.checkbox[-1].check().run()
assert not app.exception and not app.get("iframe")

# Kiểm tra định dạng ảnh đầu vào, không dùng ảnh thử này để đánh giá sai số.
photo = BytesIO()
Image.new("RGB", (48, 48)).save(photo, format="PNG")
assert predict(photo, 4, 3, 2500, 85255) > 0
print("OK: định giá, bản đồ, chế độ ngoại tuyến, bảng mô hình và CNN")

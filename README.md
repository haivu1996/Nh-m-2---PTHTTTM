# Đề tài 11: Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường
*(Automated Real Estate Valuation & Market Trend Analysis)*

**Môn học:** Phát triển Hệ thống Thông minh  
**Nhóm thực hiện:**
- **Vũ Hoàng Hải** — `K25DTCN286` *(Trưởng nhóm — 50%: Điều phối, kiến trúc hệ thống, tiền xử lý, tạo đặc trưng, huấn luyện & tối ưu XGBoost, Notebook thực nghiệm & bản đồ phân vùng 70 khu vực)*
- **Vũ Mai Anh** — `K23DTCN328` *(Thành viên — 30%: Bổ sung Lasso/CatBoost, thí nghiệm CNN ảnh mặt tiền, quy trình MLOps, Docker, kiểm thử tự động & GitHub Actions CI/CD)*
- **Nguyễn Văn Hải** — `B24DTCN027` *(Thành viên — 20%: Khảo sát dữ liệu gốc, phân tích khám phá EDA & xu hướng thị trường, kiểm thử kịch bản định giá theo phân khúc, biên tập Kế hoạch & Báo cáo cuối khóa)*

## Chạy demo

Với Docker, chạy `docker compose up --build` rồi mở http://localhost:8501. Nếu dùng Python 3.12 trên Linux x86-64, tạo môi trường một lần bằng các lệnh sau.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Khi đã có môi trường, chỉ cần chạy `.venv/bin/python -m streamlit run app.py`. Các mô hình trong `models/` đã huấn luyện sẵn.

1. **Định giá** — Đổi diện tích hoặc mã ZIP. XGBoost sử dụng 32 đặc trưng để dự đoán giá nhà ở King County giai đoạn 2014–2015. MAPE 11,22% là kết quả kiểm thử với tọa độ gốc. Khi nhập ZIP, web ước tính vị trí bằng tọa độ trung bình của vùng.
2. **Xu hướng** — Xem giá theo tháng, phóng to bản đồ Folium và trỏ vào chấm để xem giá trung vị của mã ZIP. Bản đồ nhiệt dùng giá làm trọng số, các điểm gần nhau có thể cộng dồn. Khi mất mạng, chọn biểu đồ tọa độ.
3. **Thử ảnh** — Trong tab định giá, mở phần thử ảnh và tải [ảnh mặt tiền số 118](https://raw.githubusercontent.com/emanhamed/Houses-dataset/master/Houses%20Dataset/118_frontal.jpg) lên. Các trường nhập có sẵn thông số căn này. Mô hình dự đoán khoảng 590.416 USD, giá ghi nhận 485.000 USD. Đây là một trong 107 căn kiểm thử.
4. **Hiệu năng** — So sánh các mô hình trong từng bảng. MAPE là trung bình phần trăm sai số tuyệt đối, càng thấp càng tốt. Hai bảng dùng hai tập dữ liệu khác nhau.

## Cập nhật mô hình King County

Chạy `.venv/bin/python src/pipeline.py` để dùng CSV có sẵn hoặc thêm `--download` để Scrapy tải lại [CSV King County](https://github.com/jmatth11/King-County-House-Data-Set/blob/master/kc_house_data.csv). Nguồn chứa giao dịch lịch sử. Chạy lại cùng dữ liệu có thể cho cùng kết quả.

- `src/preprocessing.py` làm sạch dữ liệu và tạo đặc trưng. `src/train_and_eda.py` huấn luyện 8 cấu hình, tinh chỉnh XGBoost và đánh giá trên 20% dữ liệu.
- `src/pipeline.py` lưu mỗi lần chạy vào `runs/<thời gian UTC>/`. Mô hình phục vụ là XGBoost tinh chỉnh. Khi R² > 0,88 và MAPE < 15%, pipeline đổi `runs/current.txt` để web đọc phiên bản mới. Tải lại trang và mở lịch sử ở tab hiệu năng. Khi huấn luyện lỗi hoặc điểm chưa đạt, web giữ phiên bản trước.
- Để quay lại phiên bản đạt trước đó, ghi tên thư mục của phiên bản vào `runs/current.txt`. Đổi tên tệp này để quay về mô hình gốc trong `models/`.
- Muốn tự động hóa trên máy local, chạy `docker compose --profile auto up --build`. Dịch vụ trainer tải CSV và chạy pipeline ngay khi khởi động, sau đó lặp lại sau mỗi 7 ngày trong khi dịch vụ chạy. Dừng bằng `docker compose --profile auto down`.
- GitHub Actions kiểm thử ứng dụng khi push hoặc mở pull request. Lịch thứ Hai và nút Run workflow chạy thêm pipeline, kiểm tra web với phiên bản mới và lưu kết quả trên GitHub trong 14 ngày. Laptop sử dụng thư mục `runs/` của máy.
- Dùng `.venv/bin/python src/check_app.py` để kiểm thử nhanh. Bảng trên web lấy từ `pipeline_summary.json` của phiên bản đang dùng. Notebook cũ là thí nghiệm riêng với 38 đặc trưng.

## Thí nghiệm ảnh và dữ liệu bảng

King County thiếu ảnh tương ứng. Nhóm dùng thêm [Houses Dataset của Ahmed và Moustafa (2016)](https://github.com/emanhamed/Houses-dataset), theo [House Price Estimation from Visual and Textual Features](https://doi.org/10.5220/0006040700620068).

Chạy `.venv/bin/python src/houses_cnn.py` để tải dữ liệu và huấn luyện lại phần ảnh trên CPU. Dòng thứ i ghép với ảnh i_frontal.jpg. Ridge, Lasso, CatBoost và Tabular + CNN dùng chung 428 căn huấn luyện và 107 căn kiểm thử. CNN trích đặc trưng ảnh mặt tiền rồi ghép với số phòng ngủ, phòng tắm, diện tích và mã ZIP để dự đoán giá. Kết quả lưu trong `models/houses_cnn.json`, trọng số ở `models/houses_cnn.pt`.

# Đề tài 11: Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường
*(Automated Real Estate Valuation & Market Trend Analysis)*

**Môn học:** Phát triển Hệ thống Thông minh  
**Nhóm thực hiện:**
- **Vũ Hoàng Hải** — `K25DTCN286`
- **Vũ Mai Anh** — `K23DTCN328`

## Cấu trúc dự án

```
PTTKHTTM/
├── kc_house_data.csv                           # Dữ liệu giao dịch nhà ở King County
├── src/
│   ├── preprocessing.py                        # Làm sạch dữ liệu & Feature Engineering (32 đặc trưng)
│   ├── train_and_eda.py                        # EDA, phân tích xu hướng, huấn luyện & so sánh 6 mô hình
│   └── generate_diagrams.py                    # Tạo sơ đồ quy trình & sơ đồ kiến trúc hệ thống
├── app.py                                      # Ứng dụng Web Streamlit (Định giá & Phân tích thị trường)
├── generate_report.py                          # Tạo báo cáo Word (.docx) theo đúng mẫu môn học
├── Bao_Cao_Du_An_Cuoi_Khoa_De_Tai_11.docx      # Báo cáo dự án cuối khóa hoàn chỉnh
├── models/                                     # Mô hình đã huấn luyện (.joblib) & thống kê JSON/CSV
├── outputs/charts/                             # Các biểu đồ EDA, mô hình & sơ đồ hệ thống
└── requirements.txt
```

## Hướng dẫn chạy

1. **Cài đặt thư viện (nếu cần):**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Chạy pipeline EDA, huấn luyện mô hình & tạo sơ đồ:**
   ```powershell
   python src/train_and_eda.py
   python src/generate_diagrams.py
   ```

3. **Khởi chạy ứng dụng Web Streamlit:**
   ```powershell
   streamlit run app.py
   ```

4. **Xuất lại file báo cáo Word (.docx):**
   ```powershell
   python generate_report.py
   ```

"""Tạo kế hoạch đề tài 11 theo mẫu của học phần."""
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DOCX = BASE_DIR / "Ke_Hoach_Du_An_De_Tai_11.docx"

BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_NAVY = RGBColor(0x1B, 0x36, 0x5D)


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=110, bottom=110, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def add_lines_to_cell(cell, lines: list[tuple[str, str]], align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    cell.text = ""
    for idx, (bold_prefix, text) in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4 if idx < len(lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.12
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.bold = True
            rb.font.name = "Times New Roman"
            rb.font.size = Pt(12.5)
            rb.font.color.rgb = BLACK
        if text:
            r = p.add_run(text)
            r.font.name = "Times New Roman"
            r.font.size = Pt(12.5)
            r.font.color.rgb = BLACK


def build_project_plan():
    doc = Document()
    doc.core_properties.title = "Đề tài 11 · Kế hoạch dự án"
    doc.core_properties.author = "Vũ Hoàng Hải, Vũ Mai Anh, Nguyễn Văn Hải"

    # Căn lề chuẩn văn bản Việt Nam (Nghị định 30/2020/NĐ-CP)
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.0)
        add_page_number_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(13)
    normal_style.font.color.rgb = BLACK

    # Quốc hiệu / Tiêu đề đầu trang chuẩn văn bản Việt Nam
    p_qh = doc.add_paragraph()
    p_qh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_qh.paragraph_format.space_after = Pt(2)
    r_qh = p_qh.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM")
    r_qh.bold = True
    r_qh.font.name = "Times New Roman"
    r_qh.font.size = Pt(13)

    p_tn = doc.add_paragraph()
    p_tn.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tn.paragraph_format.space_after = Pt(2)
    r_tn = p_tn.add_run("Độc lập - Tự do - Hạnh phúc")
    r_tn.bold = True
    r_tn.font.name = "Times New Roman"
    r_tn.font.size = Pt(13.5)

    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.paragraph_format.space_after = Pt(14)
    r_line = p_line.add_run("───────────────")
    r_line.font.name = "Times New Roman"
    r_line.font.size = Pt(12)

    p_mon = doc.add_paragraph()
    p_mon.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mon.paragraph_format.space_after = Pt(4)
    r_mon = p_mon.add_run("PHÁT TRIỂN CÁC HỆ THỐNG THÔNG MINH")
    r_mon.bold = True
    r_mon.font.name = "Times New Roman"
    r_mon.font.size = Pt(14)
    r_mon.font.color.rgb = DARK_NAVY

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(16)
    r_title = p_title.add_run("KẾ HOẠCH DỰ ÁN")
    r_title.bold = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = DARK_NAVY

    # Bảng biểu mẫu chuẩn đúng các đề mục người dùng yêu cầu
    rows_spec = [
        ("Môn học", [("", "Phát triển các hệ thống thông minh (INT14151)")]),
        ("Tên nhóm", [("", "Nhóm Đề tài 11")]),
        ("Thành viên", [
            ("Vũ Hoàng Hải ", "· K25DTCN286 · Trưởng nhóm"),
            ("Vũ Mai Anh ", "· K23DTCN328"),
            ("Nguyễn Văn Hải ", "· B24DTCN027"),
        ]),
        ("Tên đề tài", [("Đề tài 11. ", "Hệ thống định giá bất động sản và phân tích xu hướng thị trường")]),
        ("Mục tiêu", [
            ("Định giá. ", "Ước tính giá nhà tại King County. Mục tiêu trên tập kiểm thử là R² > 0,88 và MAPE < 15%."),
            ("Phân tích. ", "Theo dõi giá trung vị và số giao dịch theo tháng, so sánh các khu vực trên bản đồ nhiệt."),
            ("Thử nghiệm ảnh. ", "Đánh giá khả năng dự đoán khi kết hợp ảnh mặt tiền với thông tin căn nhà."),
        ]),
        ("Tóm tắt", [
            ("", "Người dùng nhập thông tin nhà để xem giá ước tính và so sánh với khu vực. Hệ thống sẽ lưu kết quả từng lần huấn luyện và chỉ cập nhật mô hình King County khi đạt cả hai ngưỡng."),
        ]),
        ("Phương pháp", [
            ("King County. ", "Dùng Scrapy tải tệp CSV, giữ giao dịch mới nhất mỗi căn và tạo 32 đặc trưng. Chia dữ liệu 80/20 và so sánh 8 cấu hình gồm hồi quy tuyến tính, Ridge, Lasso, Random Forest, Gradient Boosting, CatBoost và hai cấu hình XGBoost."),
            ("Houses. ", "Ghép ảnh mặt tiền theo số thứ tự căn. So sánh Ridge, Lasso, CatBoost và mạng kết hợp dữ liệu bảng với CNN trên cùng 107 căn kiểm thử."),
        ]),
        ("Dữ liệu", [
            ("King County. ", "21.613 giao dịch tại bang Washington, Hoa Kỳ, từ tháng 5/2014 đến tháng 5/2015. Dữ liệu có giá, tọa độ, diện tích và thông tin công trình."),
            ("Houses Dataset. ", "535 căn của Ahmed và Moustafa (2016). Mỗi căn dùng một ảnh mặt tiền, số phòng ngủ, số phòng tắm, diện tích, mã ZIP và giá bán. Hai nguồn được đánh giá riêng."),
        ]),
        ("Đầu ra mong muốn đạt được", [
            ("Ứng dụng. ", "Website Streamlit chạy bằng Docker Compose, có chức năng định giá, tải ảnh, bản đồ nhiệt Folium và bảng đánh giá."),
            ("Vận hành. ", "Quy trình ETL và MLOps có lịch chạy 7 ngày, lịch sử phiên bản và cơ chế giữ mô hình cũ khi lần chạy mới không đạt. GitHub Actions thực hiện kiểm thử tự động."),
            ("Tài liệu. ", "Báo cáo Word, sơ đồ, bảng kết quả theo từng bộ dữ liệu, mã nguồn và hướng dẫn chạy thử."),
        ]),
        ("Vai trò của từng thành viên", [
            ("Vũ Hoàng Hải (50%). ", "Điều phối chung, thiết kế kiến trúc hệ thống, xử lý dữ liệu, tạo đặc trưng, xây dựng mô hình cơ sở, tinh chỉnh XGBoost, phát triển sổ tay thực nghiệm và tích hợp định giá, bản đồ phân vùng 70 khu vực trên web."),
            ("Vũ Mai Anh (30%). ", "Bổ sung Lasso, CatBoost, thí nghiệm CNN ảnh mặt tiền và giao diện tải ảnh. Xây dựng quy trình MLOps, đóng gói Docker, GitHub Actions và kiểm thử tự động."),
            ("Nguyễn Văn Hải (20%). ", "Khảo sát dữ liệu gốc, thực hiện phân tích khám phá (EDA) và tổng hợp xu hướng thị trường, kiểm thử kịch bản định giá thực tế theo phân khúc và hoàn thiện kế hoạch, báo cáo dự án."),
        ]),
        ("Tóm tắt lịch trình", [
            ("Tuần 1. ", "Khảo sát hai nguồn dữ liệu và chốt tiêu chí đánh giá."),
            ("Tuần 2. ", "Làm sạch, tạo đặc trưng và phân tích xu hướng."),
            ("Tuần 3. ", "Huấn luyện và so sánh mô hình trên từng bộ dữ liệu."),
            ("Tuần 4. ", "Tích hợp web, ảnh, bản đồ và quy trình cập nhật."),
            ("Tuần 5. ", "Kiểm thử bằng Docker, hoàn thiện báo cáo và chuẩn bị bảo vệ."),
        ]),
    ]

    table = doc.add_table(rows=len(rows_spec), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Kẻ khung bảng chuẩn mực, sắc nét (đen/xám đậm trang trọng)
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="8" w:color="000000"/>'
        '<w:left w:val="single" w:sz="8" w:color="000000"/>'
        '<w:right w:val="single" w:sz="8" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="555555"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="555555"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)

    col_w_left = Cm(4.2)
    col_w_right = Cm(11.8)

    table.autofit = False
    table.columns[0].width = col_w_left
    table.columns[1].width = col_w_right
    for row, (label, content_lines) in zip(table.rows, rows_spec):
        prevent_row_split(row)
        c_left, c_right = row.cells[0], row.cells[1]
        c_left.width = col_w_left
        c_right.width = col_w_right

        set_cell_shading(c_left, "F2F4F8")
        set_cell_shading(c_right, "FFFFFF")
        set_cell_margins(c_left, 100, 100, 130, 120)
        set_cell_margins(c_right, 100, 100, 140, 130)
        c_left.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        c_right.vertical_alignment = WD_ALIGN_VERTICAL.TOP

        c_left.text = ""
        pl = c_left.paragraphs[0]
        pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pl.paragraph_format.space_before = Pt(0)
        pl.paragraph_format.space_after = Pt(0)
        pl.paragraph_format.line_spacing = 1.2
        rl = pl.add_run(label)
        rl.bold = True
        rl.font.name = "Times New Roman"
        rl.font.size = Pt(12.5)
        rl.font.color.rgb = BLACK

        add_lines_to_cell(c_right, content_lines, align=WD_ALIGN_PARAGRAPH.LEFT)

    # Phần ngày tháng và chữ ký chuẩn văn bản Việt Nam
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.keep_together = True
    p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sig.paragraph_format.space_before = Pt(16)
    p_sig.paragraph_format.line_spacing = 1.3
    r_date = p_sig.add_run("Hà Nội, ngày 27 tháng 12 năm 2026\n")
    r_date.italic = True
    r_date.font.name = "Times New Roman"
    r_date.font.size = Pt(12.5)

    r_rep = p_sig.add_run("ĐẠI DIỆN NHÓM THỰC HIỆN\n")
    r_rep.bold = True
    r_rep.font.name = "Times New Roman"
    r_rep.font.size = Pt(12.5)

    r_name = p_sig.add_run("(Ký và ghi rõ họ tên)\n\n\nVũ Hoàng Hải")
    r_name.font.name = "Times New Roman"
    r_name.font.size = Pt(12.5)

    doc.save(str(OUTPUT_DOCX))
    print(f"Đã tạo kế hoạch {OUTPUT_DOCX}")


if __name__ == "__main__":
    build_project_plan()

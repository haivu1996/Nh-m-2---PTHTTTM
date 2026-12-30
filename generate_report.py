"""Tạo báo cáo đề tài 11 từ phiên bản King County trên web và kết quả Houses."""
from datetime import date
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
OUTPUT_DOCX = BASE_DIR / "Bao_Cao_Du_An_Cuoi_Khoa_De_Tai_11.docx"

BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_NAVY = RGBColor(0x1B, 0x36, 0x5D)


def fmt_int(n: float | int) -> str:
    """Định dạng số nguyên theo chuẩn Việt Nam (dấu chấm ngăn cách hàng nghìn)."""
    return f"{int(round(n)):,}".replace(",", ".")


def fmt_dec(n: float, digits: int = 2) -> str:
    """Định dạng số thập phân theo chuẩn Việt Nam (dấu phẩy thập phân)."""
    s = f"{n:,.{digits}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_cover_page_border(section):
    """Tạo khung viền đôi chuẩn bìa báo cáo đại học Việt Nam cho trang bìa."""
    sectPr = section._sectPr
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        '<w:top w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
        '<w:bottom w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
        '<w:left w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
        '<w:right w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
        "</w:pgBorders>"
    )
    sectPr.append(pgBorders)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def add_heading_1(doc: Document, text: str):
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text.upper())
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = DARK_NAVY
    return p


def add_heading_2(doc: Document, text: str):
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = BLACK
    return p


def add_body(doc: Document, text: str, bold_prefix: str = "", indent: bool = True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1.0) if indent else Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.3
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13)
        r0.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = BLACK
    return p


def add_table_caption(doc: Document, caption: str):
    """Theo quy chuẩn Việt Nam, tên bảng đặt phía TRÊN bảng."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(caption)
    r.bold = True
    r.italic = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK
    return p


def add_standard_table(doc: Document, caption: str, headers: list[str], rows: list[list[str]], col_widths_cm: list[float], left_cols=None):
    if caption:
        add_table_caption(doc, caption)

    left_cols = left_cols or {0}
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for column, width in zip(table.columns, col_widths_cm):
        column.width = Cm(width)

    # Viền bảng đen mảnh, sắc nét chuẩn học thuật Việt Nam
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="8" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="666666"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="666666"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)

    # Dòng tiêu đề
    hdr_row = table.rows[0]
    set_row_header(hdr_row)
    prevent_row_split(hdr_row)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.width = Cm(col_widths_cm[i])
        set_cell_shading(cell, "E8EEF5")
        set_cell_margins(cell, 80, 80, 100, 100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.font.color.rgb = BLACK

    # Các dòng dữ liệu
    for r_idx, r_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        prevent_row_split(row)
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            set_cell_shading(cell, "FFFFFF")
            set_cell_margins(cell, 70, 70, 100, 100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in left_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(11.5)
            r.font.color.rgb = BLACK

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(0)
    p_sp.paragraph_format.line_spacing = Pt(3)
    return table


def add_figure(doc: Document, image_path: Path, caption: str, width_cm: float = 14.8):
    """Theo quy chuẩn Việt Nam, tên hình đặt phía DƯỚI hình."""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK


def configure_section_margins(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)


def month_label(record):
    year, month = record["year_month"].split("-")
    return f"{month}/{year}"


def build_report():
    current = BASE_DIR / "runs" / "current.txt"
    version = current.read_text().strip() if current.exists() else None
    folder = BASE_DIR / "runs" / version if version else MODELS_DIR
    charts = folder / "charts" if version else CHARTS_DIR
    version_label = f"lần chạy {version} (UTC)" if version else "bản gốc đi kèm ứng dụng"
    summary = json.loads((folder / "pipeline_summary.json").read_text(encoding="utf-8"))
    clean, eda, mod = summary["cleaning"], summary["eda"], summary["modeling"]
    start = date.fromisoformat(eda["date_min"]).strftime("%d/%m/%Y")
    end = date.fromisoformat(eda["date_max"]).strftime("%d/%m/%Y")
    scores = mod["model_results"]
    best_m = scores[mod["best_model_name"]]
    houses = json.loads((MODELS_DIR / "houses_cnn.json").read_text(encoding="utf-8"))
    total_houses = houses["train"] + houses["test"]
    house_scores = houses["results"]
    cnn, cat = house_scores["Tabular + CNN"], house_scores["CatBoost"]

    doc = Document()
    doc.core_properties.title = "Đề tài 11 · Báo cáo dự án cuối khóa"
    doc.core_properties.author = "Vũ Hoàng Hải, Vũ Mai Anh, Nguyễn Văn Hải"

    # Cấu hình chuẩn văn bản Việt Nam cho Section 1 (Trang bìa có khung viền đôi)
    sec_cover = doc.sections[0]
    configure_section_margins(sec_cover)
    sec_cover.different_first_page_header_footer = True
    add_cover_page_border(sec_cover)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(13)
    normal_style.font.color.rgb = BLACK

    # ==========================================================================
    # TRANG BÌA CHUẨN BÁO CÁO ĐẠI HỌC VIỆT NAM
    # ==========================================================================
    p_mon = doc.add_paragraph()
    p_mon.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mon.paragraph_format.space_before = Pt(42)
    p_mon.paragraph_format.space_after = Pt(4)
    r = p_mon.add_run("PHÁT TRIỂN CÁC HỆ THỐNG THÔNG MINH · INT14151")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = DARK_NAVY

    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.paragraph_format.space_after = Pt(65)
    r_l = p_line.add_run("─────────────────────")
    r_l.font.name = "Times New Roman"
    r_l.font.size = Pt(12)

    p_bc = doc.add_paragraph()
    p_bc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_bc.paragraph_format.space_after = Pt(28)
    r_bc = p_bc.add_run("BÁO CÁO DỰ ÁN CUỐI KHÓA")
    r_bc.bold = True
    r_bc.font.name = "Times New Roman"
    r_bc.font.size = Pt(22)
    r_bc.font.color.rgb = DARK_NAVY

    p_dt = doc.add_paragraph()
    p_dt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dt.paragraph_format.space_after = Pt(8)
    r_dt = p_dt.add_run("ĐỀ TÀI 11")
    r_dt.bold = True
    r_dt.font.name = "Times New Roman"
    r_dt.font.size = Pt(15)
    r_dt.font.color.rgb = BLACK

    p_ten = doc.add_paragraph()
    p_ten.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ten.paragraph_format.space_after = Pt(48)
    p_ten.paragraph_format.line_spacing = 1.35
    r_ten = p_ten.add_run("HỆ THỐNG ĐỊNH GIÁ BẤT ĐỘNG SẢN\nVÀ PHÂN TÍCH XU HƯỚNG THỊ TRƯỜNG")
    r_ten.bold = True
    r_ten.font.name = "Times New Roman"
    r_ten.font.size = Pt(17)
    r_ten.font.color.rgb = DARK_NAVY

    p_nhom = doc.add_paragraph()
    p_nhom.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_nhom.paragraph_format.space_after = Pt(10)
    r_nh = p_nhom.add_run("NHÓM ĐỀ TÀI 11")
    r_nh.bold = True
    r_nh.font.name = "Times New Roman"
    r_nh.font.size = Pt(13.5)

    # Bảng thông tin thành viên trên trang bìa
    cover_tbl = doc.add_table(rows=4, cols=3)
    cover_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cover_tbl.style = "Table Grid"
    cover_widths = [Cm(1.4), Cm(4.0), Cm(7.6)]
    cover_data = [
        ["STT", "Mã sinh viên", "Họ và tên sinh viên"],
        ["1", "K25DTCN286", "Vũ Hoàng Hải (Trưởng nhóm)"],
        ["2", "K23DTCN328", "Vũ Mai Anh"],
        ["3", "B24DTCN027", "Nguyễn Văn Hải"],
    ]
    cover_tbl.autofit = False
    for column, width in zip(cover_tbl.columns, cover_widths):
        column.width = width
    for r_i, row_vals in enumerate(cover_data):
        for c_i, val in enumerate(row_vals):
            cell = cover_tbl.rows[r_i].cells[c_i]
            cell.width = cover_widths[c_i]
            set_cell_margins(cell, 80, 80, 100, 100)
            if r_i == 0:
                set_cell_shading(cell, "E8EEF5")
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (c_i == 2 and r_i > 0) else WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.bold = (r_i == 0)
            run.font.name = "Times New Roman"
            run.font.size = Pt(12.5)
            run.font.color.rgb = BLACK

    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(130)
    today = date.today()
    r_d = p_date.add_run(f"Hà Nội, ngày {today.day} tháng {today.month} năm {today.year}")
    r_d.bold = True
    r_d.font.name = "Times New Roman"
    r_d.font.size = Pt(13)

    # Sang Section 2 cho phần nội dung chính (không khung viền trang, đánh số trang ở giữa chân trang)
    sec_body = doc.add_section()
    configure_section_margins(sec_body)
    border = sec_body._sectPr.find(qn("w:pgBorders"))
    if border is not None:
        sec_body._sectPr.remove(border)
    sec_body.different_first_page_header_footer = False
    sec_body.footer.is_linked_to_previous = False
    # Đánh số lại từ trang 1 cho phần nội dung
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:start"), "1")
    sec_body._sectPr.append(pgNumType)
    add_page_number_footer(sec_body)

    # ==========================================================================
    # MỤC LỤC (NỘI DUNG)
    # ==========================================================================
    add_heading_1(doc, "Mục lục")
    toc = doc.add_paragraph()
    doc.add_page_break()

    add_heading_1(doc, "1. Giới thiệu")
    add_heading_2(doc, "1.1. Thông tin cơ bản")
    add_body(doc, "Hai căn nhà cùng diện tích có thể có giá bán khác nhau do vị trí, chất lượng xây dựng và thời điểm giao dịch. Nhóm xây dựng ứng dụng dự đoán giá bán bằng USD và cho phép đối chiếu kết quả với giá trung vị của những căn trong cùng mã bưu chính (ZIP).")
    add_body(doc, "Dự án gồm hai thí nghiệm. Giao dịch tại King County cung cấp tọa độ và thời gian bán để phân tích thị trường. Bộ Houses gồm các căn nhà khác, mỗi căn có ảnh mặt tiền để thử nghiệm mô hình kết hợp ảnh và dữ liệu bảng.")
    add_heading_2(doc, "1.2. Động lực và mục tiêu")
    add_body(doc, "Nhóm đặt hai tiêu chí cập nhật mô hình King County là R² > 0,88 và MAPE < 15%. Người dùng có thể xem xu hướng theo tháng, so sánh khu vực trên bản đồ và kiểm tra sai số theo phân khúc. Với Houses, nhóm đánh giá riêng khả năng ước tính giá khi bổ sung ảnh.")
    add_heading_2(doc, "1.3. Thành viên và phân công vai trò")
    add_standard_table(doc, "Bảng 1.1. Phân công nhiệm vụ", ["Thành viên", "Công việc chính", "Tỷ lệ"], [
        ["Vũ Hoàng Hải\nK25DTCN286\nTrưởng nhóm", "Điều phối chung, thiết kế kiến trúc hệ thống, xử lý dữ liệu và tạo đặc trưng. Xây dựng mô hình cơ sở, tinh chỉnh XGBoost, phát triển sổ tay thực nghiệm và tích hợp định giá, bản đồ phân vùng 70 khu vực.", "50%"],
        ["Vũ Mai Anh\nK23DTCN328", "Bổ sung Lasso, CatBoost, thí nghiệm CNN ảnh mặt tiền và giao diện tải ảnh. Xây dựng quy trình MLOps, đóng gói Docker, GitHub Actions và kiểm thử tự động.", "30%"],
        ["Nguyễn Văn Hải\nB24DTCN027", "Khảo sát dữ liệu gốc, thực hiện phân tích khám phá (EDA) và tổng hợp xu hướng thị trường, kiểm thử kịch bản định giá thực tế theo phân khúc và hoàn thiện kế hoạch, báo cáo dự án.", "20%"],
    ], [3.6, 10.6, 1.8], {0, 1})
    add_heading_2(doc, "1.4. Lịch trình và các mốc quan trọng")
    add_standard_table(doc, "Bảng 1.2. Kế hoạch thực hiện trong năm tuần", ["Tuần", "Công việc", "Đầu ra dự kiến"], [
        ["1", "Khảo sát dữ liệu và chọn tiêu chí đánh giá", "Kế hoạch và nguồn dữ liệu"],
        ["2", "Làm sạch, tạo đặc trưng và phân tích", "Dữ liệu sạch và biểu đồ"],
        ["3", "Huấn luyện trên từng bộ dữ liệu", "Mô hình và bảng so sánh"],
        ["4", "Tích hợp web, ảnh, bản đồ và MLOps", "Ứng dụng chạy thử"],
        ["5", "Kiểm thử Docker, hoàn thiện tài liệu", "Báo cáo và bản trình diễn"],
    ], [1.6, 8.2, 6.2], {1, 2})

    add_heading_1(doc, "2. Triển khai dự án").paragraph_format.page_break_before = True
    add_heading_2(doc, "2.1. Thu thập dữ liệu")
    add_body(doc, f"King County [1] có {fmt_int(clean['raw_rows'])} giao dịch từ {start} đến {end} tại bang Washington, Hoa Kỳ. Mỗi dòng ghi giá bán, ngày bán, tọa độ, mã ZIP cùng các thuộc tính như diện tích, số phòng và chất lượng công trình. Nhóm đọc tệp kc_house_data.csv trên máy hoặc dùng Scrapy tải lại bản CSV lịch sử từ GitHub.")
    add_body(doc, f"Houses Dataset [2, 3] có {total_houses} căn. Nhóm ghép dòng thứ i của HousesInfo.txt với ảnh i_frontal.jpg, đánh số từ 1. Mỗi mẫu gồm ảnh mặt tiền, số phòng ngủ, số phòng tắm, diện tích, mã ZIP và giá bán. Nhóm giữ hai nguồn độc lập vì chúng mô tả các căn nhà khác nhau.")
    add_heading_2(doc, "2.2. Phương pháp huấn luyện")
    add_body(doc, "Bài toán hồi quy có biến mục tiêu là giá bán. Nhóm chia ngẫu nhiên theo tỷ lệ 80/20 với random_state = 42. Trong từng thí nghiệm, các mô hình dùng cùng danh sách căn nhà để kiểm thử.")
    add_standard_table(doc, "Bảng 2.1. Phân chia dữ liệu theo căn nhà", ["Nguồn", "Huấn luyện", "Kiểm thử", "Đầu vào"], [
        ["King County", fmt_int(mod["train_size"]), fmt_int(mod["test_size"]), f"{mod['num_features']} đặc trưng dạng bảng, gồm tọa độ"],
        ["Houses", str(houses["train"]), str(houses["test"]), "Bốn thuộc tính, thêm ảnh cho CNN"],
    ], [3.2, 3, 2.7, 7.1], {0, 3})
    add_body(doc, f"Với King County, nhóm so sánh {len(scores)} cấu hình. Hồi quy tuyến tính, Ridge và Lasso dùng dữ liệu đã chuẩn hóa. Ridge phạt các hệ số lớn, còn Lasso có thể đưa một số hệ số về 0. Random Forest, Gradient Boosting, CatBoost và hai cấu hình XGBoost dùng cây quyết định để mô tả quan hệ phi tuyến.")
    add_body(doc, "Với XGBoost tinh chỉnh, nhóm học trên ln(1 + giá), sau đó chuyển dự đoán về USD. RandomizedSearchCV thử 15 bộ tham số với kiểm chứng chéo 3 phần trên tập huấn luyện. Nhóm chọn bộ có R² trung bình cao nhất trong lần tìm kiếm này.")
    add_body(doc, "Với Houses, nhóm chuẩn hóa ba biến số bằng thống kê của tập huấn luyện và mã hóa ZIP thành các cột nhị phân. Hai lớp tích chập xử lý ảnh RGB 48 × 48 pixel để tạo 16 đặc trưng. Mạng ghép chúng với dữ liệu bảng và học dự đoán logarit giá qua 40 lượt huấn luyện bằng Adam.")

    add_heading_2(doc, "2.3. Quy trình xử lý hệ thống").paragraph_format.page_break_before = True
    add_body(doc, "Tại King County, nhóm dựa vào mã nhà để giữ giao dịch gần nhất của mỗi căn. Số thứ tự dòng trong Houses giúp chọn đúng ảnh trước khi chia tập dữ liệu.")
    add_figure(doc, CHARTS_DIR / "00_system_workflow.png", "Hình 2.1. Hai quy trình chuẩn bị dữ liệu và đánh giá mô hình", 15.6)
    add_heading_2(doc, "2.4. Sơ đồ hệ thống")
    add_body(doc, "Dịch vụ web đọc phiên bản King County qua tệp current.txt trong thư mục dùng chung runs/. Khi chưa có phiên bản mới, web dùng mô hình gốc trong models/. Chức năng định giá bằng ảnh dùng trọng số houses_cnn.pt được huấn luyện riêng.")
    add_figure(doc, CHARTS_DIR / "00_system_architecture.png", "Hình 2.2. Dịch vụ huấn luyện và ứng dụng web trong Docker Compose", 15.6)

    add_heading_2(doc, "2.5. Triển khai bằng Docker Compose").paragraph_format.page_break_before = True
    add_body(doc, "Dockerfile đóng gói Python 3.12, thư viện, mã nguồn, dữ liệu và các mô hình đã huấn luyện. Khi chạy ở chế độ trình diễn, người dùng mở http://localhost:8501 để tra cứu. Dịch vụ web có thể sử dụng ngay các mô hình đi kèm.")
    add_standard_table(doc, "Bảng 2.2. Cách chạy trong thư mục dự án", ["Mục đích", "Lệnh", "Kết quả"], [
        ["Mở web", "docker compose up -d --build web", "Chạy Streamlit tại cổng 8501."],
        ["Kiểm thử", "docker compose exec -T web python src/check_app.py", "Kiểm tra các chức năng chính trong container."],
        ["Bật lịch chạy", "docker compose --profile auto up -d --build", "Khởi động thêm dịch vụ trainer."],
    ], [3.1, 7.4, 5.5], {0, 1, 2})
    add_heading_2(doc, "2.6. Quy trình ETL, MLOps và CI/CD")
    add_body(doc, "ETL gồm ba bước. Scrapy lấy CSV từ nguồn công khai khi bật tùy chọn --download. Python chuẩn hóa kiểu dữ liệu, lọc bản ghi và tạo đặc trưng. Cuối cùng, chương trình lưu dữ liệu sạch, thống kê theo tháng và theo ZIP vào thư mục của lần chạy.")
    add_body(doc, "Khi bật chế độ tự động, trainer chạy ngay rồi chờ 7 ngày sau mỗi lần chạy. Nguồn King County là dữ liệu lịch sử nên tải lại cùng một tệp có thể cho kết quả giống lần trước. Nhóm dùng thời gian UTC để đặt tên phiên bản và lưu chỉ số trong metrics.json.")
    add_body(doc, "Mỗi lần chạy, pipeline đánh giá XGBoost tinh chỉnh. Chỉ khi R² > 0,88 và MAPE < 15%, chương trình mới thay tệp current.txt. Web đọc phiên bản mới khi người dùng tải lại trang. Nếu quá trình huấn luyện lỗi hoặc điểm chưa đạt, web tiếp tục dùng phiên bản trước.")
    add_body(doc, "Nhóm cấu hình GitHub Actions để dựng image và kiểm thử khi có thay đổi mã nguồn hoặc yêu cầu hợp nhất. Lịch thứ Hai và chế độ chạy thủ công có thêm bước huấn luyện, kiểm thử lại và lưu kết quả trong 14 ngày. Việc cập nhật web trên máy trình diễn do pipeline cục bộ thực hiện.")
    add_body(doc, f"Phiên bản King County dùng cho các bảng kết quả của báo cáo là {version_label}. Nguồn số liệu là pipeline_summary.json của phiên bản này và houses_cnn.json của thí nghiệm ảnh.")

    add_heading_1(doc, "3. Kết quả").paragraph_format.page_break_before = True
    add_heading_2(doc, "3.1. Tiền xử lý dữ liệu")
    add_body(doc, "Trong bộ King County, một mã nhà có thể xuất hiện nhiều lần do bán lại. Nhóm giữ giao dịch gần nhất trước khi chia tập để cùng một căn không xuất hiện ở cả hai tập. Do đó, số lượng theo tháng phản ánh các giao dịch được giữ lại sau khi lọc.")
    add_standard_table(doc, "Bảng 3.1. Kết quả xử lý dữ liệu King County", ["Bước", "Cách xử lý", "Kết quả"], [
        ["Kiểm tra", f"Rà soát {fmt_int(clean['raw_rows'])} dòng và 21 cột ban đầu.", f"{clean['missing_values_before']} giá trị thiếu"],
        ["Lọc trùng", "Sắp xếp theo ngày bán, giữ giao dịch cuối cùng mỗi mã nhà.", f"Loại {fmt_int(clean['duplicate_ids_removed'])} dòng"],
        ["Lọc bất thường", "Kiểm tra số phòng, diện tích và giá bán. Loại các dòng có 0 hoặc trên 11 phòng ngủ.", f"Loại {fmt_int(clean['anomalies_removed'])} dòng"],
        ["Dữ liệu sạch", "Chuẩn hóa ngày bán, số tầng và mã ZIP.", f"{fmt_int(clean['clean_rows'])} căn"],
        ["Tạo đặc trưng", "Tính tuổi nhà, khoảng cách đến trung tâm Seattle và các tỷ lệ diện tích.", f"{mod['num_features']} biến đầu vào"],
    ], [3.7, 8.4, 3.9], {0, 1})
    add_heading_2(doc, "3.2. Phân tích dữ liệu khám phá")
    add_body(doc, f"Giá trung bình là {fmt_int(eda['price_mean'])} USD, cao hơn trung vị {fmt_int(eda['price_median'])} USD. Một số căn giá rất cao kéo giá trung bình lên. Nhóm dùng trung vị khi so sánh mặt bằng giá theo khu vực. Hình 3.1 cho thấy tác dụng của thang logarit khi quan sát phân phối lệch phải.")
    add_figure(doc, charts / "01_price_distribution.png", "Hình 3.1. Giá bán trên thang gốc và thang logarit cơ số 10", 15.8)

    add_heading_2(doc, "Các thuộc tính liên quan đến giá bán").paragraph_format.page_break_before = True
    corr = eda["top_correlations"]
    add_body(doc, f"Diện tích sử dụng và cấp chất lượng xây dựng có hệ số tương quan với giá bán lần lượt là {fmt_dec(corr['sqft_living'])} và {fmt_dec(corr['grade'])}. Hệ số tương quan với khoảng cách đến trung tâm Seattle là {fmt_dec(corr['dist_seattle_km'])}. Các mối liên hệ này được tính riêng cho từng biến.")
    add_figure(doc, charts / "02_correlation_heatmap.png", "Hình 3.2. Tương quan giữa các đặc trưng và giá bán", 13.5)
    add_figure(doc, charts / "03_key_features_vs_price.png", "Hình 3.3. Giá theo diện tích sử dụng và cấp chất lượng xây dựng", 15.7)

    add_heading_2(doc, "So sánh các khu vực").paragraph_format.page_break_before = True
    top = eda["top_zipcodes"][0]
    add_body(doc, f"Trong {eda['unique_zipcodes']} mã ZIP, khu vực {top['zipcode']} có giá trung vị cao nhất, đạt {fmt_int(top['median_price'])} USD. Kết quả này dựa trên {top['count']} căn. Hình 3.4 biểu diễn từng giao dịch bằng tọa độ, còn Hình 3.5 so sánh trung vị sau khi nhóm các căn theo ZIP.")
    add_figure(doc, charts / "04_geographic_price_map.png", "Hình 3.4. Phân bố giá giao dịch theo kinh độ và vĩ độ", 12.4)
    add_figure(doc, charts / "06_top_zipcodes.png", "Hình 3.5. Mười mã ZIP có giá trung vị cao nhất", 15.1)

    add_heading_2(doc, "Diễn biến theo tháng").paragraph_format.page_break_before = True
    months = eda["monthly_trend"]
    low, high = min(months, key=lambda row: row["median_price"]), max(months, key=lambda row: row["median_price"])
    add_body(doc, f"Giá trung vị thấp nhất vào tháng {month_label(low)} với {fmt_int(low['median_price'])} USD và cao nhất vào tháng {month_label(high)} với {fmt_int(high['median_price'])} USD. Số căn bán ra trong hai tháng này lần lượt là {fmt_int(low['volume'])} và {fmt_int(high['volume'])}.")
    add_figure(doc, charts / "05_market_trend_monthly.png", "Hình 3.6. Giá bán và số giao dịch theo tháng tại King County", 15.9)
    add_body(doc, "Tháng đầu và tháng cuối chỉ có dữ liệu cho một phần của tháng. Ngoài ra, các căn được bán trong từng tháng có thể khác nhau về vị trí và quy mô. Vì vậy, chênh lệch trung vị giữa hai tháng chưa đủ để xác định mức tăng giá của một căn cụ thể.")
    add_heading_2(doc, "Cách đọc bốn chỉ số đánh giá")
    add_body(doc, "MAE cho biết trung bình mỗi dự đoán lệch bao nhiêu USD so với giá bán. MAPE tính trung bình sai số tuyệt đối theo phần trăm giá bán, giúp so sánh các phân khúc có mức giá khác nhau.")
    add_body(doc, "RMSE lấy căn bậc hai của trung bình bình phương sai số, nên nhạy hơn với một số dự đoán lệch nhiều. Ba chỉ số sai số càng thấp càng tốt. R² đo mức độ mô hình giải thích biến thiên của giá so với dự đoán bằng giá trung bình. Giá trị càng gần 1 thì mức độ phù hợp càng cao.")

    add_heading_2(doc, "3.3. Xây dựng và đánh giá mô hình").paragraph_format.page_break_before = True
    add_body(doc, f"Bảng 3.2 so sánh {len(scores)} cấu hình trên cùng {fmt_int(mod['test_size'])} căn tại King County. Hai cấu hình XGBoost khác nhau ở tham số huấn luyện và cách biến đổi giá mục tiêu.")
    names = {"XGBoost (Baseline)": "XGBoost cơ bản", "XGBoost (Tuned + Log-Target)": "XGBoost tinh chỉnh"}
    add_standard_table(doc, "Bảng 3.2. Kết quả kiểm thử trên King County", ["Cấu hình", "R²", "RMSE (USD)", "MAE (USD)", "MAPE"], [
        [names.get(k, k), fmt_dec(v["R2"], 4), fmt_int(v["RMSE"]), fmt_int(v["MAE"]), fmt_dec(v["MAPE_pct"]) + "%"]
        for k, v in scores.items()
    ], [5, 2.1, 3.3, 3.1, 2.5])
    lowest = min(scores, key=lambda k: scores[k]["MAPE_pct"])
    highest = max(scores, key=lambda k: scores[k]["R2"])
    add_body(doc, f"{names.get(highest, highest)} có R² cao nhất ({fmt_dec(scores[highest]['R2'], 4)}). {names.get(lowest, lowest)} có MAPE thấp nhất ({fmt_dec(scores[lowest]['MAPE_pct'])}%). Nhóm ưu tiên sai số tương đối vì giá nhà trải rộng trên nhiều phân khúc. Pipeline kiểm tra ngưỡng trên XGBoost tinh chỉnh mỗi lần cập nhật.")
    add_figure(doc, charts / "07_model_comparison.png", "Hình 3.7. So sánh R² và RMSE trên King County", 15.9)

    add_heading_2(doc, "Phân tích dự đoán của XGBoost tinh chỉnh").paragraph_format.page_break_before = True
    add_body(doc, f"Trên tập kiểm thử, MAE đạt {fmt_int(best_m['MAE'])} USD. Trong phép kiểm chứng chéo 5 phần trên toàn bộ dữ liệu, R² trung bình đạt {fmt_dec(mod['cv_5fold_r2_mean'], 4)} ± {fmt_dec(mod['cv_5fold_r2_std'], 4)} và RMSE đạt {fmt_int(mod['cv_5fold_rmse_mean'])} ± {fmt_int(mod['cv_5fold_rmse_std'])} USD.")
    add_figure(doc, charts / "08_actual_vs_predicted.png", "Hình 3.8. Giá dự đoán, giá bán và phân phối phần dư", 15.6)
    add_body(doc, "Ở đồ thị bên trái, các điểm xa đường chéo tương ứng với những căn có sai số lớn. Biểu đồ phần dư bên phải chỉ hiển thị sai số trong khoảng ±400.000 USD. Bảng 3.2 tính trên toàn bộ tập kiểm thử.")
    add_figure(doc, charts / "09_feature_importance.png", "Hình 3.9. Mức độ quan trọng của 15 đặc trưng trong XGBoost", 14.2)

    add_heading_2(doc, "Thí nghiệm kết hợp ảnh và dữ liệu bảng").paragraph_format.page_break_before = True
    add_body(doc, f"Nhóm so sánh {len(house_scores)} mô hình trên cùng {houses['test']} căn của Houses Dataset. Ridge, Lasso và CatBoost dùng bốn thuộc tính. Tabular + CNN dùng thêm ảnh mặt tiền. Mỗi căn có một mức giá thực để đối chiếu.")
    add_standard_table(doc, "Bảng 3.3. Kết quả kiểm thử trên Houses Dataset", ["Mô hình", "R²", "MAE (USD)", "MAPE"], [
        [k, fmt_dec(v["R2"], 4), fmt_int(v["MAE"]), fmt_dec(v["MAPE_pct"]) + "%"]
        for k, v in house_scores.items()
    ], [5.8, 3.1, 4.1, 3])
    add_body(doc, f"MAPE của Tabular + CNN là {fmt_dec(cnn['MAPE_pct'])}%, còn CatBoost đạt {fmt_dec(cat['MAPE_pct'])}%. Chênh lệch tuyệt đối là {fmt_dec(abs(cat['MAPE_pct'] - cnn['MAPE_pct']))} điểm phần trăm. Hai mô hình khác cả kiến trúc và đầu vào. Để đo riêng tác dụng của ảnh, cần huấn luyện thêm cùng mạng với nhánh ảnh bị loại bỏ.")
    add_figure(doc, CHARTS_DIR / "11_cnn.png", "Hình 3.10. Thử dự đoán bằng ảnh mặt tiền của căn số 118", 15.4)
    add_body(doc, "Căn số 118 thuộc tập kiểm thử, có 3 phòng ngủ, 2,5 phòng tắm, diện tích 1.915 ft² và mã ZIP 92021. Khi thử trên giao diện, mô hình dự đoán 590.416 USD. Giá trong dữ liệu là 485.000 USD, tức dự đoán cao hơn 105.416 USD, tương đương 21,74%.")

    add_heading_2(doc, "3.4. Giao diện người dùng").paragraph_format.page_break_before = True
    add_body(doc, "Ở tab định giá, người dùng chọn mã ZIP, diện tích, số phòng, số tầng và các thuộc tính khác. Giao diện hiển thị giá ước tính, đơn giá và mức chênh lệch so với khu vực. Ví dụ dưới đây dùng phiên bản gốc của mô hình King County.")
    add_figure(doc, CHARTS_DIR / "10_valuation.png", "Hình 3.11. Định giá nhà tại mã ZIP 98103 và so sánh theo diện tích", 15.8)
    add_body(doc, "Khi người dùng chọn ZIP, web tự điền tọa độ trung bình và dùng trung vị của các biến diện tích lân cận trong khu vực. Sai số trong Bảng 3.2 được đo với dữ liệu gốc của từng căn. Khi dùng các giá trị ước tính theo ZIP, độ chính xác có thể thay đổi.")
    add_body(doc, "Khoảng giá hiển thị trên màn hình được tính bằng cách cộng và trừ tỷ lệ sai số tương đối trung vị quanh giá dự đoán. Đây là khoảng tham khảo dựa trên sai số đã quan sát. Mức bao phủ của khoảng này chưa được hiệu chỉnh theo từng khu vực.")

    add_heading_2(doc, "Bản đồ nhiệt và lịch sử phiên bản").paragraph_format.page_break_before = True
    add_body(doc, "Trong tab xu hướng, bản đồ Folium đặt một điểm ở tọa độ trung bình của mỗi mã ZIP. Trọng số là giá trung vị của vùng chia cho giá trung vị cao nhất. Các điểm gần nhau có thể cộng dồn màu, vì vậy người xem cần trỏ vào từng chấm để đọc số liệu cụ thể.")
    add_figure(doc, CHARTS_DIR / "12_heatmap.png", "Hình 3.12. Bản đồ nhiệt theo mã ZIP trên nền OpenStreetMap [4]", 12.7)
    add_body(doc, "Khi thiếu kết nối Internet, người dùng có thể bật biểu đồ tọa độ để tiếp tục so sánh giá. Tab hiệu năng hiển thị kết quả theo từng bộ dữ liệu, mức độ quan trọng của đặc trưng và lịch sử các lần cập nhật King County.")

    add_heading_2(doc, "3.5. Kiểm thử và cải tiến").paragraph_format.page_break_before = True
    add_body(doc, "Nhóm chạy ứng dụng bằng Docker Compose trên máy cục bộ. Container web khởi động thành công và điểm kiểm tra trạng thái của Streamlit phản hồi “ok”. Nhóm kiểm tra thêm các thao tác trực tiếp trên giao diện và điều kiện chuyển phiên bản.")
    add_standard_table(doc, "Bảng 3.4. Các tình huống kiểm thử", ["Tình huống", "Kết quả quan sát"], [
        ["Thay diện tích từ 2.080 lên 3.000 ft²", "Giá dự đoán thay đổi khi giữ nguyên các thông số còn lại."],
        ["Mở bản đồ và chuyển sang chế độ ngoại tuyến", "Web hiển thị bản đồ nhiệt. Khi chọn chế độ ngoại tuyến, biểu đồ tọa độ thay thế bản đồ."],
        ["Tải tệp 118_frontal.jpg", "Giao diện trả về giá dự đoán cho căn số 118 như Hình 3.10."],
        ["Kiểm tra hai giá trị biên", "Với R² = 0,88 hoặc MAPE = 15%, hệ thống giữ nguyên phiên bản trước."],
        ["Mô phỏng R² = 0,90 và MAPE = 14%", "Hệ thống chuyển sang phiên bản mới trong thư mục kiểm thử."],
    ], [6.1, 9.9], {0, 1})
    segments = mod["segment_metrics"]
    labels = {
        "< $300k": "Đến 300.000 USD",
        "$300k - $600k": "Trên 300.000 đến 600.000 USD",
        "$600k - $1M": "Trên 600.000 đến 1 triệu USD",
        "> $1M": "Trên 1 triệu USD",
    }
    add_standard_table(doc, "Bảng 3.5. Sai số XGBoost theo giá bán thực tế tại King County", ["Phân khúc", "Số căn", "MAE (USD)", "MAPE"], [
        [labels[label], fmt_int(v["count"]), fmt_int(v["MAE"]), fmt_dec(v["MAPE_pct"]) + "%"]
        for label, v in segments.items()
    ], [7.1, 2.3, 3.6, 3])
    add_body(doc, f"Ở phân khúc trên 1 triệu USD, sai số tuyệt đối trung bình là {fmt_int(segments['> $1M']['MAE'])} USD. Con số này cho thấy cần xem thêm sai số của phân khúc tương ứng khi diễn giải kết quả cho một căn nhà giá cao.")

    add_heading_1(doc, "4. Tác động dự kiến").paragraph_format.page_break_before = True
    add_heading_2(doc, "4.1. Thành quả đạt được và lợi ích mang lại")
    add_body(doc, "Ứng dụng đặt giá ước tính cạnh trung vị khu vực, giúp người xem nhận ra mức chênh lệch và thử thay đổi diện tích để quan sát phản ứng của mô hình. Bản đồ và biểu đồ theo tháng cung cấp thêm bối cảnh về các giao dịch lịch sử.")
    add_body(doc, "Nhóm có thể theo dõi số căn, R², MAPE và trạng thái từng lần huấn luyện. Việc lưu theo phiên bản cho phép quay lại kết quả trước nếu cần kiểm tra một dự đoán.")
    add_heading_2(doc, "4.2. Hướng phát triển trong tương lai")
    add_body(doc, "Nhóm dự kiến bổ sung dữ liệu nhiều năm, chia tập theo thời gian và kiểm tra trên các giao dịch mới hơn. Với bộ ảnh, nhóm sẽ so sánh cùng một kiến trúc khi có và khi thiếu ảnh, đồng thời thử thêm ảnh nội thất. Để áp dụng ở Việt Nam, nhóm cần thu thập và đánh giá lại trên dữ liệu địa phương.")
    add_heading_1(doc, "5. Kết luận")
    add_body(doc, f"Với {fmt_int(clean['clean_rows'])} căn tại King County, XGBoost tinh chỉnh đạt R² = {fmt_dec(best_m['R2'], 4)} và MAPE = {fmt_dec(best_m['MAPE_pct'])}% trên tập kiểm thử. Mạng kết hợp ảnh và dữ liệu bảng đạt MAPE = {fmt_dec(cnn['MAPE_pct'])}% trên bộ Houses. Hai kết quả trả lời hai bài toán trên hai tập nhà khác nhau.")
    add_body(doc, "Nhóm đã chạy ứng dụng bằng Docker, kiểm thử định giá, bản đồ và chức năng tải ảnh. Quy trình cập nhật định kỳ áp dụng cho King County. Mô hình CNN được huấn luyện riêng và nạp từ tệp trọng số.")
    add_heading_2(doc, "Tài liệu tham khảo và nguồn dữ liệu")
    for reference in [
        "[1] King County House Data Set. Tệp kc_house_data.csv.\nhttps://github.com/jmatth11/King-County-House-Data-Set",
        "[2] E. Ahmed và M. Moustafa (2016). Houses Dataset.\nhttps://github.com/emanhamed/Houses-dataset",
        "[3] E. Ahmed và M. Moustafa (2016). House Price Estimation from Visual and Textual Features. IJCCI, tr. 62–68. https://doi.org/10.5220/0006040700620068",
        "[4] Dữ liệu bản đồ © OpenStreetMap contributors. https://www.openstreetmap.org/copyright",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_together = True
        p.add_run(reference).font.size = Pt(11.5)

    add_heading_1(doc, "6. Nhận xét của giảng viên").paragraph_format.page_break_before = True

    fb_tbl = doc.add_table(rows=1, cols=1)
    fb_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    fb_cell = fb_tbl.cell(0, 0)
    fb_cell.width = Cm(16.0)
    set_cell_margins(fb_cell, 140, 140, 160, 160)
    tcPr = fb_cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:color="000000"/>'
        "</w:tcBorders>"
    )
    tcPr.append(tcBorders)

    title = fb_cell.paragraphs[0]
    title.add_run("Nhận xét chung").bold = True
    for _ in range(10):
        line = fb_cell.add_paragraph()
        line.paragraph_format.space_after = Pt(12)
        line.paragraph_format.tab_stops.add_tab_stop(Cm(15), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        line.add_run("\t")
    fb_cell.add_paragraph("Điểm đánh giá    …………… / 10")
    signature = fb_cell.add_paragraph()
    signature.alignment = WD_ALIGN_PARAGRAPH.CENTER
    signature.paragraph_format.left_indent = Cm(7.5)
    signature.paragraph_format.space_before = Pt(20)
    signature.paragraph_format.space_after = Pt(80)
    signature.add_run("Giảng viên hướng dẫn\n").bold = True
    signature.add_run("(Ký và ghi rõ họ tên)").italic = True

    # Tạo mục lục từ chính các đề mục để tên chương luôn trùng với nội dung.
    for index, heading in enumerate(doc.paragraphs):
        if heading.style.name not in ("Heading 1", "Heading 2") or not heading.text[:1].isdigit():
            continue
        mark = f"section_{index}"
        start_mark = OxmlElement("w:bookmarkStart")
        start_mark.set(qn("w:id"), str(index))
        start_mark.set(qn("w:name"), mark)
        heading._p.insert(1, start_mark)
        end_mark = OxmlElement("w:bookmarkEnd")
        end_mark.set(qn("w:id"), str(index))
        heading._p.append(end_mark)
        line = toc.insert_paragraph_before()
        main = heading.style.name == "Heading 1"
        line.paragraph_format.left_indent = Cm(0 if main else 0.6)
        line.paragraph_format.space_after = Pt(5 if main else 3)
        line.paragraph_format.tab_stops.add_tab_stop(Cm(15.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        run = line.add_run(heading.text + "\t")
        run.bold = main
        field = OxmlElement("w:fldSimple")
        field.set(qn("w:instr"), f"PAGEREF {mark} \\h")
        line._p.append(field)
    doc.settings.element.append(parse_xml(f'<w:updateFields {nsdecls("w")} w:val="true"/>'))
    doc.save(str(OUTPUT_DOCX))
    print(f"Đã tạo báo cáo {OUTPUT_DOCX}")


if __name__ == "__main__":
    build_report()

"""
Tạo Báo cáo Dự án Cuối khóa (Bao_Cao_Du_An_Cuoi_Khoa_De_Tai_11.docx)
theo đúng thể thức chuẩn văn bản Việt Nam (Nghị định 30/2020/NĐ-CP và quy chuẩn
trình bày báo cáo học phần đại học):
  - Khổ giấy A4 (21 x 29,7 cm)
  - Căn lề: Trái 3,0 cm; Phải 2,0 cm; Trên 2,0 cm; Dưới 2,0 cm
  - Phông chữ thống nhất: Times New Roman, bảng mã Unicode
  - Nội dung chính: cỡ 13 pt, màu đen, căn đều hai bên, thụt đầu dòng 1,0 cm, giãn dòng 1,3
  - Tên bảng đặt phía trên bảng; chú thích hình đặt phía dưới hình
  - Số trang đánh ở giữa chân trang (ẩn số trang ở trang bìa)
  - Ngôn ngữ mạch lạc, rõ ràng, logic, thuần Việt
"""

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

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
    p = doc.add_paragraph()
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
    p = doc.add_paragraph()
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


def add_dash_item(doc: Document, bold_prefix: str, text: str):
    """Gạch đầu dòng chuẩn văn bản Việt Nam (thụt lề 1,0 cm, dấu gạch ngang -)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.3

    rd = p.add_run("- ")
    rd.font.name = "Times New Roman"
    rd.font.size = Pt(13)
    rd.font.color.rgb = BLACK

    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(13)
        rb.font.color.rgb = BLACK

    rt = p.add_run(text)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(13)
    rt.font.color.rgb = BLACK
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
    p_sp.paragraph_format.space_after = Pt(4)
    return table


def add_figure(doc: Document, image_path: Path, caption: str, width_cm: float = 14.8):
    """Theo quy chuẩn Việt Nam, tên hình đặt phía DƯỚI hình."""
    if not image_path.exists():
        return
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


def build_report():
    with open(MODELS_DIR / "pipeline_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)

    clean = summary["cleaning"]
    eda = summary["eda"]
    mod = summary["modeling"]
    best_name_key = mod["best_model_name"]
    best_m = mod["model_results"][best_name_key]

    doc = Document()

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
    p_mon.paragraph_format.space_before = Pt(18)
    p_mon.paragraph_format.space_after = Pt(4)
    r = p_mon.add_run("MÔN HỌC: PHÁT TRIỂN HỆ THỐNG THÔNG MINH")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = DARK_NAVY

    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.paragraph_format.space_after = Pt(42)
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
    r_dt = p_dt.add_run("ĐỀ TÀI 11:")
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
    r_nh = p_nhom.add_run("NHÓM THỰC HIỆN: NHÓM ĐỀ TÀI 11")
    r_nh.bold = True
    r_nh.font.name = "Times New Roman"
    r_nh.font.size = Pt(13.5)

    # Bảng thông tin thành viên trên trang bìa
    cover_tbl = doc.add_table(rows=3, cols=3)
    cover_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cover_tbl.style = "Table Grid"
    cover_widths = [Cm(1.4), Cm(4.0), Cm(7.6)]
    cover_data = [
        ["STT", "Mã sinh viên", "Họ và tên sinh viên"],
        ["1", "K25DTCN286", "Vũ Hoàng Hải (Trưởng nhóm)"],
        ["2", "K23DTCN328", "Vũ Mai Anh"],
    ]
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
    p_date.paragraph_format.space_before = Pt(110)
    r_d = p_date.add_run("Hà Nội, ngày 27 tháng 12 năm 2026")
    r_d.bold = True
    r_d.font.name = "Times New Roman"
    r_d.font.size = Pt(13)

    # Sang Section 2 cho phần nội dung chính (không khung viền trang, đánh số trang ở giữa chân trang)
    sec_body = doc.add_section()
    configure_section_margins(sec_body)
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
    toc_items = [
        ("1. Giới thiệu", True),
        ("    1.1. Thông tin cơ bản", False),
        ("    1.2. Động lực và mục tiêu", False),
        ("    1.3. Thành viên và phân công vai trò", False),
        ("    1.4. Lịch trình và các mốc quan trọng", False),
        ("2. Triển khai dự án", True),
        ("    2.1. Thu thập dữ liệu", False),
        ("    2.2. Phương pháp huấn luyện", False),
        ("    2.3. Quy trình xử lý hệ thống", False),
        ("    2.4. Sơ đồ hệ thống", False),
        ("3. Kết quả", True),
        ("    3.1. Tiền xử lý dữ liệu", False),
        ("    3.2. Phân tích dữ liệu khám phá", False),
        ("    3.3. Xây dựng và đánh giá mô hình", False),
        ("    3.4. Giao diện người dùng", False),
        ("    3.5. Kiểm thử và cải tiến", False),
        ("4. Tác động dự kiến", True),
        ("    4.1. Thành quả đạt được và lợi ích mang lại", False),
        ("    4.2. Hướng phát triển trong tương lai", False),
        ("5. Kết luận", True),
        ("6. Nhận xét của giảng viên", True),
    ]
    for item, is_main in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2 if is_main else 0)
        p.paragraph_format.space_after = Pt(3 if is_main else 1.5)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(item)
        r.bold = is_main
        r.font.name = "Times New Roman"
        r.font.size = Pt(13 if is_main else 12.5)
        r.font.color.rgb = BLACK

    doc.add_page_break()

    # ==========================================================================
    # CHƯƠNG 1: GIỚI THIỆU
    # ==========================================================================
    add_heading_1(doc, "1. Giới thiệu")

    add_heading_2(doc, "1.1. Thông tin cơ bản")
    add_body(
        doc,
        "Bất động sản là lĩnh vực có giá trị giao dịch rất lớn và chịu tác động đồng thời của nhiều yếu tố "
        "như vị trí địa lý, diện tích sử dụng, chất lượng xây dựng, tiện ích lân cận cũng như biến động cung cầu "
        "theo thời gian. Trong thực tiễn, hoạt động thẩm định giá nhà ở theo phương pháp thủ công thường phụ thuộc "
        "nhiều vào kinh nghiệm cá nhân của chuyên viên môi giới, tiêu tốn nhiều thời gian khảo sát và dễ phát sinh "
        "chênh lệch thông tin giữa bên mua với bên bán.",
    )
    add_body(
        doc,
        f"Xuất phát từ nhu cầu thực tế đó, nhóm thực hiện đề tài xây dựng Hệ thống Định giá Bất động sản và Phân tích "
        f"Xu hướng Thị trường ứng dụng các kỹ thuật học máy trên bộ dữ liệu giao dịch nhà ở thực tế tại hạt King, bang "
        f"Washington, Hoa Kỳ. Tập dữ liệu ban đầu bao gồm {fmt_int(clean['raw_rows'])} giao dịch được ghi nhận từ ngày "
        f"02/05/2014 đến ngày 27/05/2015. Hệ thống kết hợp mô hình hồi quy phi tuyến tối ưu cùng một ứng dụng web trực "
        f"quan, cho phép người dùng định giá tức thời và theo dõi diễn biến thị trường theo không gian lẫn thời gian.",
    )

    add_heading_2(doc, "1.2. Động lực và mục tiêu")
    add_body(
        doc,
        "Sự thiếu minh bạch về mặt bằng giá khiến người mua nhà dễ gặp rủi ro trả giá cao hơn giá trị thực, người bán "
        "khó xác định mức giá chào bán hợp lý, còn nhà đầu tư gặp trở ngại khi đánh giá tiềm năng tăng trưởng của từng "
        "khu vực. Vì vậy, dự án hướng tới bốn mục tiêu cụ thể sau:",
    )
    add_dash_item(doc, "Về xử lý dữ liệu: ", "Xây dựng quy trình làm sạch dữ liệu bài bản, loại bỏ nhiễu và thiết kế các đặc trưng chuyên sâu phản ánh đúng bản chất định giá nhà ở.")
    add_dash_item(doc, "Về phân tích thị trường: ", "Khám phá phân phối giá, mối tương quan giữa các thuộc tính và nhận diện xu hướng biến động theo tháng, theo mùa vụ và theo từng mã bưu chính.")
    add_dash_item(doc, "Về mô hình dự đoán: ", "Huấn luyện, đối chiếu và tối ưu hóa nhiều thuật toán học máy hồi quy nhằm đạt độ chính xác cao, ổn định (hệ số xác định R² vượt mức 0,88 và sai số phần trăm trung bình dưới 15%).")
    add_dash_item(doc, "Về sản phẩm ứng dụng: ", "Đóng gói mô hình vào một giao diện web dễ sử dụng, trả về giá trị ước tính kèm khoảng giá tham khảo, biểu đồ độ nhạy và bảng phân tích thị trường trực quan.")

    add_heading_2(doc, "1.3. Thành viên và phân công vai trò")
    add_body(
        doc,
        "Nhóm thực hiện gồm hai thành viên với sự phân công công việc rõ ràng, phối hợp chặt chẽ xuyên suốt các giai "
        "đoạn của dự án như trình bày tại Bảng 1.1.",
    )
    add_standard_table(
        doc,
        caption="Bảng 1.1. Phân công nhiệm vụ các thành viên trong nhóm",
        headers=["Mã sinh viên", "Họ và tên", "Nội dung phụ trách chính", "Đóng góp"],
        rows=[
            [
                "K25DTCN286",
                "Vũ Hoàng Hải\n(Trưởng nhóm)",
                "Điều phối tiến độ; thiết kế kiến trúc hệ thống; xây dựng quy trình tiền xử lý và tạo đặc trưng; huấn luyện, tinh chỉnh và kiểm chứng chéo các mô hình học máy; tích hợp suy luận dự đoán.",
                "50%",
            ],
            [
                "K23DTCN328",
                "Vũ Mai Anh",
                "Phân tích dữ liệu khám phá và xu hướng thị trường; thiết kế, xây dựng giao diện web tương tác; kiểm thử chức năng, phân tích sai số theo phân khúc giá và hoàn thiện báo cáo.",
                "50%",
            ],
        ],
        col_widths_cm=[2.6, 3.2, 8.4, 1.8],
        left_cols={1, 2},
    )

    add_heading_2(doc, "1.4. Lịch trình và các mốc quan trọng")
    add_body(
        doc,
        "Dự án được triển khai trong 5 tuần với các mốc bàn giao sản phẩm cụ thể theo từng giai đoạn như tổng hợp tại Bảng 1.2.",
    )
    add_standard_table(
        doc,
        caption="Bảng 1.2. Kế hoạch tiến độ và các mốc hoàn thành của dự án",
        headers=["Giai đoạn", "Nội dung thực hiện", "Sản phẩm đầu ra"],
        rows=[
            ["Tuần 1", "Khảo sát bài toán, thu thập bộ dữ liệu gốc, phân công nhiệm vụ và lập kế hoạch.", "Bản kế hoạch dự án và dữ liệu gốc"],
            ["Tuần 2", "Làm sạch dữ liệu, lọc điểm bất thường, xây dựng 32 đặc trưng và phân tích khám phá.", "Mã nguồn tiền xử lý và bộ biểu đồ khám phá"],
            ["Tuần 3", "Huấn luyện 6 mô hình học máy, tinh chỉnh siêu tham số và kiểm chứng chéo 5 phần.", "Mô hình tối ưu đã lưu và bảng so sánh"],
            ["Tuần 4", "Phát triển ứng dụng web gồm 3 phân hệ: Định giá, Xu hướng thị trường và Hiệu năng mô hình.", "Ứng dụng web hoàn chỉnh"],
            ["Tuần 5", "Kiểm thử toàn diện, rà soát sổ tay thực nghiệm, viết báo cáo cuối khóa và chuẩn bị bảo vệ.", "Sổ tay thực nghiệm và báo cáo cuối khóa"],
        ],
        col_widths_cm=[2.2, 8.6, 5.2],
        left_cols={1, 2},
    )

    # ==========================================================================
    # CHƯƠNG 2: TRIỂN KHAI DỰ ÁN
    # ==========================================================================
    add_heading_1(doc, "2. Triển khai dự án")

    add_heading_2(doc, "2.1. Thu thập dữ liệu")
    add_body(
        doc,
        f"Dữ liệu sử dụng trong nghiên cứu là bộ dữ liệu giao dịch mua bán nhà ở tại hạt King, bang Washington, Hoa Kỳ "
        f"(tệp kc_house_data.csv). Tập dữ liệu gồm {fmt_int(clean['raw_rows'])} bản ghi và 21 cột thuộc tính, phản ánh "
        f"đầy đủ bốn khía cạnh cơ bản quyết định giá trị một bất động sản:",
    )
    add_dash_item(doc, "Nhóm thông tin giao dịch: ", "Mã định danh căn nhà (id), ngày bán (date) và giá giao dịch thực tế tính theo đô la Mỹ (price — biến mục tiêu cần dự đoán).")
    add_dash_item(doc, "Nhóm quy mô và diện tích: ", "Số phòng ngủ (bedrooms), số phòng tắm (bathrooms), diện tích sử dụng (sqft_living), diện tích khuôn viên đất (sqft_lot), số tầng (floors), diện tích phần nổi (sqft_above) và diện tích tầng hầm (sqft_basement).")
    add_dash_item(doc, "Nhóm chất lượng và hiện trạng: ", "Yếu tố giáp biển/hồ (waterfront), điểm tầm nhìn từ 0 đến 4 (view), tình trạng bảo trì từ 1 đến 5 (condition), cấp độ thiết kế và xây dựng từ 1 đến 13 (grade), năm xây dựng (yr_built) và năm cải tạo (yr_renovated).")
    add_dash_item(doc, "Nhóm vị trí và khu vực lân cận: ", "Mã bưu chính (zipcode — gồm 70 mã vùng), tọa độ vĩ độ (lat), kinh độ (long) và diện tích trung bình của 15 căn nhà lân cận gần nhất (sqft_living15, sqft_lot15).")

    add_heading_2(doc, "2.2. Phương pháp huấn luyện")
    add_body(
        doc,
        f"Bài toán định giá nhà ở được xây dựng theo hướng học có giám sát dạng hồi quy nhằm dự đoán giá bán liên tục. "
        f"Tập dữ liệu sau khi làm sạch được phân chia ngẫu nhiên theo tỷ lệ 80% dùng để huấn luyện ({fmt_int(mod['train_size'])} mẫu) "
        f"và 20% dùng để kiểm thử độc lập ({fmt_int(mod['test_size'])} mẫu) với hạt giống ngẫu nhiên cố định nhằm bảo đảm "
        f"tính công bằng tuyệt đối khi so sánh giữa các thuật toán.",
    )
    add_body(
        doc,
        "Nhóm lần lượt triển khai ba nhóm mô hình có độ phức tạp tăng dần để đối chiếu toàn diện:",
    )
    add_dash_item(doc, "Nhóm mô hình tuyến tính cơ sở: ", "Hồi quy tuyến tính (Linear Regression) và Hồi quy Ridge (kết hợp chuẩn hóa dữ liệu). Nhóm này đóng vai trò thước đo chuẩn ban đầu để đánh giá mức độ phi tuyến của thị trường bất động sản.")
    add_dash_item(doc, "Nhóm mô hình tổ hợp cây quyết định: ", "Rừng ngẫu nhiên (Random Forest) và Tăng cường độ dốc (Gradient Boosting), giúp nắm bắt hiệu quả mối quan hệ phi tuyến phức tạp giữa vị trí địa lý với diện tích và chất lượng xây dựng.")
    add_dash_item(doc, "Mô hình đề xuất tối ưu (XGBoost tinh chỉnh kết hợp biến đổi logarit): ", "Áp dụng phép biến đổi logarit lên biến mục tiêu giá nhà nhằm giảm độ lệch phải của phân phối giá và hạn chế tác động cực đoan từ nhóm biệt thự siêu sang, đồng thời tìm kiếm ngẫu nhiên bộ siêu tham số tối ưu và kiểm chứng chéo 5 phần trên toàn bộ dữ liệu.")
    add_body(
        doc,
        "Hiệu năng dự đoán được đo lường đồng thời bằng bốn chỉ số tiêu chuẩn: Hệ số xác định R² (càng gần 1 càng tốt), "
        "Căn bậc hai sai số bình phương trung bình RMSE, Sai số tuyệt đối trung bình MAE và Sai số phần trăm tuyệt đối "
        "trung bình MAPE (ba chỉ số sai số càng nhỏ càng tốt).",
    )

    add_heading_2(doc, "2.3. Quy trình xử lý hệ thống")
    add_body(
        doc,
        "Toàn bộ hệ thống được tổ chức theo một quy trình khép kín gồm năm bước nối tiếp nhau, bảo đảm dữ liệu đầu vào "
        "khi người dùng tra cứu trên web được biến đổi đồng nhất với dữ liệu lúc huấn luyện mô hình (Hình 2.1).",
    )
    add_figure(
        doc,
        CHARTS_DIR / "00_system_workflow.png",
        "Hình 2.1. Quy trình xử lý tổng thể của Hệ thống Định giá và Phân tích Thị trường Bất động sản",
        width_cm=15.4,
    )

    add_heading_2(doc, "2.4. Sơ đồ hệ thống")
    add_body(
        doc,
        "Về mặt kỹ thuật, hệ thống được thiết kế theo mô hình kiến trúc bốn tầng tách biệt gồm: Tầng lưu trữ dữ liệu, "
        "Tầng huấn luyện và lưu trữ mô hình học máy, Tầng xử lý nghiệp vụ và suy luận dự đoán, và Tầng giao diện người dùng "
        "(Hình 2.2). Cách phân tầng này giúp việc bảo trì, cập nhật dữ liệu mới hoặc nâng cấp thuật toán diễn ra thuận tiện "
        "mà không ảnh hưởng đến trải nghiệm người sử dụng.",
    )
    add_figure(
        doc,
        CHARTS_DIR / "00_system_architecture.png",
        "Hình 2.2. Sơ đồ kiến trúc bốn tầng của hệ thống",
        width_cm=14.6,
    )

    # ==========================================================================
    # CHƯƠNG 3: KẾT QUẢ
    # ==========================================================================
    add_heading_1(doc, "3. Kết quả")

    add_heading_2(doc, "3.1. Tiền xử lý dữ liệu")
    add_body(
        doc,
        "Quá trình kiểm tra chất lượng dữ liệu gốc cho thấy không có giá trị khuyết nhưng tồn tại các bản ghi trùng mã "
        "nhà (do cùng một căn được bán lại nhiều lần trong giai đoạn khảo sát) và một số điểm lỗi nhập liệu rõ rệt. "
        "Bên cạnh việc làm sạch, nhóm đã thiết kế thêm 14 đặc trưng mới mang ý nghĩa kinh tế - không gian để nâng tổng "
        "số biến đầu vào lên 32 đặc trưng (Bảng 3.1).",
    )
    add_standard_table(
        doc,
        caption="Bảng 3.1. Tổng hợp kết quả tiền xử lý và xây dựng đặc trưng",
        headers=["Hạng mục xử lý", "Nội dung thực hiện", "Kết quả đạt được"],
        rows=[
            ["Kiểm tra giá trị khuyết", "Rà soát toàn bộ 21 cột trên 21.613 bản ghi ban đầu.", f"{clean['missing_values_before']} giá trị khuyết"],
            ["Xử lý bản ghi trùng mã", "Sắp xếp theo thời gian giao dịch và giữ lại lần bán gần nhất cho mỗi căn nhà.", f"Loại bỏ {fmt_int(clean['duplicate_ids_removed'])} bản ghi trùng"],
            ["Lọc nhiễu và lỗi nhập liệu", "Loại bỏ các căn ghi nhận 0 phòng ngủ, 0 phòng tắm hoặc lỗi nhập 33 phòng ngủ trong diện tích 1.620 sqft.", f"Loại bỏ {fmt_int(clean['anomalies_removed'])} bản ghi bất thường"],
            ["Tập dữ liệu sạch", "Chuẩn hóa kiểu ngày giao dịch, số tầng và mã bưu chính.", f"Còn lại {fmt_int(clean['clean_rows'])} giao dịch hợp lệ"],
            ["Tạo đặc trưng mới", "Bổ sung tuổi nhà, tuổi sử dụng sau cải tạo, khoảng cách tới trung tâm Seattle, tỷ lệ diện tích tầng hầm/khuôn viên/lân cận và tương tác cấp độ xây dựng × diện tích.", f"Tổng cộng {mod['num_features']} đặc trưng đầu vào"],
        ],
        col_widths_cm=[3.8, 8.2, 4.0],
        left_cols={0, 1},
    )

    add_heading_2(doc, "3.2. Phân tích dữ liệu khám phá")
    add_body(
        doc,
        f"Kết quả thống kê trên {fmt_int(clean['clean_rows'])} giao dịch sạch cho thấy giá nhà tại hạt King có mức "
        f"trung bình là {fmt_int(eda['price_mean'])} USD, mức trung vị là {fmt_int(eda['price_median'])} USD (dao động "
        f"từ {fmt_int(eda['price_min'])} USD đến {fmt_int(eda['price_max'])} USD), với đơn giá trung vị đạt "
        f"{fmt_dec(eda['price_per_sqft_median'], 2)} USD/sqft. Như thể hiện ở Hình 3.1, phân phối giá gốc bị lệch phải "
        f"rất mạnh do sự xuất hiện của các bất động sản cao cấp; sau khi biến đổi logarit cơ số 10, phân phối trở nên "
        f"cân đối gần với phân phối chuẩn. Đây là cơ sở định lượng quan trọng để nhóm áp dụng kỹ thuật biến đổi logarit "
        f"khi huấn luyện mô hình dự đoán.",
    )
    add_figure(doc, CHARTS_DIR / "01_price_distribution.png", "Hình 3.1. Phân phối giá nhà trước và sau khi biến đổi logarit cơ số 10", 15.0)

    add_body(
        doc,
        f"Xét ma trận tương quan tại Hình 3.2, bốn yếu tố có mối liên hệ tuyến tính cùng chiều mạnh nhất với giá bán gồm: "
        f"diện tích sử dụng (r = {fmt_dec(eda['top_correlations']['sqft_living'], 2)}), cấp độ chất lượng xây dựng "
        f"(r = {fmt_dec(eda['top_correlations']['grade'], 2)}), diện tích phần nổi (r = {fmt_dec(eda['top_correlations']['sqft_above'], 2)}) "
        f"và diện tích trung bình 15 căn nhà lân cận (r = {fmt_dec(eda['top_correlations']['sqft_living15'], 2)}). "
        f"Ở chiều ngược lại, khoảng cách đến trung tâm thành phố Seattle có tương quan nghịch "
        f"(r = {fmt_dec(eda['top_correlations']['dist_seattle_km'], 2)}), phản ánh đúng quy luật nhà càng gần khu vực "
        f"kinh tế trung tâm thì giá trị càng cao. Đáng chú ý, nhóm nhà giáp biển hoặc giáp hồ (gồm {fmt_int(eda['waterfront_count'])} căn) "
        f"có giá trung vị đạt {fmt_int(eda['waterfront_median_price'])} USD, cao gấp "
        f"{fmt_dec(eda['waterfront_median_price']/eda['non_waterfront_median_price'], 1)} lần nhóm nhà không giáp mặt nước "
        f"({fmt_int(eda['non_waterfront_median_price'])} USD).",
    )
    add_figure(doc, CHARTS_DIR / "02_correlation_heatmap.png", "Hình 3.2. Ma trận tương quan giữa các đặc trưng chính và giá nhà", 14.2)
    add_figure(doc, CHARTS_DIR / "03_key_features_vs_price.png", "Hình 3.3. Quan hệ giữa diện tích sử dụng, cấp độ xây dựng và giá nhà", 15.0)

    add_body(
        doc,
        "Phân tích theo không gian địa lý và trục thời gian (Hình 3.4 đến Hình 3.6) chỉ ra hai đặc điểm nổi bật của thị "
        "trường hạt King. Thứ nhất, mặt bằng giá cao tập trung rõ rệt quanh trung tâm Seattle và ven hồ Washington, dẫn "
        "đầu là các mã vùng 98039 (Medina, giá trung vị 1.905.000 USD), 98004 (Bellevue, 1.150.000 USD) và 98040 "
        "(Mercer Island, 993.750 USD). Thứ hai, hoạt động giao dịch mang tính mùa vụ rất rõ: lượng giao dịch tăng mạnh "
        "vào mùa xuân - hè (tháng 5 đến tháng 7 năm 2014 và tháng 3 đến tháng 4 năm 2015) rồi giảm sâu vào mùa đông "
        "(tháng 11 năm 2014 đến tháng 1 năm 2015), trong khi giá trung vị vẫn giữ xu hướng tăng nhẹ sang đầu năm 2015.",
    )
    add_figure(doc, CHARTS_DIR / "04_geographic_price_map.png", "Hình 3.4. Bản đồ phân bố giá bất động sản theo tọa độ địa lý tại hạt King", 13.8)
    add_figure(doc, CHARTS_DIR / "05_market_trend_monthly.png", "Hình 3.5. Diễn biến giá nhà và khối lượng giao dịch theo từng tháng (05/2014 – 05/2015)", 15.0)
    add_figure(doc, CHARTS_DIR / "06_top_zipcodes.png", "Hình 3.6. Mười mã bưu chính có mức giá nhà trung vị cao nhất", 14.5)

    add_heading_2(doc, "3.3. Xây dựng và đánh giá mô hình")
    add_body(
        doc,
        "Bảng 3.2 trình bày kết quả đánh giá chi tiết của 6 mô hình trên cùng tập kiểm thử độc lập (4.284 căn nhà). "
        "Kết quả thực nghiệm khẳng định nhóm mô hình cây quyết định tăng cường vượt trội rõ rệt so với nhóm hồi quy "
        "tuyến tính truyền thống (hệ số R² tăng từ 0,7780 lên xấp xỉ 0,90 và sai số phần trăm trung bình giảm gần một nửa).",
    )

    vn_model_names = {
        "Linear Regression": "Hồi quy tuyến tính (Linear Regression)",
        "Ridge Regression": "Hồi quy Ridge (Ridge Regression)",
        "Random Forest": "Rừng ngẫu nhiên (Random Forest)",
        "Gradient Boosting": "Tăng cường độ dốc (Gradient Boosting)",
        "XGBoost (Baseline)": "XGBoost cơ bản",
        "XGBoost (Tuned + Log-Target)": "XGBoost tinh chỉnh + Biến đổi logarit",
    }
    model_rows = []
    for k_name, m_val in mod["model_results"].items():
        model_rows.append([
            vn_model_names.get(k_name, k_name),
            fmt_dec(m_val["R2"], 4),
            f"{fmt_int(m_val['RMSE'])} USD",
            f"{fmt_int(m_val['MAE'])} USD",
            f"{fmt_dec(m_val['MAPE_pct'], 2)}%",
        ])

    add_standard_table(
        doc,
        caption="Bảng 3.2. So sánh hiệu năng các mô hình trên tập kiểm thử (20% dữ liệu)",
        headers=["Tên mô hình", "R²", "RMSE", "MAE", "MAPE"],
        rows=model_rows,
        col_widths_cm=[6.2, 1.9, 2.8, 2.8, 2.3],
        left_cols={0},
    )

    add_body(
        doc,
        f"Nhóm lựa chọn mô hình XGBoost tinh chỉnh kết hợp biến đổi logarit để triển khai chính thức vì đây là mô hình "
        f"đạt sai số tuyệt đối trung bình thấp nhất (MAE = {fmt_int(best_m['MAE'])} USD) và sai số phần trăm trung bình "
        f"thấp nhất (MAPE = {fmt_dec(best_m['MAPE_pct'], 2)}%), đồng thời giữ hệ số xác định cao (R² = {fmt_dec(best_m['R2'], 4)}). "
        f"Mặc dù mô hình Gradient Boosting đạt R² nhỉnh hơn nhẹ trên một lần chia kiểm thử do ít chịu độ lệch ở một vài "
        f"căn biệt thự siêu sang, mô hình XGBoost biến đổi logarit lại cho độ chính xác cân bằng và thực tiễn hơn trên "
        f"đại đa số giao dịch. Khi thực hiện kiểm chứng chéo 5 phần trên toàn bộ tập dữ liệu, mô hình đạt R² trung bình "
        f"{fmt_dec(mod['cv_5fold_r2_mean'], 4)} ± {fmt_dec(mod['cv_5fold_r2_std'], 4)} và RMSE trung bình "
        f"{fmt_int(mod['cv_5fold_rmse_mean'])} ± {fmt_int(mod['cv_5fold_rmse_std'])} USD, chứng tỏ khả năng tổng quát "
        f"hóa ổn định và không bị quá khớp.",
    )
    add_figure(doc, CHARTS_DIR / "07_model_comparison.png", "Hình 3.7. So sánh hệ số R² và sai số RMSE giữa các mô hình học máy", 15.0)
    add_figure(doc, CHARTS_DIR / "08_actual_vs_predicted.png", "Hình 3.8. Biểu đồ đối chiếu giá thực tế - giá dự đoán và phân phối sai số", 15.0)
    add_figure(doc, CHARTS_DIR / "09_feature_importance.png", "Hình 3.9. Mười lăm đặc trưng có mức độ đóng góp cao nhất trong mô hình tối ưu", 14.4)

    add_heading_2(doc, "3.4. Giao diện người dùng")
    add_body(
        doc,
        "Để đưa kết quả nghiên cứu vào sử dụng thực tế, nhóm đã phát triển ứng dụng web tương tác trên nền tảng Streamlit "
        "(tệp app.py) kết hợp thư viện đồ họa động Plotly. Giao diện được thiết kế tối giản, trực quan, chia thành ba "
        "phân hệ chức năng độc lập:",
    )
    add_dash_item(doc, "Phân hệ Định giá bất động sản: ", "Người dùng chọn mã bưu chính và nhập các thông số căn nhà (diện tích sử dụng, diện tích đất, số phòng ngủ, số phòng tắm, số tầng, cấp độ xây dựng, năm xây dựng, yếu tố giáp mặt nước...). Hệ thống tự động điền tọa độ trung tâm mã vùng, tính toán tức thời giá trị ước tính kèm khoảng giá hợp lý (±7,7% theo sai số trung vị), so sánh đơn giá với mặt bằng khu vực và hiển thị biểu đồ độ nhạy khi diện tích thay đổi.")
    add_dash_item(doc, "Phân hệ Phân tích xu hướng thị trường: ", "Hiển thị các chỉ số tổng quan toàn thị trường, biểu đồ động về biến động giá và lượng giao dịch theo tháng, bản đồ phân bố không gian cho phép di chuột xem thông tin từng căn và bảng xếp hạng chi tiết 70 mã bưu chính.")
    add_dash_item(doc, "Phân hệ Hiệu năng mô hình và dữ liệu: ", "Công khai kết quả đối chiếu 6 mô hình, biểu đồ mức độ quan trọng của các đặc trưng, kết quả kiểm chứng chéo 5 phần và độ chính xác theo từng phân khúc giá nhằm tăng tính minh bạch cho người sử dụng.")

    add_heading_2(doc, "3.5. Kiểm thử và cải tiến")
    add_body(
        doc,
        "Hệ thống đã được kiểm thử đồng thời ở hai mức độ: kiểm thử tự động giao diện ứng dụng (bảo đảm cả ba phân hệ "
        "khởi chạy mượt mà, không phát sinh ngoại lệ và thời gian suy luận dự đoán dưới 0,1 giây) và kiểm thử chất lượng "
        "dự đoán theo từng phân khúc giá nhà (Bảng 3.3).",
    )
    seg_rows = []
    seg_vn = {
        "< $300k": "Dưới 300.000 USD",
        "$300k - $600k": "Từ 300.000 đến 600.000 USD",
        "$600k - $1M": "Từ 600.000 đến 1.000.000 USD",
        "> $1M": "Trên 1.000.000 USD",
    }
    for s_k, s_v in mod["segment_metrics"].items():
        seg_rows.append([
            seg_vn.get(s_k, s_k),
            fmt_int(s_v["count"]),
            f"{fmt_int(s_v['MAE'])} USD",
            f"{fmt_dec(s_v['MAPE_pct'], 2)}%",
        ])
    add_standard_table(
        doc,
        caption="Bảng 3.3. Kết quả đánh giá sai số của mô hình tối ưu theo từng phân khúc giá",
        headers=["Phân khúc giá nhà", "Số mẫu kiểm thử", "MAE", "MAPE"],
        rows=seg_rows,
        col_widths_cm=[5.6, 3.2, 3.8, 3.4],
        left_cols={0},
    )
    add_body(
        doc,
        "Bảng 3.3 cho thấy mô hình hoạt động đặc biệt chính xác ở hai phân khúc giao dịch chủ đạo là từ 300.000 đến "
        "600.000 USD (MAPE chỉ 9,79%) và từ 600.000 đến 1.000.000 USD (MAPE đạt 10,04%). Từ phân tích sai số, nhóm đã "
        "thực hiện ba cải tiến mang lại hiệu quả trực tiếp: (1) Bổ sung đặc trưng khoảng cách đến trung tâm Seattle và "
        "chỉ số chất lượng tổng hợp, giúp đặc trưng mới chiếm tỷ trọng quan trọng hàng đầu trong mô hình; (2) Áp dụng "
        "biến đổi logarit lên giá nhà giúp giảm rõ rệt sai số phần trăm ở nhóm nhà phổ thông; và (3) Tự động ước lượng "
        "tọa độ cùng diện tích lân cận theo mã bưu chính trên giao diện web giúp người dùng không chuyên vẫn thao tác thuận tiện.",
    )

    # ==========================================================================
    # CHƯƠNG 4: TÁC ĐỘNG DỰ KIẾN
    # ==========================================================================
    add_heading_1(doc, "4. Tác động dự kiến")

    add_heading_2(doc, "4.1. Thành quả đạt được và lợi ích mang lại")
    add_dash_item(doc, "Nâng cao hiệu quả thẩm định giá: ", "Rút ngắn thời gian định giá từ nhiều ngày khảo sát thủ công xuống còn dưới 0,1 giây với sai số phần trăm trung bình khoảng 11,2% và độ tin cậy cao.")
    add_dash_item(doc, "Tăng cường tính minh bạch của thị trường: ", "Cung cấp cơ sở tham chiếu khách quan theo từng mã vùng, giúp người mua tránh rủi ro trả giá vượt mức và hỗ trợ người bán thiết lập mức giá niêm yết sát với thị trường.")
    add_dash_item(doc, "Hỗ trợ ra quyết định dựa trên dữ liệu: ", "Giúp nhà đầu tư và đơn vị tư vấn bất động sản nhanh chóng nắm bắt quy luật mùa vụ, nhận diện khu vực có giá trị cao và đánh giá tác động của việc cải tạo công trình tới giá trị tài sản.")

    add_heading_2(doc, "4.2. Hướng phát triển trong tương lai")
    add_dash_item(doc, "Mở rộng dự báo chuỗi thời gian và biến số vĩ mô: ", "Thu thập dữ liệu giao dịch kéo dài nhiều năm kết hợp các yếu tố kinh tế vĩ mô (lãi suất cho vay mua nhà, lạm phát, tăng trưởng thu nhập) để xây dựng mô hình dự báo biến động giá trong tương lai.")
    add_dash_item(doc, "Tích hợp công cụ giải thích kết quả dự đoán: ", "Ứng dụng phương pháp giải thích mô hình (như giá trị Shapley) trực tiếp trên giao diện web để chỉ rõ từng thuộc tính đã làm tăng hoặc giảm giá trị căn nhà bao nhiêu USD.")
    add_dash_item(doc, "Bản địa hóa dữ liệu và học đa phương thức: ", "Xây dựng quy trình thu thập dữ liệu nhà đất tại các đô thị lớn của Việt Nam (như Hà Nội, Thành phố Hồ Chí Minh), đồng thời kết hợp thị giác máy tính để đánh giá hiện trạng nội - ngoại thất qua hình ảnh thực tế.")

    # ==========================================================================
    # CHƯƠNG 5: KẾT LUẬN
    # ==========================================================================
    add_heading_1(doc, "5. Kết luận")
    add_body(
        doc,
        f"Dự án đã hoàn thành toàn diện các mục tiêu đề ra đối với Đề tài 11: xây dựng Hệ thống Định giá Bất động sản "
        f"và Phân tích Xu hướng Thị trường. Từ {fmt_int(clean['raw_rows'])} bản ghi giao dịch gốc, nhóm đã thiết lập "
        f"quy trình làm sạch chặt chẽ, phát triển 32 đặc trưng đầu vào giàu giá trị phân tích, khám phá rõ quy luật "
        f"không gian - mùa vụ của thị trường và tiến hành thực nghiệm so sánh 6 mô hình học máy khác nhau. Mô hình tối ưu "
        f"XGBoost tinh chỉnh kết hợp biến đổi logarit đạt kết quả nổi bật với R² kiểm chứng chéo 5 phần đạt "
        f"{fmt_dec(mod['cv_5fold_r2_mean'], 4)}, MAE đạt {fmt_int(best_m['MAE'])} USD và MAPE đạt {fmt_dec(best_m['MAPE_pct'], 2)}%.",
    )
    add_body(
        doc,
        "Song song với kết quả mô hình, ứng dụng web trực quan xây dựng bằng Streamlit đã hiện thực hóa giải pháp từ "
        "môi trường nghiên cứu thành công cụ tra cứu hoàn chỉnh, dễ sử dụng. Đây là nền tảng kỹ thuật vững chắc để tiếp "
        "tục mở rộng sang dữ liệu thị trường thực tế tại Việt Nam và tích hợp các tính năng dự báo chuyên sâu trong các "
        "giai đoạn phát triển tiếp theo.",
    )

    # ==========================================================================
    # CHƯƠNG 6: NHẬN XÉT CỦA GIẢNG VIÊN
    # ==========================================================================
    add_heading_1(doc, "6. Nhận xét của giảng viên")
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

    fb_lines = [
        "Nhận xét chung: ....................................................................................................................................",
        "...........................................................................................................................................................",
        "...........................................................................................................................................................",
        "...........................................................................................................................................................",
        "Điểm đánh giá: .............................. / 10",
        "",
        "                                                                                Giảng viên hướng dẫn",
        "                                                                            (Ký và ghi rõ họ tên)",
        "",
        "",
    ]
    fb_cell.text = ""
    for idx, line in enumerate(fb_lines):
        p = fb_cell.paragraphs[0] if idx == 0 else fb_cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(line)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12.5)
        r.font.color.rgb = BLACK

    doc.save(str(OUTPUT_DOCX))
    print(f"Da tao thanh cong Bao cao cuoi khoa chuan van ban Viet Nam: {OUTPUT_DOCX}")


if __name__ == "__main__":
    build_report()

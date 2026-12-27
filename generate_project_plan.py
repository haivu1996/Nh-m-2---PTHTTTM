"""
Tạo tài liệu Kế hoạch dự án (Ke_Hoach_Du_An_De_Tai_11.docx)
theo đúng chuẩn thể thức văn bản Việt Nam (Nghị định 30/2020/NĐ-CP):
  - Khổ A4 (21 x 29.7 cm), căn lề: Trái 3.0 cm, Phải 2.0 cm, Trên 2.0 cm, Dưới 2.0 cm
  - Phông chữ thống nhất: Times New Roman, cỡ chữ nội dung 13 pt, giãn dòng 1.3
  - Ngôn ngữ mạch lạc, rõ ràng, logic, thuần Việt
"""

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
        p.paragraph_format.line_spacing = 1.25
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
    r_mon = p_mon.add_run("PHÁT TRIỂN HỆ THỐNG THÔNG MINH")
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
        (
            "Môn học",
            [("", "Phát triển hệ thống thông minh")],
            WD_ALIGN_PARAGRAPH.LEFT,
        ),
        (
            "Tên nhóm",
            [("", "Nhóm Đề tài 11")],
            WD_ALIGN_PARAGRAPH.LEFT,
        ),
        (
            "Trưởng nhóm /\nCác thành viên nhóm",
            [
                ("Trưởng nhóm: ", "Vũ Hoàng Hải — Mã sinh viên: K25DTCN286"),
                ("Thành viên: ", "Vũ Mai Anh — Mã sinh viên: K23DTCN328"),
            ],
            WD_ALIGN_PARAGRAPH.LEFT,
        ),
        (
            "Tên đề tài",
            [
                ("Đề tài 11: ", "Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường"),
            ],
            WD_ALIGN_PARAGRAPH.LEFT,
        ),
        (
            "Mục tiêu",
            [
                ("- ", "Xây dựng quy trình làm sạch dữ liệu và tạo đặc trưng chuyên sâu nhằm khai thác hiệu quả các yếu tố ảnh hưởng đến giá nhà như vị trí địa lý, quy mô diện tích, chất lượng xây dựng và thời điểm giao dịch."),
                ("- ", "Thực hiện phân tích dữ liệu khám phá và đánh giá xu hướng thị trường nhà ở theo tháng, theo mùa vụ, theo mã bưu chính và theo từng phân khúc giá."),
                ("- ", "Huấn luyện, so sánh và tinh chỉnh nhiều thuật toán học máy hồi quy để tìm ra mô hình định giá có độ chính xác cao, ổn định (đạt hệ số xác định R² trên 0,88 và sai số phần trăm trung bình dưới 15%)."),
                ("- ", "Phát triển ứng dụng web thân thiện giúp người dùng nhập thông tin bất động sản để nhận giá ước tính tức thời kèm khoảng giá tham khảo và xem trực quan diễn biến thị trường."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
        (
            "Tóm tắt",
            [
                ("", "Trong lĩnh vực bất động sản, giá trị mỗi căn nhà chịu chi phối đồng thời bởi nhiều yếu tố phức tạp như vị trí, diện tích sử dụng, tình trạng công trình và biến động cung cầu theo thời gian. Việc định giá theo cách truyền thống thường dựa nhiều vào cảm tính, tốn thời gian và dễ tạo ra sự chênh lệch thông tin giữa bên mua và bên bán. Dự án này tập trung xây dựng một hệ thống định giá bất động sản tự động kết hợp phân tích xu hướng thị trường dựa trên công nghệ học máy. Sử dụng bộ dữ liệu giao dịch nhà ở thực tế tại hạt King (bang Washington, Hoa Kỳ), nhóm triển khai quy trình khép kín từ làm sạch dữ liệu, xây dựng 32 đặc trưng đầu vào, đánh giá so sánh 6 mô hình học máy khác nhau cho tới đóng gói mô hình tối ưu vào một ứng dụng web trực quan, phục vụ tra cứu và hỗ trợ ra quyết định hiệu quả."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
        (
            "Phương pháp",
            [
                ("1. Tiền xử lý và tạo đặc trưng: ", "Chuẩn hóa định dạng ngày giao dịch, số tầng và mã vùng; loại bỏ các mã nhà trùng lặp (giữ lại giao dịch mới nhất) và lọc bỏ bản ghi bất thường (như nhà có 0 phòng ngủ, 0 phòng tắm hoặc lỗi nhập 33 phòng ngủ). Bổ sung 14 đặc trưng mới mang ý nghĩa thực tiễn như tuổi nhà, tuổi sử dụng sau cải tạo, khoảng cách theo đường chim bay tới trung tâm thành phố Seattle, tỷ lệ diện tích tầng hầm, tỷ lệ diện tích so với khu lân cận và chỉ số chất lượng tổng hợp."),
                ("2. Phân tích khám phá và xu hướng thị trường: ", "Thống kê mô tả, kiểm tra phân phối giá nhà trước và sau khi lấy logarit, xây dựng ma trận tương quan, biểu diễn bản đồ phân bố giá theo kinh độ - vĩ độ, đồng thời tổng hợp biến động giá và lượng giao dịch theo từng tháng."),
                ("3. Huấn luyện và tối ưu mô hình: ", "Chia dữ liệu sạch theo tỷ lệ 80% huấn luyện và 20% kiểm thử; lần lượt xây dựng và đối chiếu 6 mô hình gồm Hồi quy tuyến tính, Hồi quy Ridge, Rừng ngẫu nhiên (Random Forest), Gradient Boosting, XGBoost cơ bản và XGBoost tinh chỉnh siêu tham số kết hợp biến đổi logarit biến mục tiêu. Áp dụng kiểm chứng chéo 5 phần để đảm bảo mô hình không bị quá khớp."),
                ("4. Đánh giá và triển khai ứng dụng: ", "Đánh giá mô hình bằng 4 thước đo chuẩn (R², RMSE, MAE, MAPE) và phân tích sai số theo từng phân khúc giá; lưu trữ mô hình tối ưu và xây dựng giao diện web tương tác bằng thư viện Streamlit."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
        (
            "Dữ liệu",
            [
                ("Nguồn dữ liệu: ", "Bộ dữ liệu giao dịch mua bán nhà ở tại hạt King, bang Washington, Hoa Kỳ (tệp kc_house_data.csv)."),
                ("Quy mô và phạm vi: ", "Gồm 21.613 bản ghi giao dịch ban đầu (sau khi làm sạch còn 21.419 giao dịch hợp lệ), ghi nhận từ tháng 05/2014 đến tháng 05/2015 trên địa bàn 70 mã bưu chính khác nhau."),
                ("Cấu trúc thuộc tính (21 cột gốc): ", "Bao gồm 4 nhóm chính: (i) Thông tin giao dịch (mã định danh, ngày bán, giá bán thực tế); (ii) Quy mô không gian (số phòng ngủ, số phòng tắm, diện tích sử dụng, diện tích đất, số tầng, diện tích tầng trên, diện tích tầng hầm); (iii) Chất lượng công trình (giáp mặt nước, điểm tầm nhìn, tình trạng bảo trì, cấp độ xây dựng từ 1 đến 13, năm xây dựng, năm cải tạo); và (iv) Vị trí địa lý (mã vùng, vĩ độ, kinh độ, diện tích trung bình của 15 căn nhà lân cận)."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
        (
            "Đầu ra mong muốn đạt được",
            [
                ("1. Sổ tay phân tích và thực nghiệm (.ipynb): ", "Ghi chép đầy đủ, minh bạch toàn bộ quy trình từ mô tả dữ liệu, làm sạch, trực quan hóa, tạo đặc trưng đến huấn luyện và so sánh kết quả 6 mô hình."),
                ("2. Mô hình định giá tối ưu: ", "Hoạt động ổn định với độ chính xác cao trên tập kiểm thử (R² đạt khoảng 0,89 đến 0,90; kiểm chứng chéo 5 phần đạt R² khoảng 0,905; sai số phần trăm trung bình khoảng 11,2%)."),
                ("3. Ứng dụng web định giá và phân tích thị trường: ", "Gồm 3 chức năng hoàn chỉnh: định giá căn nhà kèm khoảng giá hợp lý và biểu đồ phân tích độ nhạy; bảng điều khiển theo dõi xu hướng thị trường theo tháng và theo khu vực; trang công khai hiệu năng các mô hình."),
                ("4. Báo cáo dự án cuối khóa (.docx): ", "Trình bày đúng quy chuẩn văn bản hành chính - học thuật Việt Nam, có đầy đủ sơ đồ hệ thống, bảng số liệu và biểu đồ minh họa."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
        (
            "Vai trò của từng thành viên trong nhóm",
            [
                ("- Vũ Hoàng Hải (Mã SV: K25DTCN286 — Trưởng nhóm, đóng góp 50%): ", "Phụ trách điều phối chung tiến độ dự án; thiết kế kiến trúc hệ thống; xây dựng quy trình tiền xử lý dữ liệu và tạo đặc trưng; huấn luyện, tinh chỉnh siêu tham số và kiểm chứng chéo các mô hình học máy; tích hợp bộ suy luận dự đoán vào ứng dụng web."),
                ("- Vũ Mai Anh (Mã SV: K23DTCN328 — Thành viên, đóng góp 50%): ", "Phụ trách phân tích dữ liệu khám phá và phân tích xu hướng thị trường; thiết kế và hoàn thiện giao diện người dùng trên nền tảng Streamlit; thực hiện kiểm thử hệ thống, phân tích sai số theo phân khúc giá và biên tập kế hoạch, báo cáo tổng kết dự án."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
        (
            "Tóm tắt lịch trình",
            [
                ("- Tuần 1 (Khởi động và khảo sát): ", "Xác định phạm vi bài toán, phân công công việc, khảo sát dữ liệu gốc và hoàn thiện bản Kế hoạch dự án."),
                ("- Tuần 2 (Xử lý dữ liệu và khám phá): ", "Làm sạch dữ liệu, loại bỏ giá trị bất thường, xây dựng 32 đặc trưng và vẽ các biểu đồ phân tích xu hướng thị trường."),
                ("- Tuần 3 (Xây dựng và tối ưu mô hình): ", "Huấn luyện 6 mô hình học máy, tinh chỉnh siêu tham số cho XGBoost, thực hiện kiểm chứng chéo 5 phần và đánh giá độ chính xác."),
                ("- Tuần 4 (Phát triển ứng dụng web): ", "Xây dựng giao diện web 3 phân hệ bằng Streamlit, kết nối mô hình đã huấn luyện và kiểm tra tốc độ phản hồi."),
                ("- Tuần 5 (Kiểm thử và hoàn thiện báo cáo): ", "Kiểm thử toàn diện trên các kịch bản thực tế, rà soát sổ tay thực nghiệm, hoàn thiện báo cáo cuối khóa và chuẩn bị thuyết trình."),
            ],
            WD_ALIGN_PARAGRAPH.JUSTIFY,
        ),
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

    for label, content_lines, align in rows_spec:
        row = table.rows[rows_spec.index((label, content_lines, align))]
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

        add_lines_to_cell(c_right, content_lines, align=align)

    # Phần ngày tháng và chữ ký chuẩn văn bản Việt Nam
    p_sig = doc.add_paragraph()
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
    print(f"Da tao thanh cong Ke hoach du an chuan van ban Viet Nam: {OUTPUT_DOCX}")


if __name__ == "__main__":
    build_project_plan()

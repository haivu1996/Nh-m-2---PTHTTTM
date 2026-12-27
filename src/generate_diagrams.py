"""
Tạo sơ đồ quy trình xử lý (Mục 2.3) và sơ đồ kiến trúc hệ thống (Mục 2.4)
bằng ngôn ngữ thuần Việt, rõ ràng, trang trọng phục vụ báo cáo cuối khóa.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE_DIR = Path(__file__).resolve().parent.parent
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]


def draw_box(ax, x, y, w, h, title, subtitle="", facecolor="#F1F5F9", edgecolor="#1E3A8A", title_color="#0F172A", fontsize=9.2):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.018,rounding_size=0.025",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=1.6
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center",
                fontsize=fontsize - 1.4, color="#334155")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color)


def draw_arrow(ax, x1, y1, x2, y2, color="#334155"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4",
        color=color, linewidth=1.5
    )
    ax.add_patch(arr)


def generate_workflow_diagram():
    """Mục 2.3: Quy trình xử lý tổng thể của hệ thống."""
    fig, ax = plt.subplots(figsize=(13, 4.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.93, "QUY TRÌNH XỬ LÝ TỔNG THỂ CỦA HỆ THỐNG ĐỊNH GIÁ VÀ PHÂN TÍCH THỊ TRƯỜNG",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A")

    steps = [
        ("1. Thu thập dữ liệu", "Dữ liệu giao dịch nhà ở\nKing County\n(21.613 bản ghi, 21 cột)", "#EFF6FF", "#1E40AF", "#1E3A8A"),
        ("2. Tiền xử lý & tạo biến", "Loại trùng lặp, lọc nhiễu\nXây dựng 32 đặc trưng:\ntuổi nhà, khoảng cách...", "#F0FDF4", "#15803D", "#14532D"),
        ("3. Khám phá & Xu hướng", "Phân tích phân phối giá,\ntương quan, bản đồ vùng,\nxu hướng theo tháng", "#FEFCE8", "#A16207", "#713F12"),
        ("4. Huấn luyện & Tối ưu", "So sánh 6 mô hình học máy\nTối ưu siêu tham số &\nKiểm chứng chéo 5 phần", "#FAF5FF", "#7E22CE", "#581C87"),
        ("5. Triển khai ứng dụng", "Ứng dụng web trực quan:\nĐịnh giá tức thời &\nBiểu đồ thị trường", "#FFF1F2", "#BE123C", "#881337"),
    ]

    w = 0.165
    h = 0.56
    gap = 0.032
    start_x = 0.025
    y = 0.22

    for i, (title, sub, fc, ec, tc) in enumerate(steps):
        x = start_x + i * (w + gap)
        draw_box(ax, x, y, w, h, title, sub, facecolor=fc, edgecolor=ec, title_color=tc, fontsize=9.0)
        if i < len(steps) - 1:
            draw_arrow(ax, x + w + 0.003, y + h / 2, x + w + gap - 0.003, y + h / 2)

    ax.annotate(
        "",
        xy=(start_x + 1 * (w + gap) + w / 2, y - 0.01),
        xytext=(start_x + 4 * (w + gap) + w / 2, y - 0.01),
        arrowprops=dict(arrowstyle="-|>", connectionstyle="arc3,rad=0.12", color="#475569", lw=1.4, ls="--"),
    )
    ax.text(0.58, 0.06, "Vòng lặp kiểm thử, đánh giá sai số và cập nhật mô hình định kỳ",
            ha="center", va="center", fontsize=8.8, style="italic", color="#334155")

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "00_system_workflow.png", dpi=180, bbox_inches="tight")
    plt.close()


def generate_architecture_diagram():
    """Mục 2.4: Sơ đồ kiến trúc 4 tầng của hệ thống."""
    fig, ax = plt.subplots(figsize=(11.5, 7.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.955, "SƠ ĐỒ KIẾN TRÚC TỔNG THỂ 4 TẦNG CỦA HỆ THỐNG",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    # Tầng 1: Giao diện người dùng
    l1_bg = FancyBboxPatch((0.04, 0.72), 0.92, 0.18, boxstyle="round,pad=0.01,rounding_size=0.02",
                           facecolor="#F8FAFC", edgecolor="#64748B", linewidth=1.2, linestyle="--")
    ax.add_patch(l1_bg)
    ax.text(0.06, 0.875, "TẦNG 1: GIAO DIỆN NGƯỜI DÙNG (Ứng dụng Web xây dựng bằng Streamlit)",
            fontsize=9.3, fontweight="bold", color="#1E293B")
    draw_box(ax, 0.07, 0.74, 0.26, 0.11, "Phân hệ Định giá nhà ở", "Nhập thông số và nhận giá ước tính", "#EFF6FF", "#1E40AF", "#1E3A8A", 8.8)
    draw_box(ax, 0.37, 0.74, 0.26, 0.11, "Phân hệ Xu hướng Thị trường", "Biểu đồ theo tháng, mã vùng, bản đồ", "#EFF6FF", "#1E40AF", "#1E3A8A", 8.8)
    draw_box(ax, 0.67, 0.74, 0.26, 0.11, "Phân hệ Đánh giá Mô hình", "Chỉ số R², RMSE, mức độ quan trọng", "#EFF6FF", "#1E40AF", "#1E3A8A", 8.8)

    # Tầng 2: Xử lý nghiệp vụ & Suy luận
    l2_bg = FancyBboxPatch((0.04, 0.47), 0.92, 0.19, boxstyle="round,pad=0.01,rounding_size=0.02",
                           facecolor="#F0FDF4", edgecolor="#4ADE80", linewidth=1.2, linestyle="--")
    ax.add_patch(l2_bg)
    ax.text(0.06, 0.635, "TẦNG 2: XỬ LÝ NGHIỆP VỤ VÀ SUY LUẬN DỰ ĐOÁN",
            fontsize=9.3, fontweight="bold", color="#14532D")
    draw_box(ax, 0.07, 0.495, 0.26, 0.115, "Bộ biến đổi đặc trưng", "Tính tuổi nhà, khoảng cách trung tâm,\ncác tỷ lệ diện tích và chất lượng", "#DCFCE7", "#15803D", "#14532D", 8.6)
    draw_box(ax, 0.37, 0.495, 0.26, 0.115, "Dịch vụ dự đoán định giá", "Tính giá ước tính, khoảng tin cậy\nvà so sánh mặt bằng cùng khu vực", "#DCFCE7", "#15803D", "#14532D", 8.6)
    draw_box(ax, 0.67, 0.495, 0.26, 0.115, "Bộ phân tích thị trường", "Tổng hợp biến động giá theo thời gian,\nphân khúc giá và từng mã bưu chính", "#DCFCE7", "#15803D", "#14532D", 8.6)

    # Tầng 3: Huấn luyện & Lưu trữ mô hình học máy
    l3_bg = FancyBboxPatch((0.04, 0.23), 0.92, 0.18, boxstyle="round,pad=0.01,rounding_size=0.02",
                           facecolor="#FAF5FF", edgecolor="#C084FC", linewidth=1.2, linestyle="--")
    ax.add_patch(l3_bg)
    ax.text(0.06, 0.385, "TẦNG 3: HUẤN LUYỆN VÀ LƯU TRỮ MÔ HÌNH HỌC MÁY",
            fontsize=9.3, fontweight="bold", color="#581C87")
    draw_box(ax, 0.07, 0.255, 0.41, 0.105, "Quy trình huấn luyện và tối ưu hóa", "Hồi quy tuyến tính, Ridge, Rừng ngẫu nhiên, Gradient Boosting,\nXGBoost (biến đổi logarit) + Kiểm chứng chéo 5 phần", "#F3E8FF", "#7E22CE", "#581C87", 8.5)
    draw_box(ax, 0.52, 0.255, 0.41, 0.105, "Kho lưu trữ mô hình và thống kê", "Mô hình tối ưu đã huấn luyện (.joblib)\nBảng tổng hợp chỉ số đánh giá và thống kê khu vực", "#F3E8FF", "#7E22CE", "#581C87", 8.5)

    # Tầng 4: Lưu trữ dữ liệu
    l4_bg = FancyBboxPatch((0.04, 0.03), 0.92, 0.14, boxstyle="round,pad=0.01,rounding_size=0.02",
                           facecolor="#FEFCE8", edgecolor="#FACC15", linewidth=1.2, linestyle="--")
    ax.add_patch(l4_bg)
    ax.text(0.06, 0.145, "TẦNG 4: LƯU TRỮ DỮ LIỆU",
            fontsize=9.3, fontweight="bold", color="#713F12")
    draw_box(ax, 0.07, 0.05, 0.41, 0.075, "Tập dữ liệu gốc: Giao dịch nhà ở King County (kc_house_data.csv)", "", "#FEF9C3", "#A16207", "#713F12", 8.5)
    draw_box(ax, 0.52, 0.05, 0.41, 0.075, "Tập dữ liệu đã làm sạch và bổ sung đặc trưng", "", "#FEF9C3", "#A16207", "#713F12", 8.5)

    # Mũi tên liên kết giữa các tầng
    for cx in [0.20, 0.50, 0.80]:
        draw_arrow(ax, cx, 0.72, cx, 0.66)
        draw_arrow(ax, cx, 0.66, cx, 0.72)

    draw_arrow(ax, 0.72, 0.41, 0.50, 0.47)
    draw_arrow(ax, 0.72, 0.41, 0.80, 0.47)
    draw_arrow(ax, 0.48, 0.305, 0.52, 0.305)

    draw_arrow(ax, 0.275, 0.17, 0.275, 0.23)
    draw_arrow(ax, 0.725, 0.17, 0.725, 0.23)
    draw_arrow(ax, 0.48, 0.088, 0.52, 0.088)

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "00_system_architecture.png", dpi=180, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    generate_workflow_diagram()
    generate_architecture_diagram()
    print("Da tao xong so do quy trinh va kien truc thuan Viet!")

"""
Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường
(Automated Real Estate Valuation & Market Trend Analysis)
Đề tài 11 - Môn Phát triển Hệ thống Thông minh
Sinh viên thực hiện:
  - Vũ Hoàng Hải (K25DTCN286)
  - Vũ Mai Anh (K23DTCN328)
  - Nguyễn Văn Hải (B24DTCN027)
"""

import json
import sys
from pathlib import Path

import folium
from folium.plugins import HeatMap, MiniMap
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# Đảm bảo import được thư mục src/
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "src"))

from preprocessing import MODEL_FEATURES, engineer_features, haversine_km

RUNS_DIR = BASE_DIR / "runs"
current = RUNS_DIR / "current.txt"
version = current.read_text().strip() if current.exists() else None
models_dir = RUNS_DIR / version if version else BASE_DIR / "models"

st.set_page_config(
    page_title="Định giá Bất động sản & Phân tích Thị trường",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS tối giản, thoáng mắt, tăng độ tương phản và dễ đọc
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1280px;
    }
    .hero-bar {
        background: linear-gradient(120deg, #0F172A 0%, #1E3A8A 65%, #1D4ED8 100%);
        padding: 1.25rem 1.6rem;
        border-radius: 14px;
        color: #FFFFFF;
        margin-bottom: 1.25rem;
    }
    .hero-bar h1 {
        margin: 0;
        font-size: 1.6rem;
        font-weight: 700;
        color: #FFFFFF;
        letter-spacing: -0.01em;
    }
    .hero-bar p {
        margin: 0.35rem 0 0 0;
        font-size: 0.94rem;
        color: #CBD5E1;
    }
    .price-box {
        background: linear-gradient(135deg, #EFF6FF 0%, #F8FAFC 100%);
        border: 1px solid #BFDBFE;
        border-left: 5px solid #1D4ED8;
        padding: 1.25rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 0.9rem;
    }
    .price-label {
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        color: #1D4ED8;
        text-transform: uppercase;
    }
    .prediction-price {
        font-size: 2.35rem;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.15;
        margin: 0.25rem 0;
    }
    .price-sub {
        font-size: 0.95rem;
        color: #334155;
    }
    .insight-pill {
        background-color: #F1F5F9;
        border-left: 4px solid #0EA5E9;
        padding: 0.65rem 0.95rem;
        border-radius: 8px;
        font-size: 0.92rem;
        color: #1E293B;
        margin: 0.4rem 0 0.9rem 0;
    }
    .section-note {
        font-size: 0.88rem;
        color: #475569;
        margin-top: -0.35rem;
        margin-bottom: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Nhãn tiếng Việt dễ hiểu cho các khái niệm & biến số
GRADE_LABELS = {
    3: "3 — Rất cơ bản",
    4: "4 — Cơ bản",
    5: "5 — Dưới trung bình",
    6: "6 — Tiêu chuẩn thấp",
    7: "7 — Trung bình (phổ biến)",
    8: "8 — Khá tốt",
    9: "9 — Tốt",
    10: "10 — Cao cấp",
    11: "11 — Rất cao cấp",
    12: "12 — Hạng sang",
    13: "13 — Biệt thự đặc biệt",
}
CONDITION_LABELS = {
    1: "1 — Kém",
    2: "2 — Cần sửa chữa",
    3: "3 — Trung bình",
    4: "4 — Tốt",
    5: "5 — Rất tốt",
}
FEATURE_VN_MAP = {
    "quality_score": "Chất lượng & tình trạng công trình",
    "grade_x_sqft": "Quy mô diện tích × Cấp độ xây dựng",
    "lat": "Vị trí Bắc – Nam (gần trung tâm Seattle)",
    "waterfront": "Vị trí giáp biển / giáp hồ",
    "view": "Điểm tầm nhìn cảnh quan",
    "sqft_living": "Diện tích sử dụng trong nhà",
    "dist_seattle_km": "Khoảng cách tới trung tâm Seattle",
    "sqft_living15": "Diện tích trung bình nhà lân cận",
    "sale_year": "Thời điểm giao dịch (năm)",
    "long": "Vị trí Đông – Tây (hướng hồ Washington)",
    "grade": "Cấp độ thiết kế & xây dựng",
    "bathrooms": "Số phòng tắm",
    "yr_built": "Năm xây dựng",
    "sqft_above": "Diện tích tầng trên mặt đất",
    "zipcode": "Mã bưu chính khu vực",
}
ZIP_AREA_HINTS = {
    98001: "Auburn", 98002: "Auburn (Trung tâm)", 98003: "Federal Way",
    98004: "Bellevue (Trung tâm)", 98005: "Bellevue · Wilburton", 98006: "Bellevue · Somerset",
    98007: "Bellevue · Crossroads", 98008: "Bellevue · Lake Hills", 98010: "Black Diamond",
    98011: "Bothell", 98014: "Carnation", 98019: "Duvall",
    98022: "Enumclaw", 98023: "Federal Way (Tây)", 98024: "Fall City",
    98027: "Issaquah", 98028: "Kenmore", 98029: "Issaquah Highlands",
    98030: "Kent (Đông)", 98031: "Kent · East Hill", 98032: "Kent (Tây)",
    98033: "Kirkland", 98034: "Kirkland (Bắc)", 98038: "Maple Valley",
    98039: "Medina (Siêu sang)", 98040: "Mercer Island", 98042: "Covington / Kent",
    98045: "North Bend", 98052: "Redmond (Microsoft HQ)", 98053: "Redmond (Đông)",
    98055: "Renton (Tây)", 98056: "Renton · Kennydale", 98058: "Renton · Fairwood",
    98059: "Renton Highlands", 98065: "Snoqualmie", 98070: "Vashon Island",
    98072: "Woodinville", 98074: "Sammamish (Bắc)", 98075: "Sammamish (Nam)",
    98077: "Woodinville (Đông)", 98092: "Auburn (Đông)",
    98102: "Seattle · Eastlake", 98103: "Seattle · Green Lake", 98105: "Seattle · Univ. District",
    98106: "Seattle · Delridge", 98107: "Seattle · Ballard", 98108: "Seattle · Georgetown",
    98109: "Seattle · Queen Anne", 98112: "Seattle · Capitol Hill", 98115: "Seattle · Ravenna",
    98116: "Seattle · West Seattle", 98117: "Seattle · Crown Hill", 98118: "Seattle · Rainier Valley",
    98119: "Seattle · Queen Anne (Tây)", 98122: "Seattle · Central District", 98125: "Seattle · Lake City",
    98126: "Seattle · High Point", 98133: "Seattle · Shoreline (Nam)", 98136: "Seattle · Fauntleroy",
    98144: "Seattle · Beacon Hill", 98146: "Burien / White Center", 98148: "Burien",
    98155: "Shoreline", 98166: "Burien (Ven biển)", 98168: "Tukwila / SeaTac",
    98177: "Shoreline (Ven biển)", 98178: "Skyway / Rainier Beach", 98188: "SeaTac",
    98198: "Des Moines", 98199: "Seattle · Magnolia",
}
SQFT_TO_M2 = 0.092903


def apply_clean_layout(fig, height=340, showlegend=False):
    fig.update_layout(
        template="plotly_white",
        height=height,
        showlegend=showlegend,
        margin=dict(t=28, b=24, l=16, r=16),
        font=dict(family="Segoe UI, Arial, sans-serif", size=12, color="#1E293B"),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


@st.cache_resource(max_entries=2)
def load_artifacts(directory: Path):
    model = joblib.load(directory / "best_valuation_model.joblib")
    with open(directory / "pipeline_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)
    zip_stats = pd.read_csv(directory / "zipcode_stats.csv")
    monthly_trends = pd.read_csv(directory / "monthly_trends.csv")
    housing_df = pd.read_csv(directory / "cleaned_housing_data.csv")
    return model, summary, zip_stats, monthly_trends, housing_df


try:
    model, summary, zip_stats, monthly_trends, housing_df = load_artifacts(models_dir)
except Exception as e:
    st.error(f"Không thể tải mô hình hoặc dữ liệu. Vui lòng chạy `python src/train_and_eda.py` trước.\nChi tiết: {e}")
    st.stop()

best_name = summary["modeling"]["best_model_name"]
best_metrics = summary["modeling"]["model_results"][best_name]

# ==============================================================================
# SIDEBAR GỌN GÀNG
# ==============================================================================
with st.sidebar:
    st.markdown("### 🏠 Đề tài 11 · PTHTTM")
    st.caption("Hệ thống Định giá Bất động sản & Phân tích Xu hướng Thị trường (King County, USA)")
    st.divider()
    st.markdown("**Nhóm thực hiện**")
    st.markdown("- Vũ Hoàng Hải (`K25DTCN286`)\n- Vũ Mai Anh (`K23DTCN328`)\n- Nguyễn Văn Hải (`B24DTCN027`)")
    st.divider()
    st.markdown("**Trạng thái mô hình AI**")
    st.caption(f"Mô hình: **{best_name}**\n\nPhiên bản: `{version or 'Gốc'}`")
    c_s1, c_s2 = st.columns(2)
    c_s1.metric("Độ chính xác R²", f"{best_metrics['R2']*100:.1f}%")
    c_s2.metric("Sai số TB", f"{best_metrics['MAPE_pct']:.1f}%")
    st.metric("Dữ liệu huấn luyện", f"{summary['modeling']['train_size']:,} căn")

# Header gọn gàng
st.markdown(
    """
    <div class="hero-bar">
        <h1>🏠 Định giá Bất động sản & Phân tích Xu hướng Thị trường</h1>
        <p>Ước tính giá nhà tức thời bằng Học máy (XGBoost) và khám phá bức tranh thị trường King County một cách trực quan</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs([
    "💰 Định giá căn nhà",
    "📈 Xu hướng thị trường",
    "🤖 Độ tin cậy mô hình",
])

# ==============================================================================
# TAB 1: ĐỊNH GIÁ CĂN NHÀ (GỌN, RÕ, DỄ DÙNG)
# ==============================================================================
with tab1:
    zip_list = sorted(zip_stats["zipcode"].astype(int).tolist())
    default_zip_idx = zip_list.index(98103) if 98103 in zip_list else 0

    col_in, col_out = st.columns([1.08, 1.0], gap="large")

    with col_in:
        with st.container(border=True):
            st.markdown("#### 1. Vị trí & Diện tích")
            r1c1, r1c2 = st.columns([1.15, 1.0])
            selected_zip = r1c1.selectbox(
                "Mã vùng (Zipcode)",
                zip_list,
                index=default_zip_idx,
                format_func=lambda z: f"{z} — {ZIP_AREA_HINTS[z]}" if z in ZIP_AREA_HINTS else f"Zipcode {z}",
            )
            zip_row = zip_stats[zip_stats["zipcode"] == selected_zip].iloc[0]

            # Giữ sqft_living là number_input đầu tiên để tương thích test tự động
            sqft_living = r1c2.number_input("Diện tích sử dụng (sqft)", min_value=300, max_value=13000, value=2080, step=50)
            st.caption(f"Quy đổi tham khảo: **{sqft_living * SQFT_TO_M2:,.0f} m²** diện tích sử dụng.")

            r2c1, r2c2 = st.columns(2)
            sqft_lot = r2c1.number_input("Diện tích đất (sqft)", min_value=500, max_value=200000, value=7500, step=250)
            yr_built = r2c2.number_input("Năm xây dựng", min_value=1900, max_value=2015, value=1995, step=1)
            st.caption(f"Khuôn viên đất tương đương **{sqft_lot * SQFT_TO_M2:,.0f} m²**.")

        with st.container(border=True):
            st.markdown("#### 2. Cấu trúc & Chất lượng công trình")
            r3c1, r3c2, r3c3 = st.columns(3)
            bedrooms = r3c1.slider("Phòng ngủ", min_value=1, max_value=10, value=3)
            bathrooms = r3c2.slider("Phòng tắm", min_value=0.5, max_value=8.0, value=2.25, step=0.25)
            floors = r3c3.selectbox("Số tầng", [1.0, 1.5, 2.0, 2.5, 3.0, 3.5], index=2)

            r4c1, r4c2 = st.columns(2)
            grade = r4c1.select_slider("Cấp độ xây dựng", options=list(GRADE_LABELS.keys()), value=8, format_func=lambda g: GRADE_LABELS[g])
            condition = r4c2.select_slider("Tình trạng bảo trì", options=list(CONDITION_LABELS.keys()), value=3, format_func=lambda c: CONDITION_LABELS[c])

            r5c1, r5c2, r5c3 = st.columns([1.0, 1.0, 1.1])
            view = r5c1.slider("Điểm tầm nhìn (0–4)", min_value=0, max_value=4, value=0)
            waterfront = 1 if r5c2.checkbox("Giáp biển / hồ", value=False) else 0
            is_renovated_ui = r5c3.checkbox("Đã từng cải tạo", value=False)

        with st.expander("⚙️ Tùy chọn nâng cao (Tầng hầm, Năm cải tạo, Tọa độ, Thời điểm bán)", expanded=False):
            a1, a2, a3 = st.columns(3)
            sqft_basement = a1.number_input("Diện tích tầng hầm (sqft)", min_value=0, max_value=int(sqft_living), value=0, step=50)
            yr_renovated = a2.number_input("Năm cải tạo", min_value=1930, max_value=2015, value=2010, step=1, disabled=not is_renovated_ui) if is_renovated_ui else 0
            sale_year = a3.selectbox("Năm giao dịch", [2014, 2015], index=1)

            a4, a5, a6 = st.columns(3)
            sale_month = a4.slider("Tháng giao dịch", min_value=1, max_value=12, value=5)
            lat = a5.number_input("Vĩ độ (Lat)", value=float(round(zip_row["lat"], 4)), format="%.4f")
            lon = a6.number_input("Kinh độ (Long)", value=float(round(zip_row["long"], 4)), format="%.4f")

        sqft_above = max(0, sqft_living - sqft_basement)
        zip_houses = housing_df[housing_df["zipcode"] == selected_zip]
        sqft_living15 = float(zip_houses["sqft_living15"].median()) if len(zip_houses) > 0 else float(sqft_living)
        sqft_lot15 = float(zip_houses["sqft_lot15"].median()) if len(zip_houses) > 0 else float(sqft_lot)

        input_row = pd.DataFrame([{
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "sqft_living": sqft_living,
            "sqft_lot": sqft_lot,
            "floors": floors,
            "waterfront": waterfront,
            "view": view,
            "condition": condition,
            "grade": grade,
            "sqft_above": sqft_above,
            "sqft_basement": sqft_basement,
            "yr_built": yr_built,
            "yr_renovated": yr_renovated,
            "zipcode": selected_zip,
            "lat": lat,
            "long": lon,
            "sqft_living15": sqft_living15,
            "sqft_lot15": sqft_lot15,
            "sale_year": sale_year,
            "sale_month": sale_month,
        }])

        input_fe = engineer_features(input_row)
        pred_price = float(np.maximum(0, model.predict(input_fe[MODEL_FEATURES])[0]))
        med_rel_err = summary["modeling"]["median_relative_error"]
        low_est = pred_price * (1.0 - med_rel_err)
        high_est = pred_price * (1.0 + med_rel_err)
        pred_pps = pred_price / max(sqft_living, 1)
        pred_ppm2 = pred_price / max(sqft_living * SQFT_TO_M2, 1)

    with col_out:
        zip_med_price = float(zip_row["median_price"])
        zip_med_pps = float(zip_row["median_price_sqft"])
        county_med_price = float(summary["eda"]["price_median"])
        diff_zip_pct = ((pred_price - zip_med_price) / zip_med_price) * 100
        dist_seattle = float(haversine_km(lat, lon))

        st.markdown(
            f"""
            <div class="price-box">
                <div class="price-label">Giá trị ước tính của bất động sản</div>
                <div class="prediction-price">${pred_price:,.0f}</div>
                <div class="price-sub">Khoảng giá tham khảo (±{med_rel_err*100:.1f}%): <b>${low_est:,.0f} – ${high_est:,.0f}</b></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Nhận xét tự động dễ hiểu bằng tiếng Việt
        if diff_zip_pct >= 10:
            trend_word = f"cao hơn <b>{diff_zip_pct:.0f}%</b>"
        elif diff_zip_pct <= -10:
            trend_word = f"thấp hơn <b>{abs(diff_zip_pct):.0f}%</b>"
        else:
            trend_word = "nằm <b>sát mặt bằng chung</b>"

        st.markdown(
            f'<div class="insight-pill">💡 Căn nhà này {trend_word} so với mức giá trung vị tại mã vùng <b>{selected_zip}</b> (${zip_med_price:,.0f}), cách trung tâm Seattle khoảng <b>{dist_seattle:.1f} km</b>.</div>',
            unsafe_allow_html=True,
        )

        m1, m2, m3 = st.columns(3)
        m1.metric("Đơn giá / sqft", f"${pred_pps:,.0f}", f"{pred_pps - zip_med_pps:+.0f} vs vùng")
        m2.metric("Đơn giá / m²", f"${pred_ppm2:,.0f}")
        m3.metric("Cách TT Seattle", f"{dist_seattle:.1f} km")

        # 1 biểu đồ duy nhất, rõ ràng, thanh ngang dễ đọc
        with st.container(border=True):
            st.markdown("#### So sánh với mặt bằng giá khu vực")
            comp_bar = pd.DataFrame({
                "Mức tham chiếu": [
                    "Toàn King County (trung vị)",
                    f"Mã vùng {selected_zip} (trung vị)",
                    "Căn nhà đang định giá",
                ],
                "Giá (USD)": [county_med_price, zip_med_price, pred_price],
                "Màu": ["#CBD5E1", "#60A5FA", "#1D4ED8"],
            })
            fig_comp = go.Figure(go.Bar(
                x=comp_bar["Giá (USD)"],
                y=comp_bar["Mức tham chiếu"],
                orientation="h",
                marker_color=comp_bar["Màu"],
                text=[f" ${v:,.0f}" for v in comp_bar["Giá (USD)"]],
                textposition="outside",
                cliponaxis=False,
            ))
            fig_comp.update_xaxes(visible=False, range=[0, max(comp_bar["Giá (USD)"]) * 1.25])
            fig_comp.update_yaxes(title="")
            apply_clean_layout(fig_comp, height=210)
            st.plotly_chart(fig_comp, use_container_width=True)

        with st.expander("📈 Thử kịch bản: Nếu thay đổi diện tích thì giá thay đổi ra sao?", expanded=False):
            st.caption("Giữ nguyên vị trí & chất lượng hiện tại, chỉ thay đổi diện tích sử dụng quanh mức đang chọn.")
            sqft_grid = np.linspace(max(600, sqft_living - 1000), min(8000, sqft_living + 1000), 13)
            sens_rows = pd.concat([input_row] * len(sqft_grid), ignore_index=True)
            sens_rows["sqft_living"] = sqft_grid
            sens_rows["sqft_above"] = np.maximum(0, sqft_grid - sqft_basement)
            sens_preds = model.predict(engineer_features(sens_rows)[MODEL_FEATURES])

            fig_sens = go.Figure()
            fig_sens.add_trace(go.Scatter(
                x=sqft_grid, y=sens_preds, mode="lines+markers",
                line=dict(color="#2563EB", width=2.5), name="Giá dự đoán",
                hovertemplate="Diện tích: %{x:,.0f} sqft<br>Giá ước tính: $%{y:,.0f}<extra></extra>",
            ))
            fig_sens.add_trace(go.Scatter(
                x=[sqft_living], y=[pred_price], mode="markers",
                marker=dict(color="#DC2626", size=12, symbol="star"), name="Mức đang chọn",
            ))
            fig_sens.update_xaxes(title="Diện tích sử dụng (sqft)")
            fig_sens.update_yaxes(title="Giá dự đoán (USD)", tickprefix="$")
            apply_clean_layout(fig_sens, height=240, showlegend=True)
            st.plotly_chart(fig_sens, use_container_width=True)

        with st.expander("📷 Thử nghiệm nâng cao: Định giá bằng ảnh mặt tiền (CNN · Houses Dataset)", expanded=False):
            st.caption("Mô hình thí nghiệm riêng trên 535 căn của bộ dữ liệu Houses Dataset (mặc định: căn số 118).")
            st.markdown("[Tải ảnh mẫu căn 118 · Ahmed & Moustafa (2016)](https://raw.githubusercontent.com/emanhamed/Houses-dataset/master/Houses%20Dataset/118_frontal.jpg)")
            with st.form("houses"):
                left, right = st.columns(2)
                rooms = left.number_input("Phòng ngủ", 1, 20, 3)
                baths = right.number_input("Phòng tắm", 0.5, 20.0, 2.5, step=0.5)
                area = left.number_input("Diện tích nhà (sqft)", 100, 30000, 1915)
                zipcode_cnn = right.number_input("ZIP của nhà trong ảnh", 0, 99999, 92021)
                picture = st.file_uploader("Chọn ảnh mặt tiền (.jpg, .png)", type=["jpg", "jpeg", "png"])
                if st.form_submit_button("Định giá bằng CNN"):
                    if picture is None:
                        st.warning("Hãy chọn một ảnh mặt tiền trước khi chạy.")
                    else:
                        from houses_cnn import predict
                        try:
                            estimate = predict(picture, rooms, baths, area, zipcode_cnn)
                            st.metric("Giá dự đoán (CNN + Bảng)", f"${estimate:,.0f}")
                        except OSError:
                            st.error("Không đọc được ảnh hoặc tệp mô hình `models/houses_cnn.pt`.")

# ==============================================================================
# TAB 2: XU HƯỚNG & PHÂN TÍCH THỊ TRƯỜNG (MULTI-ANGLE ANALYTICS)
# ==============================================================================
with tab2:
    top_zip_row = zip_stats.sort_values("median_price", ascending=False).iloc[0]
    total_gmv = float(housing_df["price"].sum())
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Tổng giao dịch khảo sát", f"{summary['cleaning']['clean_rows']:,} căn")
    k2.metric("Tổng quy mô giao dịch", f"${total_gmv/1e9:.2f} tỷ USD")
    k3.metric("Đơn giá trung vị / sqft", f"${summary['eda']['price_per_sqft_median']:,.0f}")
    k4.metric("Khu vực đắt nhất", f"ZIP {int(top_zip_row['zipcode'])} (Medina)", f"${top_zip_row['median_price']/1e6:.2f}M")

    st.write("")

    # --- GÓC NHÌN 1: KHÔNG GIAN ĐỊA LÝ & HIỆU ỨNG KHOẢNG CÁCH TRUNG TÂM ---
    col_map, col_decay = st.columns([1.28, 1.0], gap="large")

    with col_map:
        with st.container(border=True):
            st.markdown("#### 🗺️ Bản đồ phân vùng giá nhà theo 70 khu vực · King County (WA, Hoa Kỳ)")
            st.markdown(
                '<div class="section-note">💡 <b>Tô màu theo ranh giới thực tế của từng mã vùng (Choropleth):</b> '
                'Rê chuột vào bất kỳ khu vực nào để làm nổi bật ranh giới và xem tên khu vực, giá trung vị, đơn giá/sqft và số giao dịch.</div>',
                unsafe_allow_html=True,
            )
            # Giữ checkbox này là checkbox cuối cùng của app để tương thích src/check_app.py
            offline_map = st.checkbox("Xem biểu đồ tọa độ khi không có Internet")
            if offline_map:
                fig_off = px.scatter(
                    zip_stats, x="long", y="lat", color="median_price", size="count",
                    hover_name="zipcode", color_continuous_scale="Turbo",
                    labels={"long": "Kinh độ", "lat": "Vĩ độ", "median_price": "Giá trung vị (USD)"},
                )
                apply_clean_layout(fig_off, height=430, showlegend=False)
                st.plotly_chart(fig_off, use_container_width=True)
            else:
                price_map = folium.Map(location=[47.49, -122.15], zoom_start=9, tiles="OpenStreetMap")
                folium.TileLayer(
                    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                    attr="Esri World Imagery",
                    name="Ảnh vệ tinh (Satellite)",
                ).add_to(price_map)

                # MiniMap thu nhỏ 5 cấp để nhìn rõ bang Washington & bờ Tây nước Mỹ
                MiniMap(toggle_display=True, zoom_level_offset=-5, position="bottomright").add_to(price_map)

                geojson_path = BASE_DIR / "models" / "king_county_zipcodes.geojson"
                zip_lookup = {int(r.zipcode): r for r in zip_stats.itertuples()}

                if geojson_path.exists():
                    geo_data = json.loads(geojson_path.read_text(encoding="utf-8"))
                    # Gắn trực tiếp dữ liệu giá & tên khu vực vào properties của từng polygon
                    for feat in geo_data["features"]:
                        z_int = int(feat["properties"]["zipcode"])
                        row = zip_lookup.get(z_int)
                        feat["properties"]["area_name"] = ZIP_AREA_HINTS.get(z_int, f"Khu vực {z_int}")
                        if row is not None:
                            feat["properties"]["median_price_fmt"] = f"${row.median_price:,.0f}"
                            feat["properties"]["pps_fmt"] = f"${row.median_price_sqft:,.0f} / sqft"
                            feat["properties"]["count_fmt"] = f"{int(row.count):,} giao dịch"
                            feat["properties"]["median_price_num"] = float(row.median_price)
                        else:
                            feat["properties"]["median_price_fmt"] = "N/A"
                            feat["properties"]["pps_fmt"] = "N/A"
                            feat["properties"]["count_fmt"] = "0"
                            feat["properties"]["median_price_num"] = 0.0

                    # Thang màu theo phân khúc giá rõ ràng (xanh -> vàng -> cam -> đỏ)
                    def get_zone_color(price_val: float) -> str:
                        if price_val >= 900_000:
                            return "#B91C1C"  # Siêu sang (>= $900k)
                        if price_val >= 650_000:
                            return "#EA580C"  # Cao cấp ($650k - $900k)
                        if price_val >= 480_000:
                            return "#F59E0B"  # Khá cao ($480k - $650k)
                        if price_val >= 350_000:
                            return "#38BDF8"  # Trung bình ($350k - $480k)
                        return "#1D4ED8"      # Giá mềm (< $350k)

                    folium.GeoJson(
                        geo_data,
                        name="Phân vùng giá nhà (70 khu vực)",
                        style_function=lambda feat: {
                            "fillColor": get_zone_color(feat["properties"]["median_price_num"]),
                            "color": "#1E293B",
                            "weight": 1.0,
                            "fillOpacity": 0.68,
                        },
                        highlight_function=lambda feat: {
                            "weight": 2.8,
                            "color": "#0F172A",
                            "fillOpacity": 0.88,
                        },
                        tooltip=folium.GeoJsonTooltip(
                            fields=["area_name", "zipcode", "median_price_fmt", "pps_fmt", "count_fmt"],
                            aliases=["Khu vực:", "Mã vùng (ZIP):", "Giá trung vị:", "Đơn giá:", "Thanh khoản:"],
                            localize=True,
                            sticky=True,
                            style=(
                                "background-color: white; color: #0F172A; font-family: Segoe UI, Arial; "
                                "font-size: 12px; padding: 8px 10px; border-radius: 6px; "
                                "box-shadow: 0 2px 8px rgba(0,0,0,0.18);"
                            ),
                        ),
                    ).add_to(price_map)

                # Lớp bản đồ nhiệt tùy chọn (tắt mặc định để không che ranh giới khu vực)
                max_price = zip_stats["median_price"].max()
                heat_points = [[r.lat, r.long, r.median_price / max_price] for r in zip_stats.itertuples()]
                HeatMap(heat_points, name="Lớp bản đồ nhiệt (tùy chọn)", show=False, radius=22, blur=16, max_zoom=10).add_to(price_map)

                folium.LayerControl(collapsed=True).add_to(price_map)

                # Chú giải 5 phân khúc màu sắc rõ ràng trên bản đồ
                legend_html = """
                <div style="position: fixed; bottom: 18px; left: 18px; z-index: 9999;
                     background: rgba(255,255,255,0.95); padding: 9px 12px; border-radius: 8px;
                     border: 1px solid #CBD5E1; font-family: Segoe UI, Arial; font-size: 11.5px; color: #0F172A;
                     box-shadow: 0 2px 6px rgba(0,0,0,0.14); line-height: 1.5;">
                  <div style="font-weight: 700; margin-bottom: 4px;">🇺🇸 King County · Giá trung vị</div>
                  <div><span style="display:inline-block;width:12px;height:12px;background:#B91C1C;border-radius:2px;margin-right:6px;"></span>Siêu sang (&ge; $900k)</div>
                  <div><span style="display:inline-block;width:12px;height:12px;background:#EA580C;border-radius:2px;margin-right:6px;"></span>Cao cấp ($650k – $900k)</div>
                  <div><span style="display:inline-block;width:12px;height:12px;background:#F59E0B;border-radius:2px;margin-right:6px;"></span>Khá cao ($480k – $650k)</div>
                  <div><span style="display:inline-block;width:12px;height:12px;background:#38BDF8;border-radius:2px;margin-right:6px;"></span>Trung bình ($350k – $480k)</div>
                  <div><span style="display:inline-block;width:12px;height:12px;background:#1D4ED8;border-radius:2px;margin-right:6px;"></span>Giá mềm (&lt; $350k)</div>
                </div>
                """
                price_map.get_root().html.add_child(folium.Element(legend_html))
                components.html(price_map.get_root().render(), height=440)

    with col_decay:
        with st.container(border=True):
            st.markdown("#### 📍 Hiệu ứng vị trí: Giá giảm bao nhiêu khi xa trung tâm Seattle?")
            dist_df = housing_df[housing_df["dist_seattle_km"] <= 40].copy()
            dist_df["Vành đai (km)"] = pd.cut(
                dist_df["dist_seattle_km"],
                bins=[0, 5, 10, 15, 20, 25, 30, 40],
                labels=["0–5 km", "5–10 km", "10–15 km", "15–20 km", "20–25 km", "25–30 km", "30–40 km"],
            )
            ring_stats = dist_df.groupby("Vành đai (km)", observed=False).agg(
                median_pps=("price_per_sqft", "median"),
                median_price=("price", "median"),
                count=("id", "count"),
            ).reset_index()
            inner_pps = float(ring_stats.iloc[0]["median_pps"])
            outer_pps = float(ring_stats.iloc[-1]["median_pps"])
            drop_pct = (1.0 - outer_pps / inner_pps) * 100

            st.markdown(
                f'<div class="section-note">💡 Trong bán kính <b>0–5 km</b> quanh trung tâm Seattle, đơn giá đạt <b>${inner_pps:,.0f}/sqft</b>, '
                f'nhưng giảm tới <b>{drop_pct:.0f}%</b> (còn ~${outer_pps:,.0f}/sqft) ở vành đai ngoại ô 30–40 km.</div>',
                unsafe_allow_html=True,
            )
            ring_colors = ["#1E3A8A", "#1D4ED8", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD", "#CBD5E1"]
            fig_decay = go.Figure(go.Bar(
                x=ring_stats["Vành đai (km)"].astype(str),
                y=ring_stats["median_pps"],
                marker_color=ring_colors,
                text=[f"${v:,.0f}" for v in ring_stats["median_pps"]],
                textposition="outside",
                customdata=np.stack([ring_stats["median_price"], ring_stats["count"]], axis=-1),
                hovertemplate=(
                    "Vành đai: <b>%{x}</b><br>"
                    "Đơn giá trung vị: <b>$%{y:,.0f}/sqft</b><br>"
                    "Giá nhà trung vị: $%{customdata[0]:,.0f}<br>"
                    "Số giao dịch: %{customdata[1]:,.0f} căn<extra></extra>"
                ),
            ))
            fig_decay.update_xaxes(title="Khoảng cách tới trung tâm Seattle")
            fig_decay.update_yaxes(title="Đơn giá trung vị (USD / sqft)", tickprefix="$", range=[0, inner_pps * 1.22])
            apply_clean_layout(fig_decay, height=410)
            st.plotly_chart(fig_decay, use_container_width=True)

    # --- GÓC NHÌN 2: MA TRẬN ĐẦU TƯ (THANH KHOẢN VS GIÁ) & ĐÒN BẨY GIÁ TRỊ ---
    col_quad, col_driver = st.columns([1.1, 1.0], gap="large")

    with col_quad:
        with st.container(border=True):
            st.markdown("#### 🎯 Ma trận Thanh khoản vs Đơn giá theo 70 mã vùng")
            med_vol = float(zip_stats["count"].median())
            med_pps_zip = float(zip_stats["median_price_sqft"].median())
            zip_quad = zip_stats.copy()
            zip_quad["gmv_m"] = (zip_quad["mean_price"] * zip_quad["count"]) / 1e6
            zip_quad["Khu vực"] = zip_quad["zipcode"].map(
                lambda z: f"{int(z)} ({ZIP_AREA_HINTS[int(z)]})" if int(z) in ZIP_AREA_HINTS else f"ZIP {int(z)}"
            )
            zip_quad["Nhóm thị trường"] = np.where(
                (zip_quad["count"] >= med_vol) & (zip_quad["median_price_sqft"] >= med_pps_zip),
                "Sôi động & Giá cao",
                np.where(
                    (zip_quad["count"] >= med_vol) & (zip_quad["median_price_sqft"] < med_pps_zip),
                    "Sôi động & Giá mềm (ở thực)",
                    np.where(
                        zip_quad["median_price_sqft"] >= med_pps_zip,
                        "Hàng hiếm cao cấp",
                        "Vùng ven trầm lắng",
                    ),
                ),
            )
            st.markdown(
                '<div class="section-note">💡 Mỗi bong bóng là 1 mã vùng (kích thước = tổng doanh số). '
                'Góc trên-phải là <b>điểm nóng giao dịch</b>; góc dưới-phải là vùng <b>dễ mua ở thực, thanh khoản cao</b>.</div>',
                unsafe_allow_html=True,
            )
            fig_quad = px.scatter(
                zip_quad,
                x="count",
                y="median_price_sqft",
                size="gmv_m",
                color="Nhóm thị trường",
                hover_name="Khu vực",
                color_discrete_map={
                    "Sôi động & Giá cao": "#1D4ED8",
                    "Sôi động & Giá mềm (ở thực)": "#0D9488",
                    "Hàng hiếm cao cấp": "#DC2626",
                    "Vùng ven trầm lắng": "#94A3B8",
                },
                hover_data={"count": ":,", "median_price": ":$,.0f", "median_price_sqft": ":$,.0f", "gmv_m": ":.1f"},
                labels={
                    "count": "Số lượng giao dịch (Thanh khoản)",
                    "median_price_sqft": "Đơn giá trung vị ($/sqft)",
                    "gmv_m": "Tổng doanh số ($M)",
                },
            )
            fig_quad.add_vline(x=med_vol, line_dash="dot", line_color="#64748B")
            fig_quad.add_hline(y=med_pps_zip, line_dash="dot", line_color="#64748B")
            apply_clean_layout(fig_quad, height=370, showlegend=True)
            fig_quad.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=""))
            st.plotly_chart(fig_quad, use_container_width=True)

    with col_driver:
        with st.container(border=True):
            st.markdown("#### 🔍 Phân tích Đòn bẩy tăng giá (Value Drivers)")
            driver_choice = st.radio(
                "Chọn góc phân tích",
                ["Cải tạo nhà theo thập kỷ", "Tầm nhìn & Giáp mặt nước", "Cơ cấu phân khúc giá"],
                horizontal=True,
                label_visibility="collapsed",
            )

            if driver_choice == "Cải tạo nhà theo thập kỷ":
                dec_df = housing_df[(housing_df["yr_built"] >= 1920) & (housing_df["yr_built"] < 2000)].copy()
                dec_df["Thập kỷ"] = ((dec_df["yr_built"] // 10) * 10).astype(str) + "s"
                dec_grp = dec_df.groupby(["Thập kỷ", "is_renovated"])["price"].median().unstack()
                dec_grp.columns = ["Chưa cải tạo", "Đã cải tạo"]
                avg_uplift = float(((dec_grp["Đã cải tạo"] - dec_grp["Chưa cải tạo"]) / dec_grp["Chưa cải tạo"]).mean() * 100)
                st.markdown(
                    f'<div class="section-note">💡 Nhà xây giai đoạn 1920–1999 nếu <b>đã qua cải tạo</b> thường bán cao hơn trung bình <b>+{avg_uplift:.0f}%</b> so với nhà cùng tuổi chưa cải tạo.</div>',
                    unsafe_allow_html=True,
                )
                fig_drv = go.Figure()
                fig_drv.add_trace(go.Bar(name="Chưa cải tạo", x=dec_grp.index, y=dec_grp["Chưa cải tạo"], marker_color="#CBD5E1"))
                fig_drv.add_trace(go.Bar(name="Đã cải tạo", x=dec_grp.index, y=dec_grp["Đã cải tạo"], marker_color="#0D9488"))
                fig_drv.update_layout(barmode="group")
                fig_drv.update_yaxes(title="Giá trung vị (USD)", tickprefix="$")
                apply_clean_layout(fig_drv, height=345, showlegend=True)
                fig_drv.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            elif driver_choice == "Tầm nhìn & Giáp mặt nước":
                vw = housing_df.groupby(["view", "waterfront"])["price"].median().reset_index()
                vw["Nhóm"] = vw["waterfront"].map({0: "Không giáp nước", 1: "Giáp biển / hồ"})
                wf_ratio = summary["eda"]["waterfront_median_price"] / summary["eda"]["non_waterfront_median_price"]
                st.markdown(
                    f'<div class="section-note">💡 Bất động sản <b>giáp biển/hồ</b> có giá trung vị cao gấp <b>{wf_ratio:.1f} lần</b> nhà thường; ngay cả khi không giáp nước, tầm nhìn điểm 4 cũng giúp giá tăng gấp đôi.</div>',
                    unsafe_allow_html=True,
                )
                fig_drv = px.bar(
                    vw, x="view", y="price", color="Nhóm", barmode="group",
                    color_discrete_map={"Không giáp nước": "#60A5FA", "Giáp biển / hồ": "#EA580C"},
                    labels={"view": "Điểm tầm nhìn (0 = Thường, 4 = Đẹp nhất)", "price": "Giá trung vị (USD)"},
                )
                fig_drv.update_yaxes(tickprefix="$")
                apply_clean_layout(fig_drv, height=345, showlegend=True)
                fig_drv.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=""))
            else:
                tier_df = housing_df.copy()
                tier_df["Phân khúc"] = pd.cut(
                    tier_df["price"],
                    bins=[0, 300_000, 600_000, 1_000_000, 1e9],
                    labels=["Dưới $300k", "$300k – $600k", "$600k – $1M", "Trên $1M"],
                )
                t_agg = tier_df.groupby("Phân khúc", observed=False).agg(
                    pct_cnt=("id", lambda s: len(s) / len(tier_df) * 100),
                    pct_val=("price", lambda s: s.sum() / tier_df["price"].sum() * 100),
                ).reset_index()
                lux_cnt = float(t_agg.iloc[-1]["pct_cnt"])
                lux_val = float(t_agg.iloc[-1]["pct_val"])
                st.markdown(
                    f'<div class="section-note">💡 Phân khúc siêu sang (<b>trên $1M</b>) chỉ chiếm <b>{lux_cnt:.1f}%</b> số căn bán ra nhưng đóng góp tới <b>{lux_val:.1f}%</b> tổng giá trị giao dịch toàn thị trường.</div>',
                    unsafe_allow_html=True,
                )
                fig_drv = go.Figure()
                fig_drv.add_trace(go.Bar(name="% Số lượng căn", x=t_agg["Phân khúc"].astype(str), y=t_agg["pct_cnt"], marker_color="#93C5FD", text=[f"{v:.1f}%" for v in t_agg["pct_cnt"]], textposition="outside"))
                fig_drv.add_trace(go.Bar(name="% Tổng giá trị tiền", x=t_agg["Phân khúc"].astype(str), y=t_agg["pct_val"], marker_color="#1D4ED8", text=[f"{v:.1f}%" for v in t_agg["pct_val"]], textposition="outside"))
                fig_drv.update_layout(barmode="group")
                fig_drv.update_yaxes(title="Tỷ trọng (%)", range=[0, max(t_agg["pct_cnt"].max(), t_agg["pct_val"].max()) * 1.22])
                apply_clean_layout(fig_drv, height=345, showlegend=True)
                fig_drv.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))

            st.plotly_chart(fig_drv, use_container_width=True)

    # --- GÓC NHÌN 3: DIỄN BIẾN THEO THÁNG & MÙA VỤ ---
    with st.container(border=True):
        h_left, h_right = st.columns([1.15, 1.0])
        h_left.markdown("#### 📅 Diễn biến thị trường theo tháng & tính mùa vụ (05/2014 – 05/2015)")
        metric_choice = h_right.radio(
            "Chọn chỉ số muốn xem",
            ["Giá nhà trung vị", "Số lượng giao dịch", "Đơn giá / sqft"],
            horizontal=True,
            label_visibility="collapsed",
        )

        if metric_choice == "Giá nhà trung vị":
            avg_line = float(monthly_trends["median_price"].mean())
            st.markdown(
                f'<div class="section-note">💡 Đường đứt nét là mức trung bình 13 tháng (${avg_line:,.0f}). '
                'Giá tạo đáy mùa đông vào 02/2015 ($427k) rồi bật tăng +11,7% lên đỉnh 04/2015 ($477k).</div>',
                unsafe_allow_html=True,
            )
            fig_m = go.Figure(go.Scatter(
                x=monthly_trends["year_month"], y=monthly_trends["median_price"],
                mode="lines+markers+text", line=dict(color="#1D4ED8", width=3), marker=dict(size=8),
                fill="tozeroy", fillcolor="rgba(37, 99, 235, 0.08)",
                text=[f"${v/1e3:.0f}k" for v in monthly_trends["median_price"]], textposition="top center",
                hovertemplate="Tháng %{x}<br>Giá trung vị: $%{y:,.0f}<extra></extra>",
            ))
            fig_m.add_hline(y=avg_line, line_dash="dash", line_color="#64748B", annotation_text=f"TB 13 tháng: ${avg_line/1e3:.0f}k")
            fig_m.update_yaxes(title="Giá trung vị (USD)", tickprefix="$", range=[390000, 515000])
        elif metric_choice == "Số lượng giao dịch":
            peak_vol = int(monthly_trends["volume"].max())
            avg_vol = float(monthly_trends["volume"].mean())
            st.markdown(
                f'<div class="section-note">💡 Mùa cao điểm mua bán rơi vào tháng 4 – tháng 7 (>2.100 căn/tháng), cao gấp 2,3 lần đáy mùa đông tháng 01/2015 (973 căn).</div>',
                unsafe_allow_html=True,
            )
            bar_colors = ["#1D4ED8" if v >= 2100 else "#93C5FD" for v in monthly_trends["volume"]]
            fig_m = go.Figure(go.Bar(
                x=monthly_trends["year_month"], y=monthly_trends["volume"],
                marker_color=bar_colors, text=[f"{v:,}" for v in monthly_trends["volume"]], textposition="outside",
                hovertemplate="Tháng %{x}<br>Số giao dịch: %{y:,} căn<extra></extra>",
            ))
            fig_m.add_hline(y=avg_vol, line_dash="dash", line_color="#64748B", annotation_text=f"TB: {avg_vol:,.0f} căn/tháng")
            fig_m.update_yaxes(title="Số lượng giao dịch (căn)", range=[0, peak_vol * 1.2])
        else:
            st.markdown('<div class="section-note">💡 Đơn giá trung bình trên mỗi sqft tăng đều sang năm 2015 (+7,7% từ $264 lên $284/sqft), phản ánh lực cầu mạnh.</div>', unsafe_allow_html=True)
            fig_m = go.Figure(go.Scatter(
                x=monthly_trends["year_month"], y=monthly_trends["avg_price_sqft"],
                mode="lines+markers+text", line=dict(color="#0F766E", width=3), marker=dict(size=8),
                fill="tozeroy", fillcolor="rgba(15, 118, 110, 0.08)",
                text=[f"${v:.0f}" for v in monthly_trends["avg_price_sqft"]], textposition="top center",
                hovertemplate="Tháng %{x}<br>Đơn giá TB: $%{y:,.1f}/sqft<extra></extra>",
            ))
            fig_m.update_yaxes(title="Đơn giá TB (USD / sqft)", tickprefix="$", range=[242, 298])

        fig_m.update_xaxes(title="")
        apply_clean_layout(fig_m, height=285)
        st.plotly_chart(fig_m, use_container_width=True)

    with st.expander("📋 Tra cứu bảng chi tiết 70 mã vùng (Zipcode)", expanded=False):
        zip_display = zip_stats.sort_values("median_price", ascending=False).copy()
        zip_display.columns = ["Zipcode", "Giá trung vị (USD)", "Giá trung bình (USD)", "Đơn giá ($/sqft)", "Số giao dịch", "Vĩ độ", "Kinh độ"]
        st.dataframe(
            zip_display.style.format({
                "Giá trung vị (USD)": "${:,.0f}",
                "Giá trung bình (USD)": "${:,.0f}",
                "Đơn giá ($/sqft)": "${:,.0f}",
                "Vĩ độ": "{:.4f}",
                "Kinh độ": "{:.4f}",
            }),
            use_container_width=True,
            height=300,
        )

# ==============================================================================
# TAB 3: ĐỘ TIN CẬY MÔ HÌNH (DIỄN GIẢI BẰNG NGÔN NGỮ DỄ HIỂU)
# ==============================================================================
with tab3:
    t1, t2, t3 = st.columns(3)
    t1.metric("Độ chính xác giải thích giá (R²)", f"{best_metrics['R2']*100:.1f}%", f"5-Fold CV: {summary['modeling']['cv_5fold_r2_mean']*100:.1f}%")
    t2.metric("Sai số phần trăm trung bình (MAPE)", f"{best_metrics['MAPE_pct']:.2f}%", f"Trung vị chỉ {summary['modeling']['median_relative_error']*100:.1f}%")
    t3.metric("Sai số tuyệt đối trung bình (MAE)", f"${best_metrics['MAE']:,.0f}", "Thấp nhất trong các mô hình")

    st.write("")
    res_df = pd.DataFrame(summary["modeling"]["model_results"]).T.reset_index().rename(columns={"index": "Mô hình"})

    c_mod, c_imp = st.columns(2, gap="large")
    with c_mod:
        with st.container(border=True):
            st.markdown("#### So sánh hiệu năng các mô hình học máy")
            cmp_metric = st.radio(
                "Chọn thước đo so sánh",
                ["Độ chính xác R² (cao hơn tốt hơn)", "Sai số MAPE % (thấp hơn tốt hơn)"],
                horizontal=True,
                label_visibility="collapsed",
            )
            if cmp_metric.startswith("Độ chính xác"):
                plot_df = res_df.sort_values("R2", ascending=True)
                bar_colors = ["#1D4ED8" if m == best_name else "#CBD5E1" for m in plot_df["Mô hình"]]
                fig_mcomp = go.Figure(go.Bar(
                    x=plot_df["R2"], y=plot_df["Mô hình"], orientation="h",
                    marker_color=bar_colors,
                    text=[f" {v:.4f}" for v in plot_df["R2"]],
                    textposition="outside", cliponaxis=False,
                ))
                fig_mcomp.update_xaxes(visible=False, range=[0.65, 0.98])
            else:
                plot_df = res_df.sort_values("MAPE_pct", ascending=False)
                bar_colors = ["#1D4ED8" if m == best_name else "#CBD5E1" for m in plot_df["Mô hình"]]
                fig_mcomp = go.Figure(go.Bar(
                    x=plot_df["MAPE_pct"], y=plot_df["Mô hình"], orientation="h",
                    marker_color=bar_colors,
                    text=[f" {v:.2f}%" for v in plot_df["MAPE_pct"]],
                    textposition="outside", cliponaxis=False,
                ))
                fig_mcomp.update_xaxes(visible=False, range=[0, plot_df["MAPE_pct"].max() * 1.22])

            st.markdown('<div class="section-note">💡 Thanh màu xanh đậm là mô hình đang triển khai (sai số MAPE thấp nhất và cân bằng nhất trên toàn thị trường).</div>', unsafe_allow_html=True)
            fig_mcomp.update_yaxes(title="")
            apply_clean_layout(fig_mcomp, height=320)
            st.plotly_chart(fig_mcomp, use_container_width=True)

    with c_imp:
        with st.container(border=True):
            st.markdown("#### Yếu tố nào quyết định giá nhà mạnh nhất?")
            st.markdown('<div class="section-note">💡 Chất lượng công trình, quy mô diện tích và vị trí gần Seattle/ven nước chiếm phần lớn sức ảnh hưởng tới giá nhà.</div>', unsafe_allow_html=True)
            fi_items = list(summary["modeling"]["top_10_features"].items())[:8]
            fi_df = pd.DataFrame(fi_items, columns=["Biến", "Trọng số"]).iloc[::-1]
            fi_df["Yếu tố"] = fi_df["Biến"].map(lambda k: FEATURE_VN_MAP.get(k, k))

            fig_fi = go.Figure(go.Bar(
                x=fi_df["Trọng số"] * 100,
                y=fi_df["Yếu tố"],
                orientation="h",
                marker_color="#0F766E",
                text=[f" {v*100:.1f}%" for v in fi_df["Trọng số"]],
                textposition="outside",
                cliponaxis=False,
            ))
            fig_fi.update_xaxes(visible=False, range=[0, fi_df["Trọng số"].max() * 125])
            fig_fi.update_yaxes(title="")
            apply_clean_layout(fig_fi, height=345)
            st.plotly_chart(fig_fi, use_container_width=True)

    with st.container(border=True):
        st.markdown("#### Độ chính xác theo từng tầm giá nhà")
        st.markdown('<div class="section-note">💡 Mô hình dự đoán chính xác nhất ở phân khúc nhà phổ thông $300k–$600k (sai số chỉ ~9,8%).</div>', unsafe_allow_html=True)
        seg_df = pd.DataFrame(summary["modeling"]["segment_metrics"]).T.reset_index().rename(
            columns={"index": "Phân khúc giá", "count": "Số mẫu kiểm thử", "MAE": "MAE (USD)", "MAPE_pct": "MAPE (%)"}
        )
        c_seg1, c_seg2 = st.columns([1.2, 1.0], gap="large")
        with c_seg1:
            fig_seg = go.Figure(go.Bar(
                x=seg_df["Phân khúc giá"],
                y=seg_df["MAPE (%)"],
                marker_color=["#60A5FA", "#1D4ED8", "#3B82F6", "#94A3B8"],
                text=[f"{v:.2f}%" for v in seg_df["MAPE (%)"]],
                textposition="outside",
            ))
            fig_seg.update_yaxes(title="Sai số trung bình MAPE (%)", range=[0, seg_df["MAPE (%)"].max() * 1.25])
            fig_seg.update_xaxes(title="")
            apply_clean_layout(fig_seg, height=250)
            st.plotly_chart(fig_seg, use_container_width=True)
        with c_seg2:
            # Giữ bảng so sánh mô hình (res_df) ở vị trí dataframe[1] để tương thích src/check_app.py
            st.markdown("**Bảng đối chiếu chi tiết các mô hình (King County)**")
            st.dataframe(
                res_df.style.format({"RMSE": "${:,.0f}", "MAE": "${:,.0f}", "R2": "{:.4f}", "MAPE_pct": "{:.2f}%"}),
                use_container_width=True,
                height=245,
            )

    with st.expander("🧪 Thí nghiệm bổ sung: Houses Dataset (Ảnh mặt tiền + CNN)", expanded=False):
        houses_path = BASE_DIR / "models/houses_cnn.json"
        if houses_path.exists():
            houses = json.loads(houses_path.read_text(encoding="utf-8"))
            st.caption(f"{houses['train']} căn huấn luyện, {houses['test']} căn kiểm thử. Cùng cách chia cho cả 4 mô hình; riêng CNN dùng thêm ảnh mặt tiền.")
            st.dataframe(pd.DataFrame(houses["results"]).T, use_container_width=True)
            st.markdown("[Nguồn dữ liệu & ảnh: Ahmed & Moustafa (2016)](https://github.com/emanhamed/Houses-dataset)")

    with st.expander("⚙️ MLOps · Lịch sử cập nhật phiên bản mô hình", expanded=False):
        st.write("Phiên bản đang sử dụng:", f"`{version or 'mô hình gốc'}`")
        history = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RUNS_DIR.glob("*/metrics.json"), reverse=True)[:10]]
        if history:
            st.dataframe(history, hide_index=True, use_container_width=True)
        else:
            st.caption("Chưa có lần huấn luyện tự động nào. Chạy `python src/pipeline.py` để tạo phiên bản mới.")

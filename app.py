"""
Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường
(Automated Real Estate Valuation & Market Trend Analysis)
Đề tài 11 - Môn Phát triển Hệ thống Thông minh
Sinh viên thực hiện:
  - Vũ Hoàng Hải (K25DTCN286)
  - Vũ Mai Anh (K23DTCN328)
"""

import json
import sys
from pathlib import Path

import folium
from folium.plugins import HeatMap
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# Ensure src is importable
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "src"))

from preprocessing import MODEL_FEATURES, engineer_features, haversine_km

RUNS_DIR = BASE_DIR / "runs"
current = RUNS_DIR / "current.txt"
version = current.read_text().strip() if current.exists() else None
models_dir = RUNS_DIR / version if version else BASE_DIR / "models"

st.set_page_config(
    page_title="Định giá Bất động sản & Phân tích Xu hướng Thị trường",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for clean modern look
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 60%, #0EA5E9 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 700;
        color: white;
    }
    .main-header p {
        margin: 0.35rem 0 0 0;
        font-size: 0.98rem;
        opacity: 0.92;
    }
    .prediction-card {
        background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
        border-left: 6px solid #2563EB;
        padding: 1.25rem 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .prediction-price {
        font-size: 2.3rem;
        font-weight: 800;
        color: #1E3A8A;
        margin: 0.2rem 0;
    }
    .prediction-range {
        font-size: 1rem;
        color: #334155;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(max_entries=2)
def load_artifacts(directory):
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
    st.error(f"Không thể tải mô hình hoặc dữ liệu. Vui lòng chạy `python src/train_and_eda.py` trước.\nChi tiết lỗi: {e}")
    st.stop()

# Sidebar
with st.sidebar:
    st.markdown("### 🎓 Thông tin Dự án")
    st.info(
        "**Đề tài 11:** Hệ thống Định giá Bất động sản & Phân tích Xu hướng Thị trường\n\n"
        "**Môn học:** Phát triển Hệ thống Thông minh\n\n"
        "**Thành viên thực hiện:**\n"
        "- Vũ Hoàng Hải (`K25DTCN286`)\n"
        "- Vũ Mai Anh (`K23DTCN328`)"
    )
    st.markdown("### 📊 Tóm tắt Mô hình")
    best_name = summary["modeling"]["best_model_name"]
    best_metrics = summary["modeling"]["model_results"][best_name]
    st.write("Mô hình đang dùng", best_name)
    st.caption(f"Phiên bản: {version or 'Gốc'}")
    st.metric("Hệ số R² (Test)", f"{best_metrics['R2']:.4f}")
    st.metric("Sai số trung bình (MAPE)", f"{best_metrics['MAPE_pct']:.2f}%")
    st.metric("Dữ liệu huấn luyện", f"{summary['modeling']['train_size']:,} căn")

# Header
st.markdown(
    """
    <div class="main-header">
        <h1>🏠 Hệ thống Định giá Bất động sản & Phân tích Xu hướng Thị trường</h1>
        <p>Automated Real Estate Valuation & Market Trend Analysis — Dữ liệu Thị trường King County, Washington (USA)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs([
    "💰 Định giá Bất động sản",
    "📈 Phân tích Xu hướng Thị trường",
    "🤖 Hiệu năng Mô hình & Dữ liệu",
])

# ==============================================================================
# TAB 1: REAL ESTATE VALUATION
# ==============================================================================
with tab1:
    st.subheader("Nhập thông số Bất động sản cần định giá")
    zip_list = sorted(zip_stats["zipcode"].astype(int).tolist())
    default_zip_idx = zip_list.index(98103) if 98103 in zip_list else 0

    col_form, col_result = st.columns([1.15, 1.0], gap="large")

    with col_form:
        c1, c2, c3 = st.columns(3)
        selected_zip = c1.selectbox("Mã vùng (Zipcode)", zip_list, index=default_zip_idx)
        zip_row = zip_stats[zip_stats["zipcode"] == selected_zip].iloc[0]

        sqft_living = c2.number_input("Diện tích sử dụng (sqft)", min_value=300, max_value=13000, value=2080, step=50)
        sqft_lot = c3.number_input("Diện tích đất (sqft)", min_value=500, max_value=200000, value=7500, step=250)

        c4, c5, c6 = st.columns(3)
        bedrooms = c4.slider("Số phòng ngủ", min_value=1, max_value=10, value=3)
        bathrooms = c5.slider("Số phòng tắm", min_value=0.5, max_value=8.0, value=2.25, step=0.25)
        floors = c6.selectbox("Số tầng", [1.0, 1.5, 2.0, 2.5, 3.0, 3.5], index=2)

        c7, c8, c9 = st.columns(3)
        grade = c7.slider("Chất lượng xây dựng (Grade)", min_value=3, max_value=13, value=8, help="Thang đo King County: 7 = Trung bình, 10+ = Cao cấp")
        condition = c8.slider("Tình trạng nhà (Condition)", min_value=1, max_value=5, value=3, help="1 = Kém, 3 = Trung bình, 5 = Rất tốt")
        view = c9.slider("Điểm tầm nhìn (View)", min_value=0, max_value=4, value=0)

        c10, c11, c12 = st.columns(3)
        yr_built = c10.number_input("Năm xây dựng", min_value=1900, max_value=2015, value=1995, step=1)
        is_renovated_ui = c11.checkbox("Đã từng cải tạo?", value=False)
        yr_renovated = c11.number_input(
            "Năm cải tạo", min_value=1930, max_value=2015, value=2010, step=1, disabled=not is_renovated_ui
        ) if is_renovated_ui else 0
        waterfront = 1 if c12.checkbox("Ven biển / Ven hồ (Waterfront)", value=False) else 0

        with st.expander("⚙️ Tùy chọn nâng cao (Tầng hầm, Tọa độ, Thời điểm giao dịch)", expanded=False):
            a1, a2, a3 = st.columns(3)
            sqft_basement = a1.number_input("Diện tích tầng hầm (sqft)", min_value=0, max_value=int(sqft_living), value=0, step=50)
            sale_year = a2.selectbox("Năm giao dịch", [2014, 2015], index=1)
            sale_month = a3.slider("Tháng giao dịch", min_value=1, max_value=12, value=5)

            a4, a5 = st.columns(2)
            lat = a4.number_input("Vĩ độ (Latitude)", value=float(round(zip_row["lat"], 4)), format="%.4f")
            lon = a5.number_input("Kinh độ (Longitude)", value=float(round(zip_row["long"], 4)), format="%.4f")

        sqft_above = max(0, sqft_living - sqft_basement)
        # Estimate neighborhood living15/lot15 from zipcode medians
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

    with col_result:
        st.markdown(
            f"""
            <div class="prediction-card">
                <div style="font-size: 0.95rem; font-weight: 600; color: #2563EB;">GIÁ TRỊ ƯỚC TÍNH (ESTIMATED MARKET VALUE)</div>
                <div class="prediction-price">${pred_price:,.0f}</div>
                <div class="prediction-range">Tham khảo theo sai số trung vị (±{med_rel_err*100:.1f}%): <b>${low_est:,.0f} — ${high_est:,.0f}</b></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        m1, m2, m3 = st.columns(3)
        zip_med_price = float(zip_row["median_price"])
        zip_med_pps = float(zip_row["median_price_sqft"])
        diff_zip_pct = ((pred_price - zip_med_price) / zip_med_price) * 100
        dist_seattle = float(haversine_km(lat, lon))

        m1.metric("Đơn giá / sqft", f"${pred_pps:,.0f}", f"{pred_pps - zip_med_pps:+.0f} vs Zipcode")
        m2.metric(f"Trung vị Zip {selected_zip}", f"${zip_med_price:,.0f}", f"{diff_zip_pct:+.1f}%")
        m3.metric("Cách TT Seattle", f"{dist_seattle:.1f} km")

        # Comparison bar chart
        comp_bar = pd.DataFrame({
            "Đối tượng": ["BĐS đang định giá", f"Trung vị Zip {selected_zip}", "Trung vị toàn King County"],
            "Giá (USD)": [pred_price, zip_med_price, summary["eda"]["price_median"]],
            "Màu": ["#2563EB", "#0EA5E9", "#64748B"],
        })
        fig_comp = px.bar(
            comp_bar, x="Đối tượng", y="Giá (USD)", color="Đối tượng",
            color_discrete_sequence=["#2563EB", "#0EA5E9", "#94A3B8"],
            text=comp_bar["Giá (USD)"].apply(lambda v: f"${v:,.0f}"),
            title="So sánh với Mặt bằng Giá Khu vực",
        )
        fig_comp.update_layout(showlegend=False, height=280, margin=dict(t=40, b=10, l=10, r=10))
        fig_comp.update_traces(textposition="outside")
        st.plotly_chart(fig_comp, width="stretch")

        # Sensitivity analysis: how sqft_living affects predicted price
        sqft_grid = np.linspace(max(600, sqft_living - 1000), min(8000, sqft_living + 1000), 15)
        sens_rows = pd.concat([input_row] * len(sqft_grid), ignore_index=True)
        sens_rows["sqft_living"] = sqft_grid
        sens_rows["sqft_above"] = np.maximum(0, sqft_grid - sqft_basement)
        sens_fe = engineer_features(sens_rows)
        sens_preds = model.predict(sens_fe[MODEL_FEATURES])

        fig_sens = go.Figure()
        fig_sens.add_trace(go.Scatter(
            x=sqft_grid, y=sens_preds, mode="lines+markers",
            line=dict(color="#2563EB", width=2.5), name="Giá dự đoán"
        ))
        fig_sens.add_trace(go.Scatter(
            x=[sqft_living], y=[pred_price], mode="markers",
            marker=dict(color="#DC2626", size=12, symbol="star"), name="BĐS hiện tại"
        ))
        fig_sens.update_layout(
            title="Phân tích độ nhạy: Ảnh hưởng của Diện tích sử dụng tới Giá",
            xaxis_title="Diện tích sử dụng (sqft)",
            yaxis_title="Giá dự đoán (USD)",
            height=260,
            margin=dict(t=40, b=10, l=10, r=10),
        )
        st.plotly_chart(fig_sens, width="stretch")

    with st.expander("Thử định giá bằng ảnh mặt tiền · Houses Dataset"):
        st.caption("Thí nghiệm riêng trên 535 căn của Houses Dataset. Mặc định là căn số 118 thuộc tập kiểm thử.")
        st.markdown("[Ảnh mặt tiền căn 118 · Ahmed & Moustafa (2016)](https://raw.githubusercontent.com/emanhamed/Houses-dataset/master/Houses%20Dataset/118_frontal.jpg)")
        with st.form("houses"):
            left, right = st.columns(2)
            rooms = left.number_input("Phòng ngủ", 1, 20, 3)
            baths = right.number_input("Phòng tắm", 0.5, 20.0, 2.5, step=0.5)
            area = left.number_input("Diện tích nhà (sqft)", 100, 30000, 1915)
            zipcode = right.number_input("ZIP của nhà trong ảnh", 0, 99999, 92021)
            picture = st.file_uploader("Ảnh mặt tiền", type=["jpg", "jpeg", "png"])
            if st.form_submit_button("Định giá bằng CNN"):
                if picture is None:
                    st.warning("Hãy chọn ảnh mặt tiền.")
                else:
                    from houses_cnn import predict
                    try:
                        estimate = predict(picture, rooms, baths, area, zipcode)
                        st.metric("Dự đoán thử nghiệm", f"${estimate:,.0f}")
                    except OSError:
                        st.error("Không đọc được ảnh hoặc mô hình. Kiểm tra ảnh và models/houses_cnn.pt.")

# ==============================================================================
# TAB 2: MARKET TREND ANALYSIS
# ==============================================================================
with tab2:
    st.subheader("Phân tích Xu hướng Thị trường Bất động sản King County")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Tổng giao dịch hợp lệ", f"{summary['cleaning']['clean_rows']:,}")
    k2.metric("Giá trung vị", f"${summary['eda']['price_median']:,.0f}")
    k3.metric("Giá trung bình", f"${summary['eda']['price_mean']:,.0f}")
    k4.metric("Đơn giá trung vị / sqft", f"${summary['eda']['price_per_sqft_median']:,.0f}")

    # Monthly trend interactive chart
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Bar(
        x=monthly_trends["year_month"], y=monthly_trends["volume"],
        name="Số lượng giao dịch", marker_color="rgba(147, 197, 253, 0.75)", yaxis="y"
    ))
    fig_trend.add_trace(go.Scatter(
        x=monthly_trends["year_month"], y=monthly_trends["median_price"],
        name="Giá trung vị (USD)", mode="lines+markers",
        line=dict(color="#DC2626", width=3), yaxis="y2"
    ))
    fig_trend.add_trace(go.Scatter(
        x=monthly_trends["year_month"], y=monthly_trends["mean_price"],
        name="Giá trung bình (USD)", mode="lines+markers",
        line=dict(color="#059669", width=2, dash="dash"), yaxis="y2"
    ))
    fig_trend.update_layout(
        title="Biến động Giá nhà và Khối lượng Giao dịch theo Tháng (05/2014 – 05/2015)",
        xaxis_title="Tháng",
        yaxis=dict(title="Số lượng giao dịch", side="left"),
        yaxis2=dict(title="Giá nhà (USD)", side="right", overlaying="y"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=420,
    )
    st.plotly_chart(fig_trend, width="stretch")

    col_map, col_zip = st.columns([1.2, 1.0], gap="large")
    with col_map:
        st.markdown("#### Bản đồ nhiệt giá nhà theo khu vực")
        # Mỗi mã bưu chính đóng góp một điểm, tránh đếm lặp theo số giao dịch.
        if st.checkbox("Xem biểu đồ tọa độ khi không có Internet"):
            fig = px.scatter(zip_stats, x="long", y="lat", color="median_price",
                             hover_name="zipcode", color_continuous_scale="Turbo",
                             labels={"median_price": "Giá trung vị (USD)"})
            st.plotly_chart(fig, width="stretch")
        else:
            price_map = folium.Map(location=[47.51, -122.21], zoom_start=9)
            max_price = zip_stats["median_price"].max()
            points = []
            for row in zip_stats.itertuples():
                points.append([row.lat, row.long, row.median_price / max_price])
                folium.CircleMarker(
                    [row.lat, row.long], radius=4, color="#26334b", weight=1,
                    fill=True, fill_color="white", fill_opacity=0.85,
                    tooltip=f"ZIP {row.zipcode} · ${row.median_price:,.0f} · {row.count} giao dịch",
                ).add_to(price_map)
            HeatMap(points, radius=21, blur=15, max_zoom=9, min_opacity=0.15).add_to(price_map)
            components.html(price_map.get_root().render(), height=430)
            st.caption("Trọng số là giá trung vị mỗi mã vùng. Màu nóng tăng khi giá cao hoặc nhiều điểm ở gần nhau. Rê chuột vào chấm để xem giá.")

    with col_zip:
        st.markdown("#### 🏆 Top 10 Zipcode có Giá trung vị Cao nhất")
        top10 = zip_stats.sort_values("median_price", ascending=False).head(10)
        fig_zip = px.bar(
            top10,
            x="median_price",
            y=top10["zipcode"].astype(str),
            orientation="h",
            color="median_price",
            color_continuous_scale="Blues",
            text=top10["median_price"].apply(lambda v: f"${v/1e3:,.0f}k"),
            labels={"median_price": "Giá trung vị (USD)", "y": "Zipcode"},
            height=430,
        )
        fig_zip.update_layout(yaxis=dict(categoryorder="total ascending"), coloraxis_showscale=False)
        st.plotly_chart(fig_zip, width="stretch")

    st.markdown("#### 📋 Bảng tổng hợp Thị trường theo Mã vùng (Zipcode)")
    zip_display = zip_stats.sort_values("median_price", ascending=False).copy()
    zip_display.columns = ["Zipcode", "Giá trung vị (USD)", "Giá trung bình (USD)", "Đơn giá trung vị ($/sqft)", "Số giao dịch", "Vĩ độ TB", "Kinh độ TB"]
    st.dataframe(
        zip_display.style.format({
            "Giá trung vị (USD)": "${:,.0f}",
            "Giá trung bình (USD)": "${:,.0f}",
            "Đơn giá trung vị ($/sqft)": "${:,.0f}",
            "Vĩ độ TB": "{:.4f}",
            "Kinh độ TB": "{:.4f}",
        }),
        width="stretch",
        height=300,
    )

# ==============================================================================
# TAB 3: MODEL PERFORMANCE & EDA INSIGHTS
# ==============================================================================
with tab3:
    st.subheader("Đánh giá và so sánh mô hình · King County")

    res_df = pd.DataFrame(summary["modeling"]["model_results"]).T.reset_index().rename(columns={"index": "Mô hình"})
    c_left, c_right = st.columns(2)
    with c_left:
        fig_r2 = px.bar(
            res_df, x="R2", y="Mô hình", orientation="h",
            text=res_df["R2"].apply(lambda v: f"{v:.4f}"),
            color="R2", color_continuous_scale="Teal",
            title="So sánh Hệ số xác định R² (Càng cao càng tốt)",
        )
        fig_r2.update_layout(xaxis_range=[0.65, 0.95], coloraxis_showscale=False, height=340)
        st.plotly_chart(fig_r2, width="stretch")

    with c_right:
        fig_rmse = px.bar(
            res_df, x="RMSE", y="Mô hình", orientation="h",
            text=res_df["RMSE"].apply(lambda v: f"${v/1e3:,.1f}k"),
            color="RMSE", color_continuous_scale="OrRd",
            title="So sánh Sai số RMSE (USD - Càng thấp càng tốt)",
        )
        fig_rmse.update_layout(coloraxis_showscale=False, height=340)
        st.plotly_chart(fig_rmse, width="stretch")

    st.markdown("#### Bảng chi tiết Hiệu năng các Mô hình trên Tập Kiểm thử (20%)")
    st.dataframe(
        res_df.style.format({"RMSE": "${:,.2f}", "MAE": "${:,.2f}", "R2": "{:.4f}", "MAPE_pct": "{:.2f}%"}),
        width="stretch",
    )

    col_fi, col_seg = st.columns([1.2, 1.0])
    with col_fi:
        st.markdown("#### 🔍 Top 10 Đặc trưng ảnh hưởng mạnh nhất đến Giá nhà")
        fi_df = pd.DataFrame(
            list(summary["modeling"]["top_10_features"].items()),
            columns=["Đặc trưng", "Mức độ quan trọng"],
        )
        fig_fi = px.bar(
            fi_df, x="Mức độ quan trọng", y="Đặc trưng", orientation="h",
            color="Mức độ quan trọng", color_continuous_scale="Viridis",
            height=360,
        )
        fig_fi.update_layout(yaxis=dict(categoryorder="total ascending"), coloraxis_showscale=False)
        st.plotly_chart(fig_fi, width="stretch")

    with col_seg:
        st.markdown("#### 🎯 Đánh giá Sai số theo Phân khúc Giá")
        seg_df = pd.DataFrame(summary["modeling"]["segment_metrics"]).T.reset_index().rename(
            columns={"index": "Phân khúc giá", "count": "Số mẫu Test", "MAE": "MAE (USD)", "MAPE_pct": "MAPE (%)"}
        )
        st.dataframe(
            seg_df.style.format({"MAE (USD)": "${:,.0f}", "MAPE (%)": "{:.2f}%"}),
            width="stretch",
        )
        st.info(
            f"**Kiểm chứng chéo 5-Fold Cross-Validation (XGBoost Tuned):**\n\n"
            f"- R² trung bình: **{summary['modeling']['cv_5fold_r2_mean']:.4f} ± {summary['modeling']['cv_5fold_r2_std']:.4f}**\n"
            f"- RMSE trung bình: **${summary['modeling']['cv_5fold_rmse_mean']:,.0f} ± ${summary['modeling']['cv_5fold_rmse_std']:,.0f}**"
        )

    st.subheader("Kết quả riêng trên Houses Dataset")
    houses = json.loads((BASE_DIR / "models/houses_cnn.json").read_text())
    st.caption(f"{houses['train']} căn huấn luyện, {houses['test']} căn kiểm thử. Cùng cách chia cho cả 4 mô hình. Chỉ CNN dùng thêm ảnh mặt tiền.")
    st.dataframe(pd.DataFrame(houses["results"]).T, width="stretch")
    st.markdown("[Dữ liệu và ảnh của Ahmed & Moustafa (2016)](https://github.com/emanhamed/Houses-dataset)")

    with st.expander("MLOps · Lịch sử cập nhật King County"):
        st.write("Đang dùng", version or "mô hình gốc")
        history = []
        for path in sorted(RUNS_DIR.glob("*/metrics.json"), reverse=True)[:10]:
            history.append(json.loads(path.read_text()))
        if history:
            st.dataframe(history, hide_index=True, width="stretch")
        else:
            st.caption("Chưa có lần cập nhật nào. Chạy python src/pipeline.py để huấn luyện lại.")

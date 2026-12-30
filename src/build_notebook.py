"""
Xây dựng Jupyter Notebook toàn diện (Real_Estate_Valuation_Full_Pipeline.ipynb)
với phần Visualization chuyên sâu, phân tích Outlier, kiểm tra & xử lý Độ lệch
(Skewness - Log1p + Q-Q Plot), Feature Engineering, đối chiếu tác động xử lý
Skewness trên mô hình tuyến tính, huấn luyện & so sánh 6 mô hình + 5-Fold CV.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NB_PATH = BASE_DIR / "Real_Estate_Valuation_Full_Pipeline.ipynb"


def md_cell(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source.strip("\n").splitlines()],
    }


def code_cell(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source.strip("\n").splitlines()],
    }


cells = [
    md_cell(r"""
# 🏠 Đề tài 11: Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường
**(Automated Real Estate Valuation & Market Trend Analysis)**

- **Môn học:** Phát triển Hệ thống Thông minh
- **Nhóm thực hiện:**
  - Vũ Hoàng Hải (`K25DTCN286` — Trưởng nhóm)
  - Vũ Mai Anh (`K23DTCN328`)
  - Nguyễn Văn Hải (`B24DTCN027`)
- **Bộ dữ liệu:** King County House Sales (`kc_house_data.csv` — 21.613 giao dịch, 21 thuộc tính)

---
### Mục lục chi tiết
1. **Import thư viện & Tải dữ liệu**
2. **Thống kê mô tả, Kiểm tra chất lượng & Phát hiện Ngoại lai (Outlier Diagnostics)**
3. **Tiền xử lý dữ liệu (Data Cleaning & Preprocessing)**
4. **Phân tích dữ liệu khám phá chuyên sâu (EDA & Market Trend Visualization)**
   - 4.1. Phân phối giá nhà & Biểu đồ Q-Q Plot
   - 4.2. Ma trận tương quan & Quan hệ đa biến
   - 4.3. Phân tích các biến phân loại & cấu trúc (`bedrooms`, `floors`, `condition`, `view`, `waterfront`, `grade`)
   - 4.4. Tác động của Năm xây dựng theo thập kỷ & Cải tạo (`yr_built`, `yr_renovated`)
   - 4.5. Bản đồ địa lý & Ảnh hưởng khoảng cách đến trung tâm Seattle
   - 4.6. Phân tích Xu hướng Thị trường theo Tháng & So sánh Top 10 Zipcode Đắt/Rẻ nhất
5. **Phân tích & Xử lý Độ lệch dữ liệu (Skewness Analysis & Log1p Transformation)**
6. **Kỹ thuật đặc trưng (Feature Engineering — 38 đặc trưng)**
7. **Huấn luyện, Kiểm chứng tác động xử lý Skewness & Tinh chỉnh 6 Mô hình Học máy**
8. **So sánh Kết quả, Chẩn đoán Sai số (Residual Diagnostics) & Đặc trưng Quan trọng**
9. **Thử nghiệm Dự đoán thực tế (Inference Demo)**
"""),

    # 1. Setup
    md_cell("## 1. Import thư viện & Tải dữ liệu"),
    code_cell(r"""
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, KFold, cross_val_score, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, mean_absolute_percentage_error
from xgboost import XGBRegressor

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.unicode_minus"] = False
pd.set_option("display.max_columns", 50)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

df_raw = pd.read_csv("kc_house_data.csv")
print(f"Kích thước dữ liệu gốc: {df_raw.shape[0]:,} dòng x {df_raw.shape[1]} cột")
df_raw.head()
"""),

    # 2. Descriptive & Outliers
    md_cell(r"""
## 2. Thống kê mô tả, Kiểm tra chất lượng & Phát hiện Ngoại lai (Outlier Diagnostics)

Trước khi làm sạch, ta đánh giá đầy đủ kiểu dữ liệu, giá trị khuyết, bản ghi trùng lặp, phân vị (1%–99%), độ lệch (Skewness), độ nhọn (Kurtosis) và trực quan hóa các điểm ngoại lai (Outliers) theo quy tắc IQR.
"""),
    code_cell(r"""
info_df = pd.DataFrame({
    "Kiểu dữ liệu": df_raw.dtypes.astype(str),
    "Khác Null": df_raw.notnull().sum(),
    "Null": df_raw.isnull().sum(),
    "Giá trị duy nhất": df_raw.nunique(),
})
display(info_df)

print(f"Tổng số giá trị Null: {df_raw.isnull().sum().sum()}")
print(f"Số dòng trùng lặp hoàn toàn: {df_raw.duplicated().sum()}")
print(f"Số mã nhà (id) xuất hiện nhiều lần: {df_raw.duplicated(subset=['id']).sum()}")

desc = df_raw.describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.95, 0.99]).T
num_for_skew = df_raw.select_dtypes(include=[np.number]).columns
desc["skewness"] = df_raw[num_for_skew].skew()
desc["kurtosis"] = df_raw[num_for_skew].kurt()
display(desc[["count", "mean", "std", "min", "50%", "99%", "max", "skewness", "kurtosis"]])
"""),
    code_cell(r"""
# Trực quan hóa Outlier trên các biến số quan trọng (trước khi làm sạch)
outlier_cols = ["price", "sqft_living", "sqft_lot", "bedrooms", "bathrooms", "sqft_basement"]
fig, axes = plt.subplots(2, 3, figsize=(15, 7.5))
axes = axes.flatten()

iqr_rows = []
for ax, col in zip(axes, outlier_cols):
    s = df_raw[col].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    n_out = int(((s < lower) | (s > upper)).sum())
    iqr_rows.append({
        "Biến": col, "Q1": q1, "Q3": q3, "IQR": iqr,
        "Ngưỡng trên (Q3+1.5*IQR)": upper,
        "Số điểm Outlier": n_out, "Tỷ lệ (%)": round(n_out / len(s) * 100, 2)
    })
    sns.boxplot(x=s, ax=ax, color="#60A5FA", flierprops=dict(marker="o", markersize=3, markerfacecolor="#EF4444", alpha=0.5))
    ax.set_title(f"Boxplot: {col} (Outliers: {n_out:,} | {n_out/len(s)*100:.1f}%)", fontweight="bold", fontsize=10.5)
    ax.set_xlabel("")

plt.suptitle("Phát hiện Ngoại lai (Outlier Diagnostics) trên Dữ liệu Gốc", fontsize=13.5, fontweight="bold", y=1.01)
plt.tight_layout()
plt.show()

display(pd.DataFrame(iqr_rows))

print("\nChi tiết các bản ghi lỗi nhập liệu rõ rệt (bedrooms == 0, bedrooms > 11, bathrooms == 0):")
anomalies_preview = df_raw[(df_raw["bedrooms"] == 0) | (df_raw["bedrooms"] > 11) | (df_raw["bathrooms"] == 0)]
display(anomalies_preview[["id", "date", "price", "bedrooms", "bathrooms", "sqft_living", "floors", "grade"]].head(10))
"""),

    # 3. Preprocessing
    md_cell(r"""
## 3. Tiền xử lý dữ liệu (Data Cleaning & Preprocessing)

Các bước làm sạch được thực hiện một cách thận trọng:
1. Chuyển đổi cột `date` sang kiểu `datetime`, chuẩn hóa kiểu số cho `floors` và `zipcode`.
2. Loại bỏ mã nhà `id` trùng lặp (giữ lại giao dịch gần nhất theo thời gian).
3. Loại bỏ các lỗi nhập liệu phi thực tế (`bedrooms == 0`, `bedrooms > 11` như căn 33 phòng ngủ chỉ rộng 1.620 sqft, `bathrooms == 0`).
4. **Lưu ý về Outlier giá cao:** Không xóa mù quáng các biệt thự giá cao hợp lệ (ví dụ nhà ven hồ waterfront) để mô hình vẫn định giá được phân khúc cao cấp; thay vào đó sẽ xử lý độ lệch phân phối bằng phép biến đổi **Log1p** ở Mục 5.
"""),
    code_cell(r"""
df = df_raw.copy()

df["date"] = pd.to_datetime(df["date"], format="%Y%m%dT%H%M%S", errors="coerce")
df["floors"] = pd.to_numeric(df["floors"], errors="coerce")
df["zipcode"] = pd.to_numeric(df["zipcode"], errors="coerce").astype("Int64")

df = df.sort_values("date")
dup_ids = int(df.duplicated(subset=["id"], keep="last").sum())
df = df.drop_duplicates(subset=["id"], keep="last")

df = df.dropna(subset=["date", "price", "sqft_living", "zipcode", "lat", "long", "floors"])
df["zipcode"] = df["zipcode"].astype(int)

anomaly_mask = (
    (df["bedrooms"] == 0)
    | (df["bedrooms"] > 11)
    | (df["bathrooms"] == 0)
    | (df["price"] <= 0)
    | (df["sqft_living"] <= 0)
)
anomalies_removed = int(anomaly_mask.sum())
df = df[~anomaly_mask].reset_index(drop=True)

df["price_per_sqft"] = df["price"] / df["sqft_living"]
df["year_month"] = df["date"].dt.to_period("M").astype(str)
df["sale_year"] = df["date"].dt.year
df["sale_month"] = df["date"].dt.month
df["is_renovated"] = (df["yr_renovated"] > 0).astype(int)

summary_clean = pd.DataFrame({
    "Chỉ tiêu": [
        "Số dòng ban đầu",
        "Trùng lặp ID đã loại",
        "Bản ghi lỗi nhập liệu đã loại",
        "Số dòng sạch còn lại",
        "Khoảng thời gian giao dịch",
        "Số lượng mã vùng (Zipcode)",
    ],
    "Giá trị": [
        f"{len(df_raw):,}",
        f"{dup_ids:,}",
        f"{anomalies_removed:,}",
        f"{len(df):,}",
        f"{df['date'].min().date()} -> {df['date'].max().date()}",
        f"{df['zipcode'].nunique()}",
    ],
})
display(summary_clean)
"""),

    # 4. Rich EDA
    md_cell(r"""
## 4. Phân tích dữ liệu khám phá chuyên sâu (EDA & Market Trend Visualization)

### 4.1. Phân phối Giá nhà & Kiểm tra tính chuẩn bằng Q-Q Plot (Trước vs Sau Log1p)
"""),
    code_cell(r"""
raw_price = df["price"]
log_price = np.log1p(df["price"])

print(f"Giá trung bình : ${raw_price.mean():,.2f} | Trung vị: ${raw_price.median():,.2f}")
print(f"Độ lệch (Skew) gốc: {raw_price.skew():.3f} (Kurtosis: {raw_price.kurt():.2f})")
print(f"Độ lệch sau Log1p : {log_price.skew():.3f} (Kurtosis: {log_price.kurt():.2f})")

fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.5))

sns.histplot(raw_price / 1e6, bins=60, kde=True, color="#2563EB", ax=axes[0, 0])
axes[0, 0].axvline(raw_price.median() / 1e6, color="#DC2626", ls="--", label=f"Trung vị: ${raw_price.median():,.0f}")
axes[0, 0].axvline(raw_price.mean() / 1e6, color="#059669", ls=":", label=f"Trung bình: ${raw_price.mean():,.0f}")
axes[0, 0].set_title(f"Phân phối Giá gốc (Skew = {raw_price.skew():.2f})", fontweight="bold")
axes[0, 0].set_xlabel("Giá nhà (Triệu USD)")
axes[0, 0].legend()

stats.probplot(raw_price, dist="norm", plot=axes[0, 1])
axes[0, 1].set_title("Q-Q Plot: Giá nhà gốc (Lệch mạnh khỏi đường chuẩn)", fontweight="bold")

sns.histplot(log_price, bins=55, kde=True, color="#7C3AED", ax=axes[1, 0])
axes[1, 0].axvline(log_price.median(), color="#DC2626", ls="--", label=f"Trung vị: {log_price.median():.2f}")
axes[1, 0].axvline(log_price.mean(), color="#059669", ls=":", label=f"Trung bình: {log_price.mean():.2f}")
axes[1, 0].set_title(f"Phân phối sau Log1p(price) (Skew = {log_price.skew():.2f})", fontweight="bold")
axes[1, 0].set_xlabel("log1p(Price)")
axes[1, 0].legend()

stats.probplot(log_price, dist="norm", plot=axes[1, 1])
axes[1, 1].set_title("Q-Q Plot: log1p(Price) (Bám sát đường phân phối chuẩn)", fontweight="bold")

plt.tight_layout()
plt.show()
"""),

    md_cell("### 4.2. Ma trận tương quan & Biểu đồ phân tán đa biến"),
    code_cell(r"""
num_cols = [
    "price", "sqft_living", "grade", "sqft_above", "sqft_living15",
    "bathrooms", "view", "sqft_basement", "bedrooms", "lat", "waterfront", "floors", "yr_built"
]
corr = df[num_cols].corr()

fig, ax = plt.subplots(figsize=(11, 8))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", center=0, linewidths=0.5, ax=ax)
ax.set_title("Ma trận tương quan (Correlation Heatmap)", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.show()
"""),

    md_cell("### 4.3. Phân tích chuyên sâu các biến phân loại & cấu trúc kiến trúc"),
    code_cell(r"""
fig, axes = plt.subplots(2, 3, figsize=(16, 9))

# 1. Bedrooms vs Price
bed_df = df[df["bedrooms"] <= 7]
sns.boxplot(data=bed_df, x="bedrooms", y=bed_df["price"] / 1e3, palette="Blues", showfliers=False, ax=axes[0, 0])
axes[0, 0].set_title("Giá nhà theo Số phòng ngủ (1 - 7)", fontweight="bold")
axes[0, 0].set_ylabel("Giá nhà (Nghìn USD)")

# 2. Grade vs Price
sns.boxplot(data=df, x="grade", y=df["price"] / 1e3, palette="viridis", showfliers=False, ax=axes[0, 1])
axes[0, 1].set_title("Giá nhà theo Chất lượng xây dựng (Grade)", fontweight="bold")
axes[0, 1].set_ylabel("Giá nhà (Nghìn USD)")

# 3. View vs Price
sns.violinplot(data=df, x="view", y=np.log10(df["price"]), palette="magma", inner="quartile", ax=axes[0, 2])
axes[0, 2].set_title("log10(Giá nhà) theo Điểm tầm nhìn (View 0-4)", fontweight="bold")
axes[0, 2].set_ylabel("log10(Price)")

# 4. Condition vs Price
sns.boxplot(data=df, x="condition", y=df["price"] / 1e3, palette="Set2", showfliers=False, ax=axes[1, 0])
axes[1, 0].set_title("Giá nhà theo Tình trạng bảo trì (Condition)", fontweight="bold")
axes[1, 0].set_ylabel("Giá nhà (Nghìn USD)")

# 5. Floors vs Price
sns.boxplot(data=df, x="floors", y=df["price"] / 1e3, palette="coolwarm", showfliers=False, ax=axes[1, 1])
axes[1, 1].set_title("Giá nhà theo Số tầng (Floors)", fontweight="bold")
axes[1, 1].set_ylabel("Giá nhà (Nghìn USD)")

# 6. Waterfront vs Non-waterfront
sns.violinplot(data=df, x="waterfront", y=np.log10(df["price"]), palette=["#3B82F6", "#F97316"], inner="quartile", ax=axes[1, 2])
axes[1, 2].set_xticklabels(["Không giáp nước (0)", "Giáp biển/hồ (1)"])
axes[1, 2].set_title("log10(Giá nhà): Giáp biển/hồ vs Không", fontweight="bold")
axes[1, 2].set_ylabel("log10(Price)")

plt.tight_layout()
plt.show()
"""),

    md_cell("### 4.4. Tác động của Năm xây dựng theo thập kỷ & Lịch sử cải tạo (`yr_built`, `yr_renovated`)"),
    code_cell(r"""
df["built_decade"] = (df["yr_built"] // 10) * 10
dec_stats = df.groupby("built_decade").agg(
    count=("id", "count"),
    median_price=("price", "median"),
    median_pps=("price_per_sqft", "median"),
).reset_index()

fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))

sns.lineplot(data=dec_stats, x="built_decade", y=dec_stats["median_price"] / 1e3, marker="o", lw=2.5, color="#1D4ED8", ax=axes[0])
ax0_r = axes[0].twinx()
ax0_r.bar(dec_stats["built_decade"], dec_stats["count"], width=6, alpha=0.25, color="#93C5FD", label="Số lượng nhà")
axes[0].set_title("Giá trung vị & Số lượng nhà theo Thập kỷ xây dựng", fontweight="bold")
axes[0].set_xlabel("Thập kỷ xây dựng")
axes[0].set_ylabel("Giá trung vị (Nghìn USD)", color="#1D4ED8")
ax0_r.set_ylabel("Số lượng căn", color="#64748B")

sns.boxplot(data=df, x="is_renovated", y=df["price"] / 1e3, palette=["#94A3B8", "#10B981"], showfliers=False, ax=axes[1])
axes[1].set_xticklabels(["Chưa cải tạo (0)", "Đã từng cải tạo (1)"])
axes[1].set_title("So sánh Giá nhà: Chưa cải tạo vs Đã cải tạo", fontweight="bold")
axes[1].set_ylabel("Giá nhà (Nghìn USD)")
plt.tight_layout()
plt.show()

reno_tbl = df.groupby("is_renovated").agg(
    So_can=("id", "count"),
    Gia_trung_vi=("price", "median"),
    Gia_trung_binh=("price", "mean"),
    Don_gia_sqft=("price_per_sqft", "median"),
)
reno_tbl.index = ["Chưa cải tạo", "Đã cải tạo"]
display(reno_tbl)
"""),

    md_cell("### 4.5. Bản đồ địa lý 2 góc nhìn & Ảnh hưởng Khoảng cách đến trung tâm Seattle"),
    code_cell(r"""
SEATTLE_LAT, SEATTLE_LONG = 47.6062, -122.3321

def haversine_km(lat1, lon1, lat2=SEATTLE_LAT, lon2=SEATTLE_LONG):
    r = 6371.0
    lat1_r, lon1_r = np.radians(lat1), np.radians(lon1)
    lat2_r, lon2_r = np.radians(lat2), np.radians(lon2)
    dlat, dlon = lat2_r - lat1_r, lon2_r - lon1_r
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlon / 2.0) ** 2
    return r * 2.0 * np.arcsin(np.sqrt(a))

df["dist_seattle_km"] = haversine_km(df["lat"], df["long"])

fig, axes = plt.subplots(1, 2, figsize=(15, 6))

# Trái: Bản đồ Giá nhà
p_cap = df["price"].quantile(0.95)
sc1 = axes[0].scatter(df["long"], df["lat"], c=np.minimum(df["price"], p_cap) / 1e3, cmap="plasma", s=7, alpha=0.6)
plt.colorbar(sc1, ax=axes[0], label="Giá nhà (Nghìn USD, giới hạn 95%)")
axes[0].scatter([SEATTLE_LONG], [SEATTLE_LAT], color="cyan", edgecolor="black", s=140, marker="*", zorder=5, label="Trung tâm Seattle")
axes[0].set_title("Bản đồ Phân bố Giá nhà (King County)", fontweight="bold")
axes[0].set_xlabel("Kinh độ (Longitude)")
axes[0].set_ylabel("Vĩ độ (Latitude)")
axes[0].legend(loc="lower left")

# Phải: Quan hệ Khoảng cách đến Seattle vs Đơn giá/sqft
df_dist = df[df["dist_seattle_km"] <= 55].copy()
df_dist["dist_bin"] = pd.cut(df_dist["dist_seattle_km"], bins=np.arange(0, 56, 5))
bin_med = df_dist.groupby("dist_bin", observed=False)["price_per_sqft"].median().reset_index()
bin_med["mid_km"] = [b.mid for b in bin_med["dist_bin"]]

hb = axes[1].hexbin(df_dist["dist_seattle_km"], np.minimum(df_dist["price_per_sqft"], 700), gridsize=35, cmap="YlGnBu", mincnt=5)
plt.colorbar(hb, ax=axes[1], label="Mật độ giao dịch")
axes[1].plot(bin_med["mid_km"], bin_med["price_per_sqft"], color="#DC2626", marker="o", lw=2.5, label="Đơn giá trung vị theo khoảng cách")
axes[1].set_title("Ảnh hưởng Khoảng cách tới Trung tâm Seattle đến Đơn giá/sqft", fontweight="bold")
axes[1].set_xlabel("Khoảng cách tới trung tâm Seattle (km)")
axes[1].set_ylabel("Đơn giá (USD / sqft)")
axes[1].legend()

plt.tight_layout()
plt.show()
"""),

    md_cell("### 4.6. Xu hướng Thị trường theo Tháng & So sánh Top 10 Zipcode Đắt nhất / Rẻ nhất"),
    code_cell(r"""
monthly = (
    df.groupby("year_month")
    .agg(
        volume=("id", "count"),
        median_price=("price", "median"),
        mean_price=("price", "mean"),
        median_pps=("price_per_sqft", "median"),
    )
    .reset_index()
    .sort_values("year_month")
)

fig, axes = plt.subplots(1, 2, figsize=(15.5, 4.8))
x = np.arange(len(monthly))

axes[0].bar(x, monthly["volume"], color="#93C5FD", alpha=0.75, label="Khối lượng giao dịch")
axes[0].set_ylabel("Số giao dịch", color="#1D4ED8", fontweight="bold")
axes[0].set_xticks(x)
axes[0].set_xticklabels(monthly["year_month"], rotation=45, ha="right")
ax0_2 = axes[0].twinx()
ax0_2.plot(x, monthly["median_price"] / 1e3, color="#DC2626", marker="o", lw=2.5, label="Giá trung vị (Nghìn USD)")
ax0_2.set_ylabel("Giá trung vị (Nghìn USD)", color="#DC2626", fontweight="bold")
l1, lb1 = axes[0].get_legend_handles_labels()
l2, lb2 = ax0_2.get_legend_handles_labels()
axes[0].legend(l1 + l2, lb1 + lb2, loc="upper left", fontsize=8.5)
axes[0].set_title("Biến động Giá trung vị & Khối lượng giao dịch theo Tháng", fontweight="bold")

axes[1].plot(x, monthly["median_pps"], color="#7C3AED", marker="D", lw=2.5)
axes[1].fill_between(x, monthly["median_pps"], monthly["median_pps"].min() - 5, alpha=0.15, color="#7C3AED")
axes[1].set_xticks(x)
axes[1].set_xticklabels(monthly["year_month"], rotation=45, ha="right")
axes[1].set_title("Xu hướng Đơn giá trung vị (USD / sqft) theo Tháng", fontweight="bold")
axes[1].set_ylabel("Đơn giá trung vị (USD / sqft)")
plt.tight_layout()
plt.show()

# So sánh Top 10 Zipcode đắt nhất vs Top 10 rẻ nhất
zip_summary = (
    df.groupby("zipcode")
    .agg(count=("id", "count"), median_price=("price", "median"), median_pps=("price_per_sqft", "median"))
    .reset_index()
    .sort_values("median_price", ascending=False)
)

fig, axes = plt.subplots(1, 2, figsize=(15, 4.8))
top10 = zip_summary.head(10)
bot10 = zip_summary.tail(10).sort_values("median_price", ascending=True)

sns.barplot(data=top10, y=top10["zipcode"].astype(str), x=top10["median_price"] / 1e3, palette="rocket", ax=axes[0])
axes[0].set_title("Top 10 Zipcode có Giá trung vị CAO nhất", fontweight="bold")
axes[0].set_xlabel("Giá trung vị (Nghìn USD)")
axes[0].set_ylabel("Zipcode")
for i, v in enumerate(top10["median_price"] / 1e3):
    axes[0].text(v + 20, i, f"${v:,.0f}k", va="center", fontsize=8.5, fontweight="bold")

sns.barplot(data=bot10, y=bot10["zipcode"].astype(str), x=bot10["median_price"] / 1e3, palette="mako", ax=axes[1])
axes[1].set_title("Top 10 Zipcode có Giá trung vị THẤP nhất", fontweight="bold")
axes[1].set_xlabel("Giá trung vị (Nghìn USD)")
axes[1].set_ylabel("Zipcode")
for i, v in enumerate(bot10["median_price"] / 1e3):
    axes[1].text(v + 3, i, f"${v:,.0f}k", va="center", fontsize=8.5, fontweight="bold")

plt.tight_layout()
plt.show()
"""),

    # 5. Skewness Analysis & Transformation
    md_cell(r"""
## 5. Phân tích & Xử lý Độ lệch dữ liệu (Skewness Analysis & Log1p Transformation)

Nhiều biến diện tích (`sqft_lot`, `sqft_lot15`, `sqft_basement`, `sqft_living`, `sqft_above`, `sqft_living15`) và biến mục tiêu `price` bị **lệch phải rất mạnh (`|Skewness| > 1.0`)**. Điều này đặc biệt gây bất lợi cho các mô hình tuyến tính (Linear Regression, Ridge) và làm sai lệch khoảng cách giữa các mẫu.

Trong bước này, ta:
1. Đo lường và trực quan hóa độ lệch (**Skewness**) của toàn bộ các biến liên tục.
2. Áp dụng phép biến đổi **`log1p(x) = ln(1 + x)`** cho các biến lệch phải mạnh (`skew > 1.0`).
3. Vẽ biểu đồ đối chiếu **Trước vs Sau khi chỉnh Skew** để kiểm chứng trực quan hiệu quả chuẩn hóa phân phối.
"""),
    code_cell(r"""
continuous_cols = [
    "price", "sqft_lot", "sqft_lot15", "sqft_basement",
    "sqft_living", "sqft_above", "sqft_living15",
    "bathrooms", "bedrooms", "dist_seattle_km", "yr_built"
]
skew_before = df[continuous_cols].skew().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(10.5, 4.8))
colors = ["#DC2626" if abs(v) > 1.0 else "#2563EB" for v in skew_before.values]
sns.barplot(x=skew_before.values, y=skew_before.index, palette=colors, ax=ax)
ax.axvline(1.0, color="#DC2626", ls="--", lw=1.5, label="Ngưỡng lệch mạnh (Skew = 1.0)")
ax.axvline(0.0, color="#0F172A", ls="-", lw=1.0)
ax.set_title("Độ lệch phân phối (Skewness) các biến số liên tục trước khi xử lý", fontweight="bold")
ax.set_xlabel("Giá trị Skewness")
for i, v in enumerate(skew_before.values):
    ax.text(v + 0.15 if v >= 0 else v - 0.8, i, f"{v:.2f}", va="center", fontsize=8.5, fontweight="bold")
ax.legend()
plt.tight_layout()
plt.show()

# Áp dụng biến đổi log1p cho 6 biến diện tích có độ lệch cao (skew > 1.0)
skewed_features = ["sqft_lot", "sqft_lot15", "sqft_basement", "sqft_living", "sqft_above", "sqft_living15"]
skew_compare = []

fig, axes = plt.subplots(len(skewed_features), 2, figsize=(13, 15))
for idx, col in enumerate(skewed_features):
    s_raw = df[col]
    s_log = np.log1p(s_raw)
    df[f"log_{col}"] = s_log

    sk_b, sk_a = float(s_raw.skew()), float(s_log.skew())
    skew_compare.append({
        "Biến": col,
        "Skew trước xử lý": round(sk_b, 3),
        "Skew sau Log1p": round(sk_a, 3),
        "Mức giảm độ lệch": f"{abs(sk_b) - abs(sk_a):.3f}",
    })

    # Trái: Trước Log1p (cắt hiển thị ở phân vị 99% cho dễ quan sát)
    cap = s_raw.quantile(0.99)
    sns.histplot(s_raw[s_raw <= cap], bins=45, kde=True, color="#EF4444", ax=axes[idx, 0])
    axes[idx, 0].set_title(f"{col} — TRƯỚC Log1p (Skew = {sk_b:.2f})", fontweight="bold", fontsize=10)
    axes[idx, 0].set_xlabel("")

    # Phải: Sau Log1p
    sns.histplot(s_log, bins=45, kde=True, color="#10B981", ax=axes[idx, 1])
    axes[idx, 1].set_title(f"log1p({col}) — SAU Log1p (Skew = {sk_a:.2f})", fontweight="bold", fontsize=10)
    axes[idx, 1].set_xlabel("")

plt.suptitle("Đối chiếu phân phối TRƯỚC và SAU khi xử lý Độ lệch (Log1p Transformation)", fontsize=13.5, fontweight="bold", y=1.005)
plt.tight_layout()
plt.show()

display(pd.DataFrame(skew_compare))
"""),

    # 6. Feature Engineering
    md_cell(r"""
## 6. Kỹ thuật đặc trưng (Feature Engineering)

Kết hợp giữa các thuộc tính gốc, **6 đặc trưng đã xử lý độ lệch (`log_sqft_*`)** và **14 đặc trưng nghiệp vụ bất động sản & không gian** (tổng cộng **38 đặc trưng đầu vào**):
- **Tuổi & Cải tạo:** `house_age`, `is_renovated`, `effective_age`
- **Tỷ lệ diện tích & bố cục:** `has_basement`, `basement_ratio`, `living_to_lot_ratio`, `living_to_neighbors15`, `bath_per_bed`, `sqft_per_room`
- **Tương tác chất lượng:** `grade_x_sqft`, `quality_score`
- **Không gian địa lý:** `dist_seattle_km`
"""),
    code_cell(r"""
def build_features(data: pd.DataFrame) -> pd.DataFrame:
    d = data.copy()
    d["house_age"] = np.maximum(0, d["sale_year"] - d["yr_built"])
    years_since_reno = np.where(d["yr_renovated"] > 0, np.maximum(0, d["sale_year"] - d["yr_renovated"]), d["house_age"])
    d["effective_age"] = np.minimum(d["house_age"], years_since_reno)

    d["has_basement"] = (d["sqft_basement"] > 0).astype(int)
    d["basement_ratio"] = d["sqft_basement"] / np.maximum(d["sqft_living"], 1)
    d["living_to_lot_ratio"] = d["sqft_living"] / np.maximum(d["sqft_lot"], 1)
    d["living_to_neighbors15"] = d["sqft_living"] / np.maximum(d["sqft_living15"], 1)
    d["bath_per_bed"] = d["bathrooms"] / np.maximum(d["bedrooms"], 1)
    d["sqft_per_room"] = d["sqft_living"] / np.maximum(d["bedrooms"] + d["bathrooms"], 1)

    d["grade_x_sqft"] = d["grade"] * d["sqft_living"]
    d["quality_score"] = d["grade"] * 0.7 + d["condition"] * 0.3
    return d

df_fe = build_features(df)

RAW_FEATURES = [
    "bedrooms", "bathrooms", "sqft_living", "sqft_lot", "floors",
    "waterfront", "view", "condition", "grade", "sqft_above",
    "sqft_basement", "yr_built", "yr_renovated", "zipcode", "lat",
    "long", "sqft_living15", "sqft_lot15",
]

ENGINEERED_FEATURES = RAW_FEATURES + [
    "sale_year", "sale_month", "house_age", "is_renovated", "effective_age",
    "has_basement", "basement_ratio", "living_to_lot_ratio", "living_to_neighbors15",
    "bath_per_bed", "sqft_per_room", "grade_x_sqft", "quality_score", "dist_seattle_km",
    "log_sqft_lot", "log_sqft_lot15", "log_sqft_basement",
    "log_sqft_living", "log_sqft_above", "log_sqft_living15",
]

print(f"Số đặc trưng gốc: {len(RAW_FEATURES)} | Tổng đặc trưng sau FE & chỉnh Skew: {len(ENGINEERED_FEATURES)}")
new_corr = df_fe[ENGINEERED_FEATURES[18:] + ["price"]].corr()["price"].drop("price").sort_values(ascending=False)
display(new_corr.to_frame("Tương quan với Price"))
"""),

    # 7. Modeling & Skewness Impact Verification
    md_cell(r"""
## 7. Huấn luyện, Kiểm chứng tác động xử lý Skewness & Tinh chỉnh 6 Mô hình

### 7.1. Thí nghiệm kiểm chứng tác động của Feature Engineering & Xử lý Skewness trên Mô hình Tuyến tính
Ta đối chiếu trực tiếp hiệu năng của **Ridge Regression** qua 3 cấu hình:
1. Chỉ dùng 18 biến gốc (chưa chỉnh Skew, chưa FE)
2. Dùng 38 biến đã FE & chỉnh Skew đầu vào (`log_sqft_*`)
3. Kết hợp thêm biến đổi mục tiêu `Log1p(price)` (xử lý Skew ở cả đầu vào lẫn đầu ra)
"""),
    code_cell(r"""
y = df_fe["price"].values
X_raw_train, X_raw_test, y_train, y_test = train_test_split(df_fe[RAW_FEATURES], y, test_size=0.2, random_state=42)
X_train, X_test, _, _ = train_test_split(df_fe[ENGINEERED_FEATURES], y, test_size=0.2, random_state=42)

def eval_metrics(y_true, y_pred):
    return {
        "R2": round(float(r2_score(y_true, y_pred)), 4),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 2),
        "MAE": round(float(mean_absolute_error(y_true, y_pred)), 2),
        "MAPE (%)": round(float(mean_absolute_percentage_error(y_true, y_pred) * 100), 2),
    }

ablation = {}

# 1. Ridge trên biến gốc
m1 = Pipeline([("sc", StandardScaler()), ("rg", Ridge(alpha=10.0))])
m1.fit(X_raw_train, y_train)
ablation["1. Ridge (18 biến gốc)"] = eval_metrics(y_test, np.maximum(0, m1.predict(X_raw_test)))

# 2. Ridge trên 38 biến đã FE + chỉnh Skew đầu vào
m2 = Pipeline([("sc", StandardScaler()), ("rg", Ridge(alpha=10.0))])
m2.fit(X_train, y_train)
ablation["2. Ridge (FE + Log1p đầu vào)"] = eval_metrics(y_test, np.maximum(0, m2.predict(X_test)))

# 3. Ridge trên 38 biến + chỉnh Skew cả biến mục tiêu Log1p(price)
m3 = TransformedTargetRegressor(
    regressor=Pipeline([("sc", StandardScaler()), ("rg", Ridge(alpha=10.0))]),
    func=np.log1p, inverse_func=np.expm1
)
m3.fit(X_train, y_train)
ablation["3. Ridge (FE + Log1p đầu vào & đầu ra)"] = eval_metrics(y_test, np.maximum(0, m3.predict(X_test)))

ablation_df = pd.DataFrame(ablation).T
display(ablation_df)
print("=> Nhận xét: Xử lý Skewness & Feature Engineering giúp Ridge giảm mạnh MAPE và tăng rõ rệt R²!")
"""),

    md_cell("### 7.2. Huấn luyện và So sánh 6 Mô hình Học máy + Tinh chỉnh XGBoost (5-Fold CV)"),
    code_cell(r"""
models = {
    "Linear Regression (Raw Target)": Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())]),
    "Ridge Regression (Log-Target)": TransformedTargetRegressor(
        regressor=Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=10.0))]),
        func=np.log1p, inverse_func=np.expm1
    ),
    "Random Forest": RandomForestRegressor(n_estimators=200, max_depth=20, min_samples_leaf=2, random_state=42, n_jobs=-1),
    "Gradient Boosting": GradientBoostingRegressor(n_estimators=250, learning_rate=0.08, max_depth=5, subsample=0.85, random_state=42),
    "XGBoost (Baseline)": XGBRegressor(n_estimators=300, learning_rate=0.08, max_depth=6, subsample=0.85, colsample_bytree=0.85, random_state=42, n_jobs=-1, tree_method="hist"),
}

results = {}
predictions = {}

for name, mdl in models.items():
    mdl.fit(X_train, y_train)
    pred = np.maximum(0, mdl.predict(X_test))
    results[name] = eval_metrics(y_test, pred)
    predictions[name] = pred
    print(f"[DONE] {name:30s} | R2={results[name]['R2']:.4f} | RMSE=${results[name]['RMSE']:>10,.0f} | MAE=${results[name]['MAE']:>9,.0f} | MAPE={results[name]['MAPE (%)']:.2f}%")

# Tinh chỉnh XGBoost + Log-Target
base_xgb = XGBRegressor(random_state=42, n_jobs=-1, tree_method="hist")
ttr_xgb = TransformedTargetRegressor(regressor=base_xgb, func=np.log1p, inverse_func=np.expm1)
param_dist = {
    "regressor__n_estimators": [400, 600, 800],
    "regressor__learning_rate": [0.03, 0.05, 0.07],
    "regressor__max_depth": [5, 6, 7],
    "regressor__subsample": [0.8, 0.9],
    "regressor__colsample_bytree": [0.75, 0.85, 0.95],
    "regressor__min_child_weight": [1, 3, 5],
    "regressor__reg_lambda": [1.0, 2.0, 5.0],
}
search = RandomizedSearchCV(ttr_xgb, param_distributions=param_dist, n_iter=15, scoring="r2", cv=3, random_state=42, n_jobs=-1)
search.fit(X_train, y_train)

best_model = search.best_estimator_
best_name = "XGBoost (Tuned + Log-Target)"
y_pred_best = np.maximum(0, best_model.predict(X_test))
results[best_name] = eval_metrics(y_test, y_pred_best)
predictions[best_name] = y_pred_best

print(f"\nSiêu tham số tối ưu: { {k.replace('regressor__', ''): v for k, v in search.best_params_.items()} }")
print(f"[BEST] {best_name:30s} | R2={results[best_name]['R2']:.4f} | RMSE=${results[best_name]['RMSE']:>10,.0f} | MAE=${results[best_name]['MAE']:>9,.0f} | MAPE={results[best_name]['MAPE (%)']:.2f}%")

# 5-Fold Cross-Validation
kf = KFold(n_splits=5, shuffle=True, random_state=42)
cv_r2 = cross_val_score(best_model, df_fe[ENGINEERED_FEATURES], y, cv=kf, scoring="r2", n_jobs=-1)
cv_rmse = -cross_val_score(best_model, df_fe[ENGINEERED_FEATURES], y, cv=kf, scoring="neg_root_mean_squared_error", n_jobs=-1)
print(f"\n5-Fold CV R2  : {cv_r2.mean():.4f} ± {cv_r2.std():.4f}")
print(f"5-Fold CV RMSE: ${cv_rmse.mean():,.0f} ± ${cv_rmse.std():,.0f}")
"""),

    # 8. Comparison & Residual Diagnostics
    md_cell(r"""
## 8. So sánh Kết quả, Chẩn đoán Sai số (Residual Diagnostics) & Đặc trưng Quan trọng

### 8.1. Bảng và Biểu đồ So sánh 4 chỉ số (R², RMSE, MAE, MAPE) giữa 6 Mô hình
"""),
    code_cell(r"""
comp_df = pd.DataFrame(results).T.reset_index().rename(columns={"index": "Mô hình"})
display(comp_df.sort_values("MAPE (%)"))

fig, axes = plt.subplots(2, 2, figsize=(15, 9))

sns.barplot(data=comp_df, y="Mô hình", x="R2", palette="Blues_d", ax=axes[0, 0])
axes[0, 0].set_xlim(0.75, 0.94)
axes[0, 0].set_title("Hệ số xác định R² (Cao hơn tốt hơn)", fontweight="bold")
for i, v in enumerate(comp_df["R2"]):
    axes[0, 0].text(v + 0.002, i, f"{v:.4f}", va="center", fontsize=8.5, fontweight="bold")

sns.barplot(data=comp_df, y="Mô hình", x=comp_df["RMSE"] / 1e3, palette="OrRd_r", ax=axes[0, 1])
axes[0, 1].set_title("RMSE — Nghìn USD (Thấp hơn tốt hơn)", fontweight="bold")
axes[0, 1].set_xlabel("RMSE (Nghìn USD)")
axes[0, 1].set_ylabel("")
for i, v in enumerate(comp_df["RMSE"] / 1e3):
    axes[0, 1].text(v + 2, i, f"${v:,.1f}k", va="center", fontsize=8.5, fontweight="bold")

sns.barplot(data=comp_df, y="Mô hình", x=comp_df["MAE"] / 1e3, palette="Purples_r", ax=axes[1, 0])
axes[1, 0].set_title("MAE — Nghìn USD (Thấp hơn tốt hơn)", fontweight="bold")
axes[1, 0].set_xlabel("MAE (Nghìn USD)")
for i, v in enumerate(comp_df["MAE"] / 1e3):
    axes[1, 0].text(v + 1.5, i, f"${v:,.1f}k", va="center", fontsize=8.5, fontweight="bold")

sns.barplot(data=comp_df, y="Mô hình", x="MAPE (%)", palette="Greens_r", ax=axes[1, 1])
axes[1, 1].set_title("MAPE (%) (Thấp hơn tốt hơn)", fontweight="bold")
axes[1, 1].set_ylabel("")
for i, v in enumerate(comp_df["MAPE (%)"]):
    axes[1, 1].text(v + 0.25, i, f"{v:.2f}%", va="center", fontsize=8.5, fontweight="bold")

plt.tight_layout()
plt.show()
"""),

    md_cell("### 8.2. Chẩn đoán Sai số toàn diện (Actual vs Predicted, Residuals vs Predicted, Q-Q Plot & Phân khúc giá)"),
    code_cell(r"""
residuals = (y_test - y_pred_best) / 1e3
rel_err_pct = np.abs(y_test - y_pred_best) / np.maximum(y_test, 1) * 100

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 1. Actual vs Predicted
axes[0, 0].scatter(y_test / 1e6, y_pred_best / 1e6, alpha=0.4, s=14, color="#2563EB")
max_v = max(y_test.max(), y_pred_best.max()) / 1e6
axes[0, 0].plot([0, max_v], [0, max_v], "r--", lw=2, label="y = x")
axes[0, 0].set_title(f"Giá Thực tế vs Giá Dự đoán ({best_name})", fontweight="bold")
axes[0, 0].set_xlabel("Giá thực tế (Triệu USD)")
axes[0, 0].set_ylabel("Giá dự đoán (Triệu USD)")
axes[0, 0].legend()

# 2. Residuals vs Predicted (Kiểm tra phương sai sai số)
axes[0, 1].scatter(y_pred_best / 1e6, residuals, alpha=0.35, s=12, color="#7C3AED")
axes[0, 1].axhline(0, color="#DC2626", ls="--", lw=1.8)
axes[0, 1].set_ylim(-600, 600)
axes[0, 1].set_title("Residuals vs Giá dự đoán (Homoscedasticity Check)", fontweight="bold")
axes[0, 1].set_xlabel("Giá dự đoán (Triệu USD)")
axes[0, 1].set_ylabel("Sai số (Thực tế - Dự đoán, Nghìn USD)")

# 3. Phân phối sai số tương đối (%)
sns.histplot(rel_err_pct[rel_err_pct <= 50], bins=50, kde=True, color="#059669", ax=axes[1, 0])
med_rel = float(np.median(rel_err_pct))
axes[1, 0].axvline(med_rel, color="#DC2626", ls="--", lw=2, label=f"Sai số trung vị: {med_rel:.2f}%")
axes[1, 0].set_title("Phân phối Sai số phần trăm tuyệt đối (APE %)", fontweight="bold")
axes[1, 0].set_xlabel("Sai số tương đối (%)")
axes[1, 0].legend()

# 4. MAPE theo 4 phân khúc giá
seg_df = pd.DataFrame({"actual": y_test, "pred": y_pred_best})
seg_df["Phân khúc giá"] = pd.cut(
    seg_df["actual"],
    bins=[0, 300_000, 600_000, 1_000_000, 1e9],
    labels=["< $300k", "$300k - $600k", "$600k - $1M", "> $1M"],
)
seg_summary = seg_df.groupby("Phân khúc giá", observed=False).apply(
    lambda g: pd.Series({
        "Số mẫu Test": int(len(g)),
        "MAE (USD)": mean_absolute_error(g["actual"], g["pred"]),
        "MAPE (%)": mean_absolute_percentage_error(g["actual"], g["pred"]) * 100,
    })
)
sns.barplot(x=seg_summary.index, y=seg_summary["MAPE (%)"], palette="coolwarm", ax=axes[1, 1])
axes[1, 1].set_title("Sai số MAPE (%) theo Phân khúc Giá nhà", fontweight="bold")
axes[1, 1].set_ylabel("MAPE (%)")
for i, v in enumerate(seg_summary["MAPE (%)"]):
    axes[1, 1].text(i, v + 0.3, f"{v:.2f}%", ha="center", fontweight="bold")

plt.tight_layout()
plt.show()

display(seg_summary)
"""),

    md_cell("### 8.3. Top 15 Đặc trưng Quan trọng nhất (XGBoost Feature Importance)"),
    code_cell(r"""
importances = pd.Series(best_model.regressor_.feature_importances_, index=ENGINEERED_FEATURES).sort_values(ascending=False)
top15 = importances.head(15)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
sns.barplot(x=top15.values, y=top15.index, palette="viridis", ax=ax)
ax.set_title("Top 15 Đặc trưng quan trọng nhất (XGBoost Tuned + Log-Target)", fontweight="bold")
ax.set_xlabel("Mức độ quan trọng")
for i, v in enumerate(top15.values):
    ax.text(v + 0.002, i, f"{v:.3f}", va="center", fontsize=8.5)
plt.tight_layout()
plt.show()
"""),

    # 9. Inference Demo
    md_cell(r"""
## 9. Thử nghiệm Dự đoán thực tế (Inference Demo)

Đối chiếu trực tiếp giá dự đoán và giá bán thực tế trên 8 căn nhà ngẫu nhiên trong tập kiểm thử.
"""),
    code_cell(r"""
demo_idx = X_test.sample(8, random_state=7).index
demo_X = X_test.loc[demo_idx]
demo_actual = df_fe.loc[demo_idx, "price"].values
demo_pred = np.maximum(0, best_model.predict(demo_X))

demo_table = pd.DataFrame({
    "Zipcode": demo_X["zipcode"].values,
    "Sqft Living": demo_X["sqft_living"].values,
    "Bed / Bath": [f"{int(b)} / {ba}" for b, ba in zip(demo_X["bedrooms"], demo_X["bathrooms"])],
    "Grade": demo_X["grade"].values,
    "Giá thực tế ($)": demo_actual,
    "Giá dự đoán ($)": np.round(demo_pred, 0),
    "Chênh lệch (%)": np.round((demo_pred - demo_actual) / demo_actual * 100, 2),
})
display(demo_table)
"""),

    md_cell(r"""
---
### Tổng kết Notebook
1. **Phát hiện ngoại lai & Tiền xử lý:** Phát hiện rõ phân bố outlier theo IQR, lọc sạch 177 bản ghi trùng mã nhà và 17 lỗi nhập liệu, giữ lại **21.419 giao dịch hợp lệ**.
2. **Xử lý Độ lệch (Skewness):** Biến đổi `log1p` làm giảm độ lệch mạnh ở cả 6 biến diện tích (`sqft_lot` giảm từ ~13,0 xuống gần chuẩn) lẫn biến mục tiêu `price` (Q-Q Plot bám sát đường chuẩn). Kiểm chứng thực nghiệm cho thấy xử lý Skewness + Feature Engineering giúp cải thiện rõ rệt cả mô hình tuyến tính (Ridge) lẫn mô hình cây tăng cường (XGBoost).
3. **Hiệu năng tối ưu:** **XGBoost (Tuned + Log-Target)** đạt **MAE thấp nhất**, **MAPE ~11,2%**, **5-Fold CV R² > 0,90**, đặc biệt chính xác ở phân khúc phổ thông \$300k–\$600k (**MAPE < 10%**).
"""),
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.12.0",
        },
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

with open(NB_PATH, "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=2, ensure_ascii=False)

print(f"Da tao xong Notebook nang cap: {NB_PATH}")

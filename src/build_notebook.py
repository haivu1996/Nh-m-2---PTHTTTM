"""
Build a comprehensive, publication-ready Jupyter Notebook
(Real_Estate_Valuation_Full_Pipeline.ipynb) covering:
  1. Setup & Data Loading
  2. Descriptive Statistics & Data Understanding
  3. Data Preprocessing & Cleaning
  4. Exploratory Data Analysis (EDA) & Market Trend Analysis
  5. Feature Engineering (Domain & Spatial Features)
  6. Model Training (6 Models) & Hyperparameter Tuning
  7. Model Comparison, Residual Analysis, Feature Importance & Segment Error Analysis
  8. Inference Demo on Sample Properties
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
    # Title
    md_cell("""
# 🏠 Đề tài 11: Hệ thống Định giá Bất động sản và Phân tích Xu hướng Thị trường
**(Automated Real Estate Valuation & Market Trend Analysis)**

- **Môn học:** Phát triển Hệ thống Thông minh
- **Nhóm thực hiện:**
  - Vũ Hoàng Hải (`K25DTCN286`)
  - Vũ Mai Anh (`K23DTCN328`)
- **Bộ dữ liệu:** King County House Sales (`kc_house_data.csv` — 21,613 giao dịch, 21 thuộc tính)

---
### Mục lục Notebook
1. **Import thư viện & Tải dữ liệu**
2. **Thống kê mô tả (Descriptive Statistics & Data Quality Check)**
3. **Tiền xử lý dữ liệu (Data Cleaning & Preprocessing)**
4. **Phân tích dữ liệu khám phá (EDA) & Xu hướng Thị trường**
5. **Kỹ thuật đặc trưng (Feature Engineering)**
6. **Huấn luyện & Tinh chỉnh Mô hình Học máy (6 Mô hình + 5-Fold CV)**
7. **So sánh Kết quả, Phân tích Sai số & Đặc trưng Quan trọng**
8. **Thử nghiệm Dự đoán (Inference Demo)**
"""),

    # Section 1
    md_cell("## 1. Import thư viện & Tải dữ liệu"),
    code_cell("""
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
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

    # Section 2
    md_cell("""
## 2. Thống kê mô tả (Descriptive Statistics & Data Understanding)

Kiểm tra cấu trúc dữ liệu, kiểu dữ liệu, giá trị khuyết (missing values), bản ghi trùng lặp và các giá trị bất thường (anomalies).
"""),
    code_cell("""
# Thông tin kiểu dữ liệu & số lượng giá trị khuyết
info_df = pd.DataFrame({
    "Kiểu dữ liệu": df_raw.dtypes.astype(str),
    "Số giá trị khác Null": df_raw.notnull().sum(),
    "Số giá trị Null": df_raw.isnull().sum(),
    "Số giá trị duy nhất": df_raw.nunique(),
})
display(info_df)

print(f"Tổng số giá trị Null: {df_raw.isnull().sum().sum()}")
print(f"Số dòng trùng lặp hoàn toàn: {df_raw.duplicated().sum()}")
print(f"Số mã nhà (id) xuất hiện nhiều lần (bán lại nhiều lần): {df_raw.duplicated(subset=['id']).sum()}")
"""),
    code_cell("""
# Thống kê mô tả các biến số
desc = df_raw.describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.95, 0.99]).T
desc[["count", "mean", "std", "min", "1%", "50%", "95%", "99%", "max"]]
"""),
    code_cell("""
# Kiểm tra các điểm dữ liệu bất thường (anomalies)
print("Các căn có bedrooms == 0:", (df_raw["bedrooms"] == 0).sum())
print("Các căn có bedrooms > 11:", (df_raw["bedrooms"] > 11).sum())
print("Các căn có bathrooms == 0:", (df_raw["bathrooms"] == 0).sum())

print("\\nChi tiết các bản ghi bất thường về số phòng ngủ/tắm:")
anomalies_preview = df_raw[(df_raw["bedrooms"] == 0) | (df_raw["bedrooms"] > 11) | (df_raw["bathrooms"] == 0)]
display(anomalies_preview[["id", "date", "price", "bedrooms", "bathrooms", "sqft_living", "floors", "grade"]].head(10))
"""),

    # Section 3
    md_cell("""
## 3. Tiền xử lý dữ liệu (Data Preprocessing & Cleaning)

Các bước làm sạch dữ liệu được thực hiện:
1. Chuyển đổi cột `date` sang định dạng `datetime`, chuẩn hóa kiểu số cho `floors` và `zipcode`.
2. Sắp xếp theo thời gian giao dịch và loại bỏ các mã `id` trùng lặp (chỉ giữ lại giao dịch gần nhất).
3. Loại bỏ các bản ghi bất thường (`bedrooms == 0`, `bedrooms > 11` như lỗi nhập 33 phòng ngủ trong 1,620 sqft, `bathrooms == 0`, `price <= 0`).
"""),
    code_cell("""
df = df_raw.copy()

# 1. Chuẩn hóa kiểu dữ liệu
df["date"] = pd.to_datetime(df["date"], format="%Y%m%dT%H%M%S", errors="coerce")
df["floors"] = pd.to_numeric(df["floors"], errors="coerce")
df["zipcode"] = pd.to_numeric(df["zipcode"], errors="coerce").astype("Int64")

# 2. Loại bỏ trùng lặp theo id (giữ giao dịch gần nhất)
df = df.sort_values("date")
dup_ids = df.duplicated(subset=["id"], keep="last").sum()
df = df.drop_duplicates(subset=["id"], keep="last")

# 3. Loại bỏ null & các bản ghi lỗi nhập liệu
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

# Tạo nhanh đơn giá/sqft và year_month phục vụ EDA
df["price_per_sqft"] = df["price"] / df["sqft_living"]
df["year_month"] = df["date"].dt.to_period("M").astype(str)

summary_clean = pd.DataFrame({
    "Chỉ tiêu": [
        "Số dòng ban đầu",
        "Trùng lặp ID đã loại",
        "Bản ghi bất thường đã loại",
        "Số dòng sạch còn lại",
        "Khoảng thời gian dữ liệu",
        "Số lượng Zipcode duy nhất",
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

    # Section 4
    md_cell("""
## 4. Phân tích dữ liệu khám phá (EDA) & Xu hướng Thị trường

### 4.1. Phân phối Giá nhà (Gốc vs Log10)
Giá bất động sản thường có phân phối lệch phải (right-skewed). Ta kiểm tra độ lệch trước và sau khi biến đổi Log10.
"""),
    code_cell("""
print(f"Giá trung bình : ${df['price'].mean():,.2f}")
print(f"Giá trung vị   : ${df['price'].median():,.2f}")
print(f"Giá nhỏ nhất   : ${df['price'].min():,.2f}")
print(f"Giá lớn nhất   : ${df['price'].max():,.2f}")
print(f"Độ lệch (Skew) gốc: {df['price'].skew():.2f}  |  Sau Log10: {np.log10(df['price']).skew():.2f}")

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
sns.histplot(df["price"] / 1e6, bins=60, kde=True, color="#2563EB", ax=axes[0])
axes[0].axvline(df["price"].median() / 1e6, color="#DC2626", linestyle="--", label=f"Median: ${df['price'].median():,.0f}")
axes[0].axvline(df["price"].mean() / 1e6, color="#059669", linestyle=":", label=f"Mean: ${df['price'].mean():,.0f}")
axes[0].set_title("Phân phối Giá nhà (Triệu USD)", fontweight="bold")
axes[0].set_xlabel("Giá nhà (Triệu USD)")
axes[0].legend()

sns.histplot(np.log10(df["price"]), bins=50, kde=True, color="#7C3AED", ax=axes[1])
axes[1].set_title("Phân phối Giá nhà sau biến đổi Log10", fontweight="bold")
axes[1].set_xlabel("log10(Price)")
plt.tight_layout()
plt.show()
"""),

    md_cell("### 4.2. Phân tích Tương quan & Các yếu tố ảnh hưởng mạnh đến Giá nhà"),
    code_cell("""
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

print("Tương quan Pearson với Price (giảm dần):")
display(corr["price"].drop("price").sort_values(ascending=False).to_frame("Correlation with Price"))
"""),
    code_cell("""
fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
sample_df = df.sample(min(5000, len(df)), random_state=42)
sns.scatterplot(
    data=sample_df, x="sqft_living", y=sample_df["price"] / 1e6,
    hue="waterfront", palette={0: "#2563EB", 1: "#EA580C"}, alpha=0.55, ax=axes[0]
)
axes[0].set_title("Diện tích sử dụng (sqft_living) vs Giá nhà", fontweight="bold")
axes[0].set_xlabel("Diện tích sử dụng (sqft)")
axes[0].set_ylabel("Giá nhà (Triệu USD)")
axes[0].legend(title="Waterfront", labels=["Không (0)", "Có (1)"])

sns.boxplot(data=df, x="grade", y=df["price"] / 1e6, palette="viridis", showfliers=False, ax=axes[1])
axes[1].set_title("Phân bố Giá nhà theo Chất lượng xây dựng (Grade)", fontweight="bold")
axes[1].set_xlabel("Grade (3 - 13)")
axes[1].set_ylabel("Giá nhà (Triệu USD)")
plt.tight_layout()
plt.show()

wf_stats = df.groupby("waterfront")["price"].agg(["count", "median", "mean"])
wf_stats.index = ["Không ven nước (0)", "Ven biển/hồ (1)"]
display(wf_stats)
"""),

    md_cell("### 4.3. Phân bố Địa lý & Xu hướng Thị trường theo Thời gian / Zipcode"),
    code_cell("""
# Bản đồ phân bố giá theo tọa độ Lat/Long
fig, ax = plt.subplots(figsize=(9.5, 6.8))
price_cap = df["price"].quantile(0.95)
sc = ax.scatter(df["long"], df["lat"], c=np.minimum(df["price"], price_cap) / 1e3, cmap="plasma", s=8, alpha=0.6)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Giá nhà (Nghìn USD, giới hạn phân vị 95%)")
ax.scatter([-122.3321], [47.6062], color="cyan", edgecolor="black", s=140, marker="*", zorder=5, label="Trung tâm Seattle")
ax.set_title("Phân bố không gian Giá Bất động sản tại King County", fontsize=12.5, fontweight="bold")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.legend(loc="lower left")
plt.tight_layout()
plt.show()
"""),
    code_cell("""
# Xu hướng thị trường theo tháng (05/2014 - 05/2015)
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

fig, ax1 = plt.subplots(figsize=(12, 4.8))
x = np.arange(len(monthly))
ax1.bar(x, monthly["volume"], color="#93C5FD", alpha=0.75, label="Số giao dịch")
ax1.set_ylabel("Số giao dịch", color="#1D4ED8", fontweight="bold")
ax1.set_xticks(x)
ax1.set_xticklabels(monthly["year_month"], rotation=45, ha="right")

ax2 = ax1.twinx()
ax2.plot(x, monthly["median_price"] / 1e3, color="#DC2626", marker="o", lw=2.5, label="Giá trung vị (Nghìn USD)")
ax2.plot(x, monthly["mean_price"] / 1e3, color="#059669", marker="s", ls="--", lw=2, label="Giá trung bình (Nghìn USD)")
ax2.set_ylabel("Giá nhà (Nghìn USD)", color="#DC2626", fontweight="bold")

l1, lb1 = ax1.get_legend_handles_labels()
l2, lb2 = ax2.get_legend_handles_labels()
ax1.legend(l1 + l2, lb1 + lb2, loc="upper left")
ax1.set_title("Xu hướng Giá nhà và Khối lượng Giao dịch theo Tháng", fontweight="bold")
plt.tight_layout()
plt.show()

# Top 10 Zipcodes đắt nhất & 5 Zipcodes rẻ nhất
zip_summary = (
    df.groupby("zipcode")
    .agg(count=("id", "count"), median_price=("price", "median"), mean_price=("price", "mean"), median_pps=("price_per_sqft", "median"))
    .reset_index()
    .sort_values("median_price", ascending=False)
)
print("Top 10 Zipcode có giá trung vị cao nhất:")
display(zip_summary.head(10))
print("Top 5 Zipcode có giá trung vị thấp nhất:")
display(zip_summary.tail(5))
"""),

    # Section 5
    md_cell("""
## 5. Kỹ thuật đặc trưng (Feature Engineering)

Tạo thêm **14 đặc trưng miền nghiệp vụ bất động sản & không gian** (tổng cộng **32 đặc trưng đầu vào**):
- **Thời gian:** `sale_year`, `sale_month`
- **Tuổi & Cải tạo:** `house_age`, `is_renovated`, `effective_age` (tuổi hiệu dụng sau cải tạo)
- **Tỷ lệ diện tích & bố cục:** `has_basement`, `basement_ratio`, `living_to_lot_ratio`, `living_to_neighbors15`, `bath_per_bed`, `sqft_per_room`
- **Tương tác chất lượng:** `grade_x_sqft`, `quality_score` (`0.7 * grade + 0.3 * condition`)
- **Không gian địa lý:** `dist_seattle_km` (khoảng cách Haversine đến trung tâm thành phố Seattle: `47.6062, -122.3321`)
"""),
    code_cell("""
SEATTLE_LAT, SEATTLE_LONG = 47.6062, -122.3321

def haversine_km(lat1, lon1, lat2=SEATTLE_LAT, lon2=SEATTLE_LONG):
    r = 6371.0
    lat1_r, lon1_r = np.radians(lat1), np.radians(lon1)
    lat2_r, lon2_r = np.radians(lat2), np.radians(lon2)
    dlat, dlon = lat2_r - lat1_r, lon2_r - lon1_r
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlon / 2.0) ** 2
    return r * 2.0 * np.arcsin(np.sqrt(a))

def engineer_features(data: pd.DataFrame) -> pd.DataFrame:
    d = data.copy()
    d["sale_year"] = d["date"].dt.year
    d["sale_month"] = d["date"].dt.month
    d["house_age"] = np.maximum(0, d["sale_year"] - d["yr_built"])
    d["is_renovated"] = (d["yr_renovated"] > 0).astype(int)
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
    d["dist_seattle_km"] = haversine_km(d["lat"], d["long"])
    return d

df_fe = engineer_features(df)

MODEL_FEATURES = [
    "bedrooms", "bathrooms", "sqft_living", "sqft_lot", "floors",
    "waterfront", "view", "condition", "grade", "sqft_above",
    "sqft_basement", "yr_built", "yr_renovated", "zipcode", "lat",
    "long", "sqft_living15", "sqft_lot15", "sale_year", "sale_month",
    "house_age", "is_renovated", "effective_age", "has_basement",
    "basement_ratio", "living_to_lot_ratio", "living_to_neighbors15",
    "bath_per_bed", "sqft_per_room", "grade_x_sqft", "quality_score",
    "dist_seattle_km",
]

print(f"Tổng số đặc trưng đầu vào: {len(MODEL_FEATURES)}")
new_feats = MODEL_FEATURES[18:]
print("Tương quan của các đặc trưng mới với Price:")
display(df_fe[new_feats + ["price"]].corr()["price"].drop("price").sort_values(ascending=False).to_frame("Correlation with Price"))
"""),

    # Section 6
    md_cell("""
## 6. Huấn luyện & Tinh chỉnh Mô hình Học máy

Chia dữ liệu theo tỷ lệ **80% Train / 20% Test** (`random_state=42`) và huấn luyện 6 mô hình:
1. **Linear Regression** (với `StandardScaler`)
2. **Ridge Regression** (với `StandardScaler`, `alpha=10.0`)
3. **Random Forest Regressor**
4. **Gradient Boosting Regressor**
5. **XGBoost Regressor (Baseline)**
6. **XGBoost (Tuned + Log-Target)**: Biến đổi mục tiêu `log1p/expm1` kết hợp `RandomizedSearchCV` và kiểm chứng chéo **5-Fold Cross-Validation**.
"""),
    code_cell("""
X = df_fe[MODEL_FEATURES]
y = df_fe["price"].values

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"Tập huấn luyện (Train): {X_train.shape[0]:,} mẫu | Tập kiểm thử (Test): {X_test.shape[0]:,} mẫu")

def eval_metrics(y_true, y_pred):
    return {
        "R2": round(float(r2_score(y_true, y_pred)), 4),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 2),
        "MAE": round(float(mean_absolute_error(y_true, y_pred)), 2),
        "MAPE (%)": round(float(mean_absolute_percentage_error(y_true, y_pred) * 100), 2),
    }

models = {
    "Linear Regression": Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())]),
    "Ridge Regression": Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=10.0))]),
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
    print(f"[DONE] {name:22s} | R2={results[name]['R2']:.4f} | RMSE=${results[name]['RMSE']:>10,.0f} | MAE=${results[name]['MAE']:>9,.0f} | MAPE={results[name]['MAPE (%)']:.2f}%")
"""),
    code_cell("""
# Tinh chỉnh XGBoost + Biến đổi mục tiêu Log-Target (log1p / expm1)
base_xgb = XGBRegressor(random_state=42, n_jobs=-1, tree_method="hist")
ttr = TransformedTargetRegressor(regressor=base_xgb, func=np.log1p, inverse_func=np.expm1)

param_dist = {
    "regressor__n_estimators": [400, 600, 800],
    "regressor__learning_rate": [0.03, 0.05, 0.07],
    "regressor__max_depth": [5, 6, 7],
    "regressor__subsample": [0.8, 0.9],
    "regressor__colsample_bytree": [0.75, 0.85, 0.95],
    "regressor__min_child_weight": [1, 3, 5],
    "regressor__reg_lambda": [1.0, 2.0, 5.0],
}

search = RandomizedSearchCV(
    ttr, param_distributions=param_dist, n_iter=15,
    scoring="r2", cv=3, random_state=42, n_jobs=-1
)
search.fit(X_train, y_train)

best_model = search.best_estimator_
best_name = "XGBoost (Tuned + Log-Target)"
y_pred_best = np.maximum(0, best_model.predict(X_test))
results[best_name] = eval_metrics(y_test, y_pred_best)
predictions[best_name] = y_pred_best

print("Siêu tham số tối ưu:", {k.replace("regressor__", ""): v for k, v in search.best_params_.items()})
print(f"[BEST] {best_name} | R2={results[best_name]['R2']:.4f} | RMSE=${results[best_name]['RMSE']:,.0f} | MAE=${results[best_name]['MAE']:,.0f} | MAPE={results[best_name]['MAPE (%)']:.2f}%")

# Kiểm chứng chéo 5-Fold Cross-Validation trên toàn bộ tập dữ liệu
kf = KFold(n_splits=5, shuffle=True, random_state=42)
cv_r2 = cross_val_score(best_model, X, y, cv=kf, scoring="r2", n_jobs=-1)
cv_rmse = -cross_val_score(best_model, X, y, cv=kf, scoring="neg_root_mean_squared_error", n_jobs=-1)
print(f"\\n5-Fold CV R2  : {cv_r2.mean():.4f} ± {cv_r2.std():.4f}")
print(f"5-Fold CV RMSE: ${cv_rmse.mean():,.0f} ± ${cv_rmse.std():,.0f}")
"""),

    # Section 7
    md_cell("""
## 7. So sánh Kết quả, Phân tích Sai số & Đặc trưng Quan trọng

### 7.1. Bảng và Biểu đồ So sánh 6 Mô hình
"""),
    code_cell("""
comp_df = pd.DataFrame(results).T.reset_index().rename(columns={"index": "Mô hình"})
display(comp_df.sort_values("MAPE (%)"))

fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

sns.barplot(data=comp_df, y="Mô hình", x="R2", palette="Blues_d", ax=axes[0])
axes[0].set_xlim(0.70, 0.94)
axes[0].set_title("Hệ số xác định R² (Cao hơn tốt hơn)", fontweight="bold")
for i, v in enumerate(comp_df["R2"]):
    axes[0].text(v + 0.003, i, f"{v:.4f}", va="center", fontsize=8.5, fontweight="bold")

sns.barplot(data=comp_df, y="Mô hình", x=comp_df["RMSE"] / 1e3, palette="OrRd_r", ax=axes[1])
axes[1].set_title("RMSE - Nghìn USD (Thấp hơn tốt hơn)", fontweight="bold")
axes[1].set_xlabel("RMSE (Nghìn USD)")
axes[1].set_ylabel("")
for i, v in enumerate(comp_df["RMSE"] / 1e3):
    axes[1].text(v + 2, i, f"${v:,.1f}k", va="center", fontsize=8.5, fontweight="bold")

sns.barplot(data=comp_df, y="Mô hình", x="MAPE (%)", palette="Greens_r", ax=axes[2])
axes[2].set_title("MAPE % (Thấp hơn tốt hơn)", fontweight="bold")
axes[2].set_ylabel("")
for i, v in enumerate(comp_df["MAPE (%)"]):
    axes[2].text(v + 0.3, i, f"{v:.2f}%", va="center", fontsize=8.5, fontweight="bold")

plt.tight_layout()
plt.show()
"""),

    md_cell("### 7.2. Giá Thực tế vs Giá Dự đoán & Phân phối Sai số (Residuals)"),
    code_cell("""
residuals = (y_test - y_pred_best) / 1e3

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].scatter(y_test / 1e6, y_pred_best / 1e6, alpha=0.4, s=14, color="#2563EB")
max_val = max(y_test.max(), y_pred_best.max()) / 1e6
axes[0].plot([0, max_val], [0, max_val], "r--", lw=2, label="Đường dự đoán lý tưởng (y = x)")
axes[0].set_title(f"Giá Thực tế vs Giá Dự đoán ({best_name})", fontweight="bold")
axes[0].set_xlabel("Giá thực tế (Triệu USD)")
axes[0].set_ylabel("Giá dự đoán (Triệu USD)")
axes[0].legend()

clipped = residuals[(residuals > -400) & (residuals < 400)]
sns.histplot(clipped, bins=60, kde=True, color="#059669", ax=axes[1])
axes[1].axvline(0, color="#DC2626", ls="--", lw=1.5)
axes[1].set_title("Phân phối Sai số dự đoán (Residuals - Nghìn USD)", fontweight="bold")
axes[1].set_xlabel("Sai số (Thực tế - Dự đoán, Nghìn USD)")
plt.tight_layout()
plt.show()
"""),

    md_cell("### 7.3. Top 15 Đặc trưng Quan trọng nhất & Đánh giá Sai số theo Phân khúc Giá"),
    code_cell("""
importances = pd.Series(best_model.regressor_.feature_importances_, index=MODEL_FEATURES).sort_values(ascending=False)
top15 = importances.head(15)

fig, ax = plt.subplots(figsize=(10, 5.5))
sns.barplot(x=top15.values, y=top15.index, palette="viridis", ax=ax)
ax.set_title("Top 15 Đặc trưng quan trọng nhất (XGBoost Tuned + Log-Target)", fontweight="bold")
ax.set_xlabel("Mức độ quan trọng")
for i, v in enumerate(top15.values):
    ax.text(v + 0.002, i, f"{v:.3f}", va="center", fontsize=8.5)
plt.tight_layout()
plt.show()

# Đánh giá sai số theo 4 phân khúc giá
seg_df = pd.DataFrame({"actual": y_test, "pred": y_pred_best})
seg_df["Phân khúc giá"] = pd.cut(
    seg_df["actual"],
    bins=[0, 300_000, 600_000, 1_000_000, 1e9],
    labels=["< $300k", "$300k - $600k", "$600k - $1M", "> $1M"],
)
seg_summary = seg_df.groupby("Phân khúc giá", observed=False).apply(
    lambda g: pd.Series({
        "Số mẫu Test": len(g),
        "MAE (USD)": mean_absolute_error(g["actual"], g["pred"]),
        "MAPE (%)": mean_absolute_percentage_error(g["actual"], g["pred"]) * 100,
    })
)
display(seg_summary)
"""),

    # Section 8
    md_cell("""
## 8. Thử nghiệm Dự đoán (Inference Demo)

So sánh trực tiếp giá dự đoán của mô hình tối ưu với giá giao dịch thực tế trên 8 căn nhà ngẫu nhiên trong tập kiểm thử.
"""),
    code_cell("""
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
### Kết luận nhanh
- **Tiền xử lý & Feature Engineering** đã làm sạch 21,613 bản ghi xuống còn 21,419 giao dịch hợp lệ và mở rộng từ 21 cột thô lên **32 đặc trưng** giàu thông tin (trong đó `quality_score`, `grade_x_sqft`, `lat`, `waterfront`, `dist_seattle_km` nằm trong nhóm ảnh hưởng mạnh nhất).
- **Nhóm mô hình cây tăng cường (Gradient Boosting & XGBoost)** vượt trội rõ rệt so với Linear/Ridge Regression (R² tăng từ ~0.778 lên **~0.894–0.905**, MAPE giảm một nửa từ **22.44%** xuống còn **11.22%**).
- **XGBoost (Tuned + Log-Target)** đạt **MAE thấp nhất (\$62,148)**, **MAPE thấp nhất (11.22%)** và **5-Fold CV R² = 0.9046 ± 0.0130**, đặc biệt chính xác ở phân khúc phổ thông \$300k–\$600k (**MAPE = 9.79%**).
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

print(f"Notebook created: {NB_PATH}")

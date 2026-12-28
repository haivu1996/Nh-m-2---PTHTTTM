"""
Complete EDA, Market Trend Analysis, Model Training, Hyperparameter Tuning,
and Evaluation pipeline for Automated Real Estate Valuation (Đề tài 11).
"""

import json
import argparse
import warnings
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from catboost import CatBoostRegressor
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, RandomizedSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from preprocessing import MODEL_FEATURES, clean_data, engineer_features, load_raw_data

warnings.filterwarnings("ignore")

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "kc_house_data.csv"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
MODELS_DIR = BASE_DIR / "models"


# Plot styling
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
plt.rcParams["axes.unicode_minus"] = False


def evaluate_predictions(y_true, y_pred) -> dict:
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mae = float(mean_absolute_error(y_true, y_pred))
    r2 = float(r2_score(y_true, y_pred))
    mape = float(mean_absolute_percentage_error(y_true, y_pred) * 100.0)
    return {
        "RMSE": round(rmse, 2),
        "MAE": round(mae, 2),
        "R2": round(r2, 4),
        "MAPE_pct": round(mape, 2),
    }


def generate_eda_charts(df: pd.DataFrame, models_dir: Path, charts_dir: Path) -> dict:
    """Generate high-resolution EDA & Market Trend charts and return key EDA stats."""
    eda_stats = {}

    # 1. Price Distribution (Raw vs Log10)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    sns.histplot(df["price"] / 1e6, bins=60, kde=True, ax=axes[0], color="#2563EB")
    axes[0].set_title("Phân phối Giá nhà (Triệu USD)", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Giá nhà (Triệu USD)")
    axes[0].set_ylabel("Số lượng giao dịch")
    axes[0].axvline(df["price"].median() / 1e6, color="#DC2626", linestyle="--", label=f"Trung vị: ${df['price'].median():,.0f}")
    axes[0].axvline(df["price"].mean() / 1e6, color="#059669", linestyle=":", label=f"Trung bình: ${df['price'].mean():,.0f}")
    axes[0].legend()

    sns.histplot(np.log10(df["price"]), bins=50, kde=True, ax=axes[1], color="#7C3AED")
    axes[1].set_title("Phân phối Giá nhà sau biến đổi Log10", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("log10(Giá nhà)")
    axes[1].set_ylabel("Số lượng giao dịch")
    plt.tight_layout()
    plt.savefig(charts_dir / "01_price_distribution.png", bbox_inches="tight")
    plt.close()

    # 2. Correlation Heatmap (Top numeric features)
    corr_cols = [
        "price", "sqft_living", "grade", "sqft_above", "sqft_living15",
        "bathrooms", "view", "sqft_basement", "bedrooms", "lat",
        "waterfront", "floors", "dist_seattle_km", "house_age"
    ]
    corr_mat = df[corr_cols].corr()
    fig, ax = plt.subplots(figsize=(11, 8.5))
    mask = np.triu(np.ones_like(corr_mat, dtype=bool))
    sns.heatmap(
        corr_mat, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
        center=0, linewidths=0.5, ax=ax, annot_kws={"size": 8.5}
    )
    ax.set_title("Ma trận tương quan (Correlation Heatmap) các đặc trưng chính", fontsize=13, fontweight="bold", pad=12)
    plt.tight_layout()
    plt.savefig(charts_dir / "02_correlation_heatmap.png", bbox_inches="tight")
    plt.close()

    top_corr = corr_mat["price"].drop("price").sort_values(ascending=False)
    eda_stats["top_correlations"] = {k: round(float(v), 4) for k, v in top_corr.items()}

    # 3. Key Feature Relationships (sqft_living & grade vs price)
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    sample_df = df.sample(min(5000, len(df)), random_state=42)
    sns.scatterplot(
        data=sample_df, x="sqft_living", y=sample_df["price"] / 1e6,
        hue="waterfront", palette={0: "#2563EB", 1: "#EA580C"}, alpha=0.55, ax=axes[0]
    )
    axes[0].set_title("Diện tích sử dụng (sqft_living) vs Giá nhà", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel("Diện tích sử dụng (sqft)")
    axes[0].set_ylabel("Giá nhà (Triệu USD)")
    axes[0].legend(title="Ven biển/hồ", labels=["Không (0)", "Có (1)"])

    sns.boxplot(data=df, x="grade", y=df["price"] / 1e6, palette="viridis", ax=axes[1], showfliers=False)
    axes[1].set_title("Phân bố Giá nhà theo Chất lượng xây dựng (Grade)", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("Thang điểm Grade (1 - 13)")
    axes[1].set_ylabel("Giá nhà (Triệu USD)")
    plt.tight_layout()
    plt.savefig(charts_dir / "03_key_features_vs_price.png", bbox_inches="tight")
    plt.close()

    # 4. Geographic Price Distribution (Lat/Long map)
    fig, ax = plt.subplots(figsize=(9.5, 7.2))
    price_cap = df["price"].quantile(0.95)
    sc = ax.scatter(
        df["long"], df["lat"],
        c=np.minimum(df["price"], price_cap) / 1e3,
        cmap="plasma", s=8, alpha=0.6
    )
    cbar = plt.colorbar(sc, ax=ax)
    cbar.set_label("Giá nhà (Nghìn USD, giới hạn phân vị 95%)")
    ax.scatter([-122.3321], [47.6062], color="cyan", edgecolor="black", s=120, marker="*", zorder=5, label="Trung tâm Seattle")
    ax.set_title("Phân bố không gian Giá Bất động sản tại King County", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Kinh độ (Longitude)")
    ax.set_ylabel("Vĩ độ (Latitude)")
    ax.legend(loc="lower left")
    plt.tight_layout()
    plt.savefig(charts_dir / "04_geographic_price_map.png", bbox_inches="tight")
    plt.close()

    # 5. Market Trend Analysis (Monthly Average/Median Price & Sales Volume)
    monthly = (
        df.groupby("year_month")
        .agg(
            median_price=("price", "median"),
            mean_price=("price", "mean"),
            avg_price_sqft=("price_per_sqft", "mean"),
            volume=("id", "count"),
        )
        .reset_index()
        .sort_values("year_month")
    )
    fig, ax1 = plt.subplots(figsize=(12, 5.2))
    x = np.arange(len(monthly))
    bars = ax1.bar(x, monthly["volume"], color="#93C5FD", alpha=0.7, label="Số lượng giao dịch")
    ax1.set_ylabel("Số lượng giao dịch", color="#1D4ED8", fontweight="bold")
    ax1.tick_params(axis="y", labelcolor="#1D4ED8")
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly["year_month"], rotation=45, ha="right")

    ax2 = ax1.twinx()
    ax2.plot(x, monthly["median_price"] / 1e3, color="#DC2626", marker="o", linewidth=2.5, label="Giá trung vị (Nghìn USD)")
    ax2.plot(x, monthly["mean_price"] / 1e3, color="#059669", marker="s", linestyle="--", linewidth=2, label="Giá trung bình (Nghìn USD)")
    ax2.set_ylabel("Giá nhà (Nghìn USD)", color="#DC2626", fontweight="bold")
    ax2.tick_params(axis="y", labelcolor="#DC2626")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    ax1.set_title("Xu hướng Thị trường theo Tháng (05/2014 - 05/2015): Giá & Khối lượng Giao dịch", fontsize=12.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(charts_dir / "05_market_trend_monthly.png", bbox_inches="tight")
    plt.close()

    # 6. Top 10 Zipcodes by Median Price
    zip_stats = (
        df.groupby("zipcode")
        .agg(
            median_price=("price", "median"),
            mean_price=("price", "mean"),
            median_price_sqft=("price_per_sqft", "median"),
            count=("id", "count"),
            lat=("lat", "mean"),
            long=("long", "mean"),
        )
        .reset_index()
    )
    top10_zip = zip_stats.sort_values("median_price", ascending=False).head(10)
    bot5_zip = zip_stats.sort_values("median_price", ascending=True).head(5)

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    sns.barplot(
        data=top10_zip,
        x=top10_zip["zipcode"].astype(str),
        y=top10_zip["median_price"] / 1e3,
        palette="rocket",
        ax=ax,
    )
    for i, v in enumerate(top10_zip["median_price"] / 1e3):
        ax.text(i, v + 25, f"${v:,.0f}k", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax.set_title("Top 10 Mã bưu chính (Zipcode) có Giá nhà Trung vị Cao nhất", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Zipcode")
    ax.set_ylabel("Giá trung vị (Nghìn USD)")
    plt.tight_layout()
    plt.savefig(charts_dir / "06_top_zipcodes.png", bbox_inches="tight")
    plt.close()

    # Collect stats
    eda_stats.update({
        "price_mean": round(float(df["price"].mean()), 2),
        "price_median": round(float(df["price"].median()), 2),
        "price_min": round(float(df["price"].min()), 2),
        "price_max": round(float(df["price"].max()), 2),
        "price_std": round(float(df["price"].std()), 2),
        "price_per_sqft_median": round(float(df["price_per_sqft"].median()), 2),
        "sqft_living_mean": round(float(df["sqft_living"].mean()), 1),
        "sqft_living_median": round(float(df["sqft_living"].median()), 1),
        "date_min": str(df["date"].min().date()),
        "date_max": str(df["date"].max().date()),
        "unique_zipcodes": int(df["zipcode"].nunique()),
        "waterfront_count": int(df["waterfront"].sum()),
        "waterfront_median_price": round(float(df[df["waterfront"] == 1]["price"].median()), 2),
        "non_waterfront_median_price": round(float(df[df["waterfront"] == 0]["price"].median()), 2),
        "monthly_trend": monthly.to_dict(orient="records"),
        "top_zipcodes": top10_zip[["zipcode", "median_price", "median_price_sqft", "count"]].to_dict(orient="records"),
        "bottom_zipcodes": bot5_zip[["zipcode", "median_price", "median_price_sqft", "count"]].to_dict(orient="records"),
    })

    # Save zipcode reference stats for the Streamlit app
    zip_stats.to_csv(models_dir / "zipcode_stats.csv", index=False)
    monthly.to_csv(models_dir / "monthly_trends.csv", index=False)

    return eda_stats


def train_and_evaluate_models(df: pd.DataFrame, models_dir: Path, charts_dir: Path) -> dict:
    """Compare regression models, tune XGBoost, evaluate & generate model charts."""
    X = df[MODEL_FEATURES].copy()
    y = df["price"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {
        "Linear Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LinearRegression()),
        ]),
        "Ridge Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", Ridge(alpha=10.0)),
        ]),
        "Lasso Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", Lasso(alpha=100, max_iter=10000)),
        ]),
        "CatBoost": CatBoostRegressor(
            iterations=600, depth=6, learning_rate=0.08, random_seed=42,
            thread_count=2, verbose=False, allow_writing_files=False,
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=200,
            max_depth=20,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=2,
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=250,
            learning_rate=0.08,
            max_depth=5,
            subsample=0.85,
            random_state=42,
        ),
        "XGBoost (Baseline)": XGBRegressor(
            n_estimators=300,
            learning_rate=0.08,
            max_depth=6,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=42,
            n_jobs=2,
            tree_method="hist",
        ),
    }

    results = {}

    for name, model in models.items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        y_pred = np.maximum(0, model.predict(X_test))
        results[name] = evaluate_predictions(y_test, y_pred)
        print(f"  -> {name}: R2={results[name]['R2']}, RMSE=${results[name]['RMSE']:,.0f}, MAE=${results[name]['MAE']:,.0f}, MAPE={results[name]['MAPE_pct']}%")

    # Hyperparameter-tuned XGBoost with Log-Target Transformation (handles right-skewed house prices!)
    print("Tuning XGBoost (Log-Target + RandomizedSearchCV)...")
    base_xgb = XGBRegressor(
        random_state=42,
        n_jobs=1,
        tree_method="hist",
    )
    param_dist = {
        "regressor__n_estimators": [400, 600, 800],
        "regressor__learning_rate": [0.03, 0.05, 0.07],
        "regressor__max_depth": [5, 6, 7],
        "regressor__subsample": [0.8, 0.9],
        "regressor__colsample_bytree": [0.75, 0.85, 0.95],
        "regressor__min_child_weight": [1, 3, 5],
        "regressor__reg_lambda": [1.0, 2.0, 5.0],
    }

    ttr = TransformedTargetRegressor(
        regressor=base_xgb,
        func=np.log1p,
        inverse_func=np.expm1,
    )

    search = RandomizedSearchCV(
        ttr,
        param_distributions=param_dist,
        n_iter=15,
        scoring="r2",
        cv=3,
        random_state=42,
        n_jobs=2,
        verbose=0,
    )
    search.fit(X_train, y_train)
    best_model = search.best_estimator_
    y_pred_best = np.maximum(0, best_model.predict(X_test))
    best_name = "XGBoost (Tuned + Log-Target)"
    results[best_name] = evaluate_predictions(y_test, y_pred_best)
    print(f"  -> {best_name}: R2={results[best_name]['R2']}, RMSE=${results[best_name]['RMSE']:,.0f}, MAE=${results[best_name]['MAE']:,.0f}, MAPE={results[best_name]['MAPE_pct']}%")

    # 5-fold Cross-Validation on best model
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_r2 = cross_val_score(best_model, X, y, cv=kf, scoring="r2", n_jobs=2)
    cv_rmse = -cross_val_score(best_model, X, y, cv=kf, scoring="neg_root_mean_squared_error", n_jobs=2)

    # Save best model & artifacts
    joblib.dump(best_model, models_dir / "best_valuation_model.joblib")

    # Feature importance from tuned XGBoost
    xgb_inner = best_model.regressor_
    importances = pd.Series(xgb_inner.feature_importances_, index=MODEL_FEATURES).sort_values(ascending=False)

    # Chart 7: Model Comparison (R2 & RMSE)
    comp_df = pd.DataFrame(results).T.reset_index().rename(columns={"index": "Model"})
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    sns.barplot(data=comp_df, y="Model", x="R2", palette="Blues_d", ax=axes[0])
    axes[0].set_title("So sánh Hệ số xác định R² giữa các Mô hình", fontsize=11.5, fontweight="bold")
    axes[0].set_xlim(0.65, 0.95)
    for i, v in enumerate(comp_df["R2"]):
        axes[0].text(v + 0.004, i, f"{v:.4f}", va="center", fontsize=9, fontweight="bold")

    sns.barplot(data=comp_df, y="Model", x=comp_df["RMSE"] / 1e3, palette="OrRd_r", ax=axes[1])
    axes[1].set_title("So sánh Sai số RMSE (Nghìn USD) - Càng thấp càng tốt", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("RMSE (Nghìn USD)")
    axes[1].set_ylabel("")
    for i, v in enumerate(comp_df["RMSE"] / 1e3):
        axes[1].text(v + 2, i, f"${v:,.1f}k", va="center", fontsize=9, fontweight="bold")
    plt.tight_layout()
    plt.savefig(charts_dir / "07_model_comparison.png", bbox_inches="tight")
    plt.close()

    # Chart 8: Actual vs Predicted & Residual Distribution (Best Model)
    residuals = (y_test - y_pred_best) / 1e3
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
    axes[0].scatter(y_test / 1e6, y_pred_best / 1e6, alpha=0.4, s=12, color="#2563EB")
    max_val = max(y_test.max(), y_pred_best.max()) / 1e6
    axes[0].plot([0, max_val], [0, max_val], "r--", linewidth=2, label="Đường dự đoán hoàn hảo (y = x)")
    axes[0].set_title(f"Giá Thực tế vs Giá Dự đoán ({best_name})", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Giá thực tế (Triệu USD)")
    axes[0].set_ylabel("Giá dự đoán (Triệu USD)")
    axes[0].legend()

    clipped_res = residuals[(residuals > -400) & (residuals < 400)]
    sns.histplot(clipped_res, bins=60, kde=True, color="#059669", ax=axes[1])
    axes[1].axvline(0, color="#DC2626", linestyle="--", linewidth=1.5)
    axes[1].set_title("Phân phối Sai số dự đoán (Residuals - Nghìn USD)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Sai số (Thực tế - Dự đoán, Nghìn USD)")
    axes[1].set_ylabel("Tần suất")
    plt.tight_layout()
    plt.savefig(charts_dir / "08_actual_vs_predicted.png", bbox_inches="tight")
    plt.close()

    # Chart 9: Top 15 Feature Importances
    top_imp = importances.head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=top_imp.values, y=top_imp.index, palette="viridis", ax=ax)
    ax.set_title("Top 15 Đặc trưng quan trọng nhất (XGBoost Feature Importance)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Mức độ quan trọng (Gain/Weight Importance)")
    ax.set_ylabel("Đặc trưng")
    for i, v in enumerate(top_imp.values):
        ax.text(v + 0.002, i, f"{v:.3f}", va="center", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(charts_dir / "09_feature_importance.png", bbox_inches="tight")
    plt.close()

    # Error breakdown by price segment
    seg_df = pd.DataFrame({"actual": y_test, "pred": y_pred_best})
    seg_df["segment"] = pd.cut(
        seg_df["actual"],
        bins=[0, 300000, 600000, 1000000, 1e9],
        labels=["< $300k", "$300k - $600k", "$600k - $1M", "> $1M"],
    )
    segment_metrics = {}
    for seg, grp in seg_df.groupby("segment", observed=False):
        segment_metrics[str(seg)] = {
            "count": int(len(grp)),
            "MAE": round(float(mean_absolute_error(grp["actual"], grp["pred"])), 2),
            "MAPE_pct": round(float(mean_absolute_percentage_error(grp["actual"], grp["pred"]) * 100), 2),
        }

    # Typical relative error displayed in the app.
    rel_err = np.abs(y_test - y_pred_best) / np.maximum(y_test, 1)
    median_rel_err = float(np.median(rel_err))

    return {
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "num_features": len(MODEL_FEATURES),
        "features": MODEL_FEATURES,
        "model_results": results,
        "best_model_name": best_name,
        "best_params": {k.replace("regressor__", ""): v for k, v in search.best_params_.items()},
        "cv_5fold_r2_mean": round(float(cv_r2.mean()), 4),
        "cv_5fold_r2_std": round(float(cv_r2.std()), 4),
        "cv_5fold_rmse_mean": round(float(cv_rmse.mean()), 2),
        "cv_5fold_rmse_std": round(float(cv_rmse.std()), 2),
        "top_10_features": {k: round(float(v), 4) for k, v in importances.head(10).items()},
        "segment_metrics": segment_metrics,
        "median_relative_error": round(median_rel_err, 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    parser.add_argument("--output", type=Path, default=MODELS_DIR)
    args = parser.parse_args()
    models_dir = args.output
    charts_dir = CHARTS_DIR if models_dir == MODELS_DIR else models_dir / "charts"
    models_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    print("Loading and cleaning dataset...")
    raw_df = load_raw_data(str(args.data))
    clean_df, cleaning_summary = clean_data(raw_df)
    featured_df = engineer_features(clean_df)

    featured_df.to_csv(models_dir / "cleaned_housing_data.csv", index=False)

    print("Generating EDA & Market Trend charts...")
    eda_stats = generate_eda_charts(featured_df, models_dir, charts_dir)

    print("Training and evaluating models...")
    model_summary = train_and_evaluate_models(featured_df, models_dir, charts_dir)

    full_summary = {
        "cleaning": cleaning_summary,
        "eda": eda_stats,
        "modeling": model_summary,
    }
    with open(models_dir / "pipeline_summary.json", "w", encoding="utf-8") as f:
        json.dump(full_summary, f, indent=2, ensure_ascii=False)

    print("\nPipeline completed successfully!")
    print(f"Summary saved to {models_dir / 'pipeline_summary.json'}")


if __name__ == "__main__":
    main()

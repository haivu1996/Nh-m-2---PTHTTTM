"""
Data preprocessing and feature engineering for King County Real Estate Valuation.
Used consistently across training, evaluation, and the Streamlit web application.
"""

import numpy as np
import pandas as pd

# Downtown Seattle coordinates (reference point for spatial distance)
SEATTLE_LAT = 47.6062
SEATTLE_LONG = -122.3321


def haversine_km(lat1, lon1, lat2=SEATTLE_LAT, lon2=SEATTLE_LONG):
    """Calculate great-circle distance in kilometers to Downtown Seattle."""
    r = 6371.0
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2.0) ** 2
    c = 2.0 * np.arcsin(np.sqrt(a))
    return r * c


def load_raw_data(csv_path: str) -> pd.DataFrame:
    """Load kc_house_data.csv with proper types."""
    df = pd.read_csv(csv_path)
    return df


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Clean raw dataset:
    - Parse sale date
    - Convert numeric columns cleanly
    - Remove duplicate IDs (keep latest sale)
    - Handle obvious data entry anomalies (e.g., 33 bedrooms with small sqft, 0 bedrooms/bathrooms)
    Returns cleaned DataFrame and a summary dict of cleaning actions.
    """
    raw_rows = len(df)
    missing_before = int(df.isna().sum().sum())

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%dT%H%M%S", errors="coerce")
    df["floors"] = pd.to_numeric(df["floors"], errors="coerce")
    df["zipcode"] = pd.to_numeric(df["zipcode"], errors="coerce").astype("Int64")

    # Sort by date and drop duplicate house IDs keeping the most recent transaction
    df = df.sort_values("date")
    dup_count = int(df.duplicated(subset=["id"], keep="last").sum())
    df = df.drop_duplicates(subset=["id"], keep="last")

    # Drop rows with missing critical fields
    df = df.dropna(subset=["date", "price", "sqft_living", "zipcode", "lat", "long", "floors"])
    df["zipcode"] = df["zipcode"].astype(int)

    # Remove obvious data entry errors:
    # 1. Known anomaly in kc_house_data: 33 bedrooms in a 1620 sqft house
    # 2. Houses with 0 bedrooms or 0 bathrooms
    anomaly_mask = (
        (df["bedrooms"] == 0)
        | (df["bedrooms"] > 11)
        | (df["bathrooms"] == 0)
        | (df["price"] <= 0)
        | (df["sqft_living"] <= 0)
    )
    anomalies_removed = int(anomaly_mask.sum())
    df = df[~anomaly_mask].copy()

    # Cap extreme top 0.1% price outliers only for training stability?
    # We keep legitimate luxury homes so model can predict high-end properties too,
    # and handle skewness via log-transform of target where helpful.

    cleaning_summary = {
        "raw_rows": raw_rows,
        "missing_values_before": missing_before,
        "duplicate_ids_removed": dup_count,
        "anomalies_removed": anomalies_removed,
        "clean_rows": len(df),
    }
    return df.reset_index(drop=True), cleaning_summary


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create domain-specific real estate features."""
    df = df.copy()

    if "date" in df.columns and np.issubdtype(df["date"].dtype, np.datetime64):
        df["sale_year"] = df["date"].dt.year
        df["sale_month"] = df["date"].dt.month
        df["sale_quarter"] = df["date"].dt.quarter
        df["year_month"] = df["date"].dt.to_period("M").astype(str)
    else:
        if "sale_year" not in df.columns:
            df["sale_year"] = 2015
        if "sale_month" not in df.columns:
            df["sale_month"] = 5
        if "sale_quarter" not in df.columns:
            df["sale_quarter"] = ((df["sale_month"] - 1) // 3) + 1

    # Structural & age features
    df["house_age"] = np.maximum(0, df["sale_year"] - df["yr_built"])
    df["is_renovated"] = (df["yr_renovated"] > 0).astype(int)
    df["years_since_renovation"] = np.where(
        df["yr_renovated"] > 0,
        np.maximum(0, df["sale_year"] - df["yr_renovated"]),
        df["house_age"],
    )
    df["effective_age"] = np.minimum(df["house_age"], df["years_since_renovation"])

    # Space & layout ratios
    df["has_basement"] = (df["sqft_basement"] > 0).astype(int)
    df["basement_ratio"] = df["sqft_basement"] / np.maximum(df["sqft_living"], 1)
    df["living_to_lot_ratio"] = df["sqft_living"] / np.maximum(df["sqft_lot"], 1)
    df["living_to_neighbors15"] = df["sqft_living"] / np.maximum(df["sqft_living15"], 1)
    df["bath_per_bed"] = df["bathrooms"] / np.maximum(df["bedrooms"], 1)
    df["total_rooms_est"] = df["bedrooms"] + df["bathrooms"]
    df["sqft_per_room"] = df["sqft_living"] / np.maximum(df["total_rooms_est"], 1)

    # Quality interaction
    df["grade_x_sqft"] = df["grade"] * df["sqft_living"]
    df["quality_score"] = df["grade"] * 0.7 + df["condition"] * 0.3

    # Spatial feature
    df["dist_seattle_km"] = haversine_km(df["lat"], df["long"])

    if "price" in df.columns:
        df["price_per_sqft"] = df["price"] / np.maximum(df["sqft_living"], 1)

    return df


MODEL_FEATURES = [
    "bedrooms",
    "bathrooms",
    "sqft_living",
    "sqft_lot",
    "floors",
    "waterfront",
    "view",
    "condition",
    "grade",
    "sqft_above",
    "sqft_basement",
    "yr_built",
    "yr_renovated",
    "zipcode",
    "lat",
    "long",
    "sqft_living15",
    "sqft_lot15",
    "sale_year",
    "sale_month",
    "house_age",
    "is_renovated",
    "effective_age",
    "has_basement",
    "basement_ratio",
    "living_to_lot_ratio",
    "living_to_neighbors15",
    "bath_per_bed",
    "sqft_per_room",
    "grade_x_sqft",
    "quality_score",
    "dist_seattle_km",
]

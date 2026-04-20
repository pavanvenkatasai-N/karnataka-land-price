"""
model.py – Machine Learning module for Karnataka Real Estate Analyzer

Responsibilities:
  • Load & preprocess the dataset
  • Train a Random Forest Regressor
  • Persist/load model artefacts with joblib
  • Expose prediction helpers used by Flask routes
"""

import os
import math
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# ── paths ────────────────────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(__file__)
DATASET_PATH  = os.path.join(BASE_DIR, "dataset", "karnataka_properties.csv")
MODEL_DIR     = os.path.join(BASE_DIR, "models")
MODEL_PATH    = os.path.join(MODEL_DIR, "rf_model.joblib")
ENCODERS_PATH = os.path.join(MODEL_DIR, "encoders.joblib")
META_PATH     = os.path.join(MODEL_DIR, "meta.json")

os.makedirs(MODEL_DIR, exist_ok=True)

# ── city-level annual growth rates (%) for future price estimation ────────────
CITY_GROWTH = {
    "Bengaluru":  8.5,
    "Mysuru":     7.0,
    "Mangaluru":  7.5,
    "Hubballi":   6.5,
    "Belagavi":   6.0,
    "Shivamogga": 5.5,
    "Tumakuru":   5.5,
    "Davanagere": 5.0,
}

# ── locality growth offsets (± % points relative to city average) ─────────────
LOCALITY_GROWTH_OFFSET = {
    # Bengaluru
    "Koramangala": +1.5, "Indiranagar": +1.5, "HSR Layout": +1.0,
    "Whitefield": +0.8,  "Electronic City": +0.5, "Marathahalli": +0.3,
    "Sarjapur Road": +0.5, "Jayanagar": +0.8, "Yelahanka": -0.3,
    "Bannerghatta Road": -0.2,
    # Mysuru
    "Nazarbad": +1.0, "Saraswathipuram": +0.5, "Kuvempunagar": +0.5,
    # Mangaluru
    "Pandeshwar": +1.0, "Balmatta": +1.2, "Kadri": +0.5,
    # Hubballi
    "Gokul Road": +0.8, "Deshpande Nagar": +0.5,
}

CURRENT_YEAR = 2024


# ─────────────────────────────────────────────────────────────────────────────
#  Data loading & preprocessing
# ─────────────────────────────────────────────────────────────────────────────

def load_data():
    df = pd.read_csv(DATASET_PATH)
    df.dropna(inplace=True)
    # derived feature
    df["age"] = CURRENT_YEAR - df["year_built"]
    return df


def build_encoders(df):
    encoders = {}
    for col in ["city", "locality", "property_type"]:
        le = LabelEncoder()
        le.fit(df[col])
        encoders[col] = le
    return encoders


def encode(df, encoders):
    df = df.copy()
    for col, le in encoders.items():
        df[col] = le.transform(df[col])
    return df


FEATURE_COLS = ["city", "locality", "area_sqft", "bedrooms",
                "bathrooms", "property_type", "age"]
TARGET_COL   = "price_lakhs"


# ─────────────────────────────────────────────────────────────────────────────
#  Training
# ─────────────────────────────────────────────────────────────────────────────

def train_model():
    print("[Model] Loading dataset …")
    df = load_data()
    encoders = build_encoders(df)
    df_enc = encode(df, encoders)

    X = df_enc[FEATURE_COLS]
    y = df_enc[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print("[Model] Training Random Forest …")
    rf = RandomForestRegressor(
        n_estimators=200,
        max_depth=None,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    rf.fit(X_train, y_train)

    y_pred = rf.predict(X_test)
    mae  = mean_absolute_error(y_test, y_pred)
    r2   = r2_score(y_test, y_pred)
    print(f"[Model] MAE = {mae:.2f} Lakhs | R² = {r2:.4f}")

    # persist
    joblib.dump(rf,       MODEL_PATH)
    joblib.dump(encoders, ENCODERS_PATH)

    # meta: city → localities mapping
    city_localities = (
        df.groupby("city")["locality"]
          .apply(lambda s: sorted(s.unique().tolist()))
          .to_dict()
    )
    meta = {
        "cities": sorted(df["city"].unique().tolist()),
        "city_localities": city_localities,
        "property_types": sorted(df["property_type"].unique().tolist()),
        "mae": round(mae, 2),
        "r2":  round(r2, 4),
    }
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print("[Model] Saved model, encoders and meta.")
    return rf, encoders, meta


# ─────────────────────────────────────────────────────────────────────────────
#  Loading
# ─────────────────────────────────────────────────────────────────────────────

_rf       = None
_encoders = None
_meta     = None


def _load_artefacts():
    global _rf, _encoders, _meta
    if _rf is None:
        if not os.path.exists(MODEL_PATH):
            train_model()
        _rf       = joblib.load(MODEL_PATH)
        _encoders = joblib.load(ENCODERS_PATH)
        with open(META_PATH) as f:
            _meta = json.load(f)
    return _rf, _encoders, _meta


def get_meta():
    _, _, meta = _load_artefacts()
    return meta


# ─────────────────────────────────────────────────────────────────────────────
#  Prediction helpers
# ─────────────────────────────────────────────────────────────────────────────

def _growth_rate(city, locality):
    base   = CITY_GROWTH.get(city, 6.0)
    offset = LOCALITY_GROWTH_OFFSET.get(locality, 0.0)
    return round(base + offset, 2)


def _future_price(current, rate_pct, years):
    return round(current * math.pow(1 + rate_pct / 100, years), 2)


def _investment_insight(current, price_5yr, price_10yr, growth_rate):
    gain_5  = round((price_5yr  - current) / current * 100, 1)
    gain_10 = round((price_10yr - current) / current * 100, 1)

    if growth_rate >= 8.0:
        verdict = "Excellent Investment"
        advice  = (f"This property is in a high-growth locality. "
                   f"Expected ~{gain_5}% gain in 5 years and ~{gain_10}% in 10 years. "
                   f"Strong buy recommendation.")
    elif growth_rate >= 6.5:
        verdict = "Good Investment"
        advice  = (f"Solid growth prospects with ~{gain_5}% in 5 years and "
                   f"~{gain_10}% in 10 years. Suitable for long-term investment.")
    elif growth_rate >= 5.0:
        verdict = "Moderate Investment"
        advice  = (f"Moderate growth expected (~{gain_5}% in 5 years). "
                   f"Consider if you plan to hold for 10+ years.")
    else:
        verdict = "Low Growth Area"
        advice  = (f"Growth potential is limited (~{gain_5}% in 5 years). "
                   f"Better suited for end-use than investment.")

    return {"verdict": verdict, "advice": advice,
            "gain_5yr_pct": gain_5, "gain_10yr_pct": gain_10}


def predict_price(city, locality, area_sqft, bedrooms, bathrooms,
                  property_type, year_built=None):
    rf, encoders, _ = _load_artefacts()

    if year_built is None:
        year_built = CURRENT_YEAR - 5   # default: 5-year-old property

    age = CURRENT_YEAR - year_built

    # ── safe encoding: handle unseen labels ──────────────────────────────────
    def safe_encode(col, val):
        le = encoders[col]
        if val in le.classes_:
            return le.transform([val])[0]
        return 0   # fallback

    row = pd.DataFrame([[
        safe_encode("city",          city),
        safe_encode("locality",      locality),
        float(area_sqft),
        int(bedrooms),
        int(bathrooms),
        safe_encode("property_type", property_type),
        age,
    ]], columns=FEATURE_COLS)

    predicted = float(rf.predict(row)[0])
    predicted = round(predicted, 2)

    # ── future prices ─────────────────────────────────────────────────────────
    growth_rate = _growth_rate(city, locality)
    price_5yr   = _future_price(predicted, growth_rate, 5)
    price_10yr  = _future_price(predicted, growth_rate, 10)

    # ── investment insight ────────────────────────────────────────────────────
    insight = _investment_insight(predicted, price_5yr, price_10yr, growth_rate)

    return {
        "predicted_price": predicted,
        "price_5yr":        price_5yr,
        "price_10yr":       price_10yr,
        "annual_growth":    growth_rate,
        "insight":          insight,
    }


def compare_localities(city, area_sqft, bedrooms, bathrooms,
                        property_type, exclude_locality=None):
    """
    Predict the price for the given spec across all localities in the same city.
    Returns a list sorted by descending predicted price.
    """
    _, _, meta = _load_artefacts()
    localities = meta["city_localities"].get(city, [])

    results = []
    for loc in localities:
        if loc == exclude_locality:
            continue
        r = predict_price(city, loc, area_sqft, bedrooms, bathrooms, property_type)
        results.append({
            "locality":    loc,
            "price":       r["predicted_price"],
            "growth_rate": r["annual_growth"],
        })

    results.sort(key=lambda x: x["price"], reverse=True)
    return results


def get_locality_avg_prices(city):
    """
    Compute the average property price per locality for chart rendering.
    Uses actual dataset values (not ML predictions).
    """
    df = load_data()
    city_df = df[df["city"] == city]
    avg = (
        city_df.groupby("locality")["price_lakhs"]
               .mean()
               .round(2)
               .reset_index()
               .rename(columns={"price_lakhs": "avg_price"})
               .sort_values("avg_price", ascending=False)
    )
    return avg.to_dict(orient="records")


def get_price_trend(city, locality):
    """
    Return average price grouped by year_built for a trend chart.
    """
    df = load_data()
    sub = df[(df["city"] == city) & (df["locality"] == locality)]
    if sub.empty:
        sub = df[df["city"] == city]
    trend = (
        sub.groupby("year_built")["price_lakhs"]
           .mean()
           .round(2)
           .reset_index()
           .rename(columns={"year_built": "year", "price_lakhs": "avg_price"})
           .sort_values("year")
    )
    return trend.to_dict(orient="records")


# ─────────────────────────────────────────────────────────────────────────────
#  CLI entry-point (python model.py)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    rf, enc, meta = train_model()
    print("Cities:", meta["cities"])
    sample = predict_price("Bengaluru", "Whitefield", 1200, 2, 2, "Apartment")
    print("Sample prediction:", sample)

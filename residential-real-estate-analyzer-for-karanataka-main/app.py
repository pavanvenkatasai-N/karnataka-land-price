"""
app.py – Flask backend for Karnataka Real Estate Analyzer
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import init_db, save_search, save_prediction, get_recent_searches, get_city_stats
from model import (
    get_meta, predict_price, compare_localities,
    get_locality_avg_prices, get_price_trend, _load_artefacts
)

app = Flask(__name__)
app.secret_key = "karnataka_re_2024"

# ── Bootstrap at module load time ────────────────────────────────────────────
# This runs once per process (local dev) and once per cold-start (Vercel).
# It is safe to call init_db() and _load_artefacts() here because they are
# both idempotent – init_db uses CREATE TABLE IF NOT EXISTS and only seeds
# data when the table is empty; _load_artefacts caches the model in memory.
init_db()
_load_artefacts()


# ── Pages ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    meta   = get_meta()
    stats  = get_city_stats()
    recent = get_recent_searches(5)
    return render_template("index.html", meta=meta, stats=stats, recent=recent)


@app.route("/predict", methods=["GET", "POST"])
def predict():
    meta = get_meta()
    if request.method == "GET":
        return render_template("predict.html", meta=meta)

    # ── form submission ───────────────────────────────────────────────────────
    city          = request.form.get("city", "").strip()
    locality      = request.form.get("locality", "").strip()
    area_sqft     = float(request.form.get("area_sqft", 1000))
    bedrooms      = int(request.form.get("bedrooms", 2))
    bathrooms     = int(request.form.get("bathrooms", 2))
    property_type = request.form.get("property_type", "Apartment").strip()
    year_built    = int(request.form.get("year_built", 2015))

    # ── ML prediction ─────────────────────────────────────────────────────────
    result = predict_price(
        city, locality, area_sqft, bedrooms, bathrooms,
        property_type, year_built
    )

    # ── locality comparison ───────────────────────────────────────────────────
    comparison = compare_localities(
        city, area_sqft, bedrooms, bathrooms,
        property_type, exclude_locality=locality
    )

    # ── charts data ───────────────────────────────────────────────────────────
    avg_prices = get_locality_avg_prices(city)
    trend      = get_price_trend(city, locality)

    # ── persist to DB ─────────────────────────────────────────────────────────
    search_id = save_search(city, locality, area_sqft, bedrooms, bathrooms, property_type)
    save_prediction(
        search_id,
        result["predicted_price"],
        result["price_5yr"],
        result["price_10yr"],
        result["annual_growth"],
        result["insight"]["verdict"],
    )

    return render_template(
        "results.html",
        meta          = meta,
        city          = city,
        locality      = locality,
        area_sqft     = area_sqft,
        bedrooms      = bedrooms,
        bathrooms     = bathrooms,
        property_type = property_type,
        year_built    = year_built,
        result        = result,
        comparison    = comparison,
        avg_prices    = avg_prices,
        trend         = trend,
    )


@app.route("/about")
def about():
    meta = get_meta()
    return render_template("about.html", meta=meta)


# ── AJAX endpoints ────────────────────────────────────────────────────────────

@app.route("/api/localities/<city>")
def api_localities(city):
    meta = get_meta()
    localities = meta["city_localities"].get(city, [])
    return jsonify(localities)


@app.route("/api/city_stats")
def api_city_stats():
    stats = get_city_stats()
    return jsonify(stats)


@app.route("/api/avg_prices/<city>")
def api_avg_prices(city):
    data = get_locality_avg_prices(city)
    return jsonify(data)


@app.route("/api/trend/<city>/<locality>")
def api_trend(city, locality):
    data = get_price_trend(city, locality)
    return jsonify(data)


@app.route("/api/recent_searches")
def api_recent():
    data = get_recent_searches(10)
    return jsonify(data)


# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8000)

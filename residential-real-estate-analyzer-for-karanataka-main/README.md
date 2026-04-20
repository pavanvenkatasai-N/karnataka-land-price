# Residential Real Estate Analyzer for Karnataka

A full-stack machine learning web application that predicts residential property prices within Karnataka cities, compares localities, and forecasts future values.

## Tech Stack
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript, Chart.js
- **Backend**: Python 3, Flask
- **ML**: Scikit-learn – Random Forest Regressor (200 trees)
- **Database**: SQLite

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate dataset (creates dataset/karnataka_properties.csv)
python dataset/generate_dataset.py

# 3. Train ML model (auto-runs on first server start too)
python model.py

# 4. Start the server
python app.py

# 5. Open browser
# http://localhost:5000
```

## Features
- AI price prediction for 8 Karnataka cities and 58+ localities
- Locality-wise comparison within the same city
- 5-year and 10-year price forecasting
- Investment insight (Excellent / Good / Moderate / Low)
- Interactive charts (bar, line, horizontal bar)
- Search history stored in SQLite

## Cities Covered
Bengaluru, Mysuru, Mangaluru, Hubballi, Belagavi, Shivamogga, Tumakuru, Davanagere

"""
Script to generate a realistic Karnataka residential property dataset.
Run once to produce karnataka_properties.csv
"""

import csv
import random
import math

random.seed(42)

# City -> Locality -> (base_price_per_sqft_in_rupees, growth_factor)
CITY_DATA = {
    "Bengaluru": {
        "Whitefield":       (7500, 1.10),
        "Electronic City":  (6200, 1.09),
        "Koramangala":      (11000, 1.11),
        "Indiranagar":      (12500, 1.12),
        "Yelahanka":        (5800, 1.08),
        "Jayanagar":        (10000, 1.10),
        "HSR Layout":       (9500, 1.11),
        "Marathahalli":     (7000, 1.09),
        "Sarjapur Road":    (7200, 1.10),
        "Bannerghatta Road": (6500, 1.08),
    },
    "Mysuru": {
        "Vijayanagar":      (3800, 1.07),
        "Kuvempunagar":     (4200, 1.08),
        "Saraswathipuram":  (4500, 1.07),
        "Jayalakshmipuram": (4000, 1.07),
        "Hebbal":           (3200, 1.06),
        "Bogadi":           (3000, 1.06),
        "Dattagalli":       (3500, 1.07),
        "Nazarbad":         (5000, 1.08),
    },
    "Mangaluru": {
        "Kadri":            (5200, 1.08),
        "Bejai":            (4800, 1.07),
        "Kankanady":        (4500, 1.07),
        "Kuloor":           (3800, 1.06),
        "Derebail":         (3600, 1.06),
        "Pandeshwar":       (5500, 1.08),
        "Bondel":           (4000, 1.07),
        "Balmatta":         (5800, 1.09),
    },
    "Hubballi": {
        "Vidyanagar":       (3200, 1.06),
        "Navanagar":        (2800, 1.06),
        "Keshwapur":        (2500, 1.05),
        "Tarihal":          (2200, 1.05),
        "Gokul Road":       (3500, 1.07),
        "Shivaji Nagar":    (3000, 1.06),
        "Deshpande Nagar":  (3800, 1.07),
    },
    "Belagavi": {
        "Tilakwadi":        (2800, 1.06),
        "Shastri Nagar":    (2500, 1.05),
        "Mahantesh Nagar":  (3000, 1.06),
        "Camp Area":        (3200, 1.07),
        "Angol":            (2200, 1.05),
        "Vadgaon":          (2000, 1.05),
        "Nehru Nagar":      (2600, 1.06),
    },
    "Shivamogga": {
        "Vinoba Nagar":     (2600, 1.06),
        "Kuvempu Nagar":    (2800, 1.06),
        "Nehru Nagar":      (2400, 1.05),
        "Shivaji Circle":   (3000, 1.07),
        "Jyothi Nagar":     (2200, 1.05),
        "Sagar Road":       (2000, 1.05),
    },
    "Tumakuru": {
        "SS Puram":         (2400, 1.05),
        "Mandipet":         (2200, 1.05),
        "Kyathasandra":     (1900, 1.04),
        "Vasavi Nagar":     (2000, 1.05),
        "B H Road":         (2600, 1.06),
        "Tiptur Road":      (1800, 1.04),
    },
    "Davanagere": {
        "PJ Extension":     (2200, 1.05),
        "MCC B Block":      (2000, 1.05),
        "Venkatesh Layout": (1800, 1.04),
        "SS Layout":        (1900, 1.04),
        "Hadadi Road":      (2400, 1.06),
        "Kondajji Layout":  (1700, 1.04),
    },
}

PROPERTY_TYPES = ["Apartment", "Independent House", "Villa", "Row House", "Studio"]
TYPE_MULTIPLIER = {
    "Apartment": 1.0,
    "Independent House": 1.15,
    "Villa": 1.40,
    "Row House": 1.10,
    "Studio": 0.85,
}

CURRENT_YEAR = 2024


def price_for(city, locality, area, bedrooms, bathrooms, prop_type, year_built):
    base_psf, _ = CITY_DATA[city][locality]
    # age discount
    age = CURRENT_YEAR - year_built
    age_factor = max(0.65, 1.0 - age * 0.007)
    # bedroom / bathroom adjustment
    bd_factor = 1 + (bedrooms - 2) * 0.04
    bt_factor = 1 + (bathrooms - 2) * 0.02
    # type multiplier
    type_mult = TYPE_MULTIPLIER[prop_type]
    # noise ±8%
    noise = random.uniform(0.92, 1.08)
    price_rupees = base_psf * area * age_factor * bd_factor * bt_factor * type_mult * noise
    return round(price_rupees / 100000, 2)   # return in Lakhs


rows = []
prop_id = 1

for city, localities in CITY_DATA.items():
    n_per_locality = 60 if city == "Bengaluru" else 40
    for locality in localities:
        for _ in range(n_per_locality):
            prop_type = random.choices(
                PROPERTY_TYPES, weights=[40, 30, 10, 12, 8]
            )[0]
            if prop_type == "Studio":
                area = random.randint(400, 700)
                bedrooms = 1
                bathrooms = 1
            elif prop_type == "Villa":
                area = random.randint(2200, 5000)
                bedrooms = random.randint(3, 5)
                bathrooms = random.randint(3, 5)
            elif prop_type == "Independent House":
                area = random.randint(1200, 3500)
                bedrooms = random.randint(2, 4)
                bathrooms = random.randint(2, 4)
            else:
                area = random.randint(600, 2500)
                bedrooms = random.randint(1, 4)
                bathrooms = random.randint(1, bedrooms)
            year_built = random.randint(2000, 2023)
            price = price_for(city, locality, area, bedrooms, bathrooms, prop_type, year_built)
            rows.append({
                "id": prop_id,
                "city": city,
                "locality": locality,
                "area_sqft": area,
                "bedrooms": bedrooms,
                "bathrooms": bathrooms,
                "property_type": prop_type,
                "year_built": year_built,
                "price_lakhs": price,
            })
            prop_id += 1

random.shuffle(rows)
# re-assign ids after shuffle
for i, r in enumerate(rows, 1):
    r["id"] = i

fieldnames = ["id", "city", "locality", "area_sqft", "bedrooms",
              "bathrooms", "property_type", "year_built", "price_lakhs"]

with open("karnataka_properties.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {len(rows)} property records → karnataka_properties.csv")

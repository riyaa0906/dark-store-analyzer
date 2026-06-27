"""
Zone Viability Score (ZVS) Model
=================================
Measures how economically viable quick-commerce dark store expansion is
in each city, across three dimensions:

  1. Demand Potential  (40%) — population density × blended AOV
                               High density + high spend = more orders per store
  2. Income Headroom   (30%) — average household income
                               Higher income = less price sensitivity, higher repeat rate
  3. Supply Saturation (30%) — inverse of stores-per-km² relative to city area
                               More stores competing in the same space = lower viability

Each dimension is min-max normalised to [0, 100] before weighting.
Final ZVS is out of 100.
"""

import pandas as pd
import numpy as np
from data import build_base_df

# Approximate city areas (km²) for supply saturation
CITY_AREA_KM2 = {
    "Mumbai":    603,
    "Delhi NCR": 2_148,   # NCR boundary
    "Bangalore": 741,
    "Hyderabad": 650,
    "Pune":      331,
}

WEIGHTS = {
    "demand":     0.40,
    "income":     0.30,
    "saturation": 0.30,
}

def minmax(series: pd.Series) -> pd.Series:
    mn, mx = series.min(), series.max()
    if mx == mn:
        return pd.Series([50.0] * len(series), index=series.index)
    return (series - mn) / (mx - mn) * 100

def compute_zvs(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["City_Area_km2"] = df["City"].map(CITY_AREA_KM2)

    # ── Dimension 1: Demand Potential ────────────────────────────────────────
    df["Demand_Raw"] = df["Pop_Density"] * df["Blended_AOV"]
    df["Demand_Score"] = minmax(df["Demand_Raw"])

    # ── Dimension 2: Income Headroom ─────────────────────────────────────────
    df["Income_Score"] = minmax(df["Avg_HH_Income"])

    # ── Dimension 3: Supply Saturation (inverted) ────────────────────────────
    df["Stores_per_km2"] = df["Total_Stores"] / df["City_Area_km2"]
    # Invert: lower saturation = higher score
    df["Saturation_Score"] = 100 - minmax(df["Stores_per_km2"])

    # ── Weighted ZVS ─────────────────────────────────────────────────────────
    df["ZVS"] = (
        df["Demand_Score"]    * WEIGHTS["demand"] +
        df["Income_Score"]    * WEIGHTS["income"] +
        df["Saturation_Score"] * WEIGHTS["saturation"]
    ).round(1)

    df["ZVS_Rank"] = df["ZVS"].rank(ascending=False).astype(int)

    return df.sort_values("ZVS", ascending=False).reset_index(drop=True)

def platform_zvs(df_base: pd.DataFrame) -> pd.DataFrame:
    """Per-platform ZVS using platform-specific AOV and store count."""
    records = []
    platforms = [
        ("Blinkit",   "Blinkit_Stores",   "Blinkit_AOV"),
        ("Zepto",     "Zepto_Stores",     "Zepto_AOV"),
        ("Instamart", "Instamart_Stores", "Instamart_AOV"),
    ]
    for platform, store_col, aov_col in platforms:
        tmp = df_base.copy()
        tmp["Platform"]      = platform
        tmp["Total_Stores"]  = tmp[store_col]
        tmp["Blended_AOV"]   = tmp[aov_col]
        tmp["City_Area_km2"] = tmp["City"].map(CITY_AREA_KM2)
        tmp["Demand_Raw"]    = tmp["Pop_Density"] * tmp["Blended_AOV"]
        records.append(tmp[["City", "Platform", "Total_Stores",
                             "Pop_Density", "Avg_HH_Income",
                             "Demand_Raw", "City_Area_km2"]])

    long = pd.concat(records, ignore_index=True)

    for col, raw_col in [("Demand_Score", "Demand_Raw"),
                          ("Income_Score", "Avg_HH_Income")]:
        long[col] = minmax(long[raw_col])

    long["Stores_per_km2"]   = long["Total_Stores"] / long["City_Area_km2"]
    long["Saturation_Score"] = 100 - minmax(long["Stores_per_km2"])

    long["ZVS"] = (
        long["Demand_Score"]    * WEIGHTS["demand"] +
        long["Income_Score"]    * WEIGHTS["income"] +
        long["Saturation_Score"] * WEIGHTS["saturation"]
    ).round(1)

    return long.sort_values(["Platform", "ZVS"], ascending=[True, False]).reset_index(drop=True)

if __name__ == "__main__":
    base = build_base_df()
    result = compute_zvs(base)
    print("\n── Combined Zone Viability Score ──")
    print(result[["City", "Demand_Score", "Income_Score",
                  "Saturation_Score", "ZVS", "ZVS_Rank"]].to_string(index=False))
    print("\n── Per-Platform ZVS ──")
    print(platform_zvs(base)[["City","Platform","ZVS"]].to_string(index=False))

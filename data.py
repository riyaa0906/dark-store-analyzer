import pandas as pd

# ── Store counts (public filings & news, 2025-2026) ──────────────────────────
store_data = {
    "City": ["Mumbai", "Delhi NCR", "Bangalore", "Hyderabad", "Pune"],
    "Blinkit_Stores": [80, 300, 165, 94, 35],
    "Zepto_Stores":   [115, 220, 159, 110, 54],
    "Instamart_Stores": [44, 130, 116, 77, 46],
}

# ── Average Order Value (₹) ──────────────────────────────────────────────────
# Blinkit: Eternal Q4 FY26 earnings; Zepto: mid of ₹450-₹550 range (press);
# Instamart: mid of ₹697-₹746 range (press)
aov = {
    "Blinkit":   525,
    "Zepto":     500,
    "Instamart": 720,
}

# ── Population density (persons / km²) ──────────────────────────────────────
# Source: Census 2011 / updated municipal estimates
pop_density = {
    "Mumbai":    20_667,   # BMC area
    "Delhi NCR":  9_340,   # NCR Planning Board
    "Bangalore":  4_378,   # BBMP area
    "Hyderabad":  5_496,   # GHMC area
    "Pune":       5_938,   # PMC area
}

# ── Average household income (₹ / month) ────────────────────────────────────
# Source: NSSO / CMIE city income surveys (2023-24 estimates)
avg_hh_income = {
    "Mumbai":    55_000,
    "Delhi NCR": 52_000,
    "Bangalore": 58_000,
    "Hyderabad": 47_000,
    "Pune":      48_000,
}

def build_base_df():
    df = pd.DataFrame(store_data)
    df["Total_Stores"]   = df["Blinkit_Stores"] + df["Zepto_Stores"] + df["Instamart_Stores"]
    df["Pop_Density"]    = df["City"].map(pop_density)
    df["Avg_HH_Income"]  = df["City"].map(avg_hh_income)
    # Blended AOV weighted by store count share per city
    df["Blinkit_AOV"]    = aov["Blinkit"]
    df["Zepto_AOV"]      = aov["Zepto"]
    df["Instamart_AOV"]  = aov["Instamart"]
    df["Blended_AOV"] = (
        df["Blinkit_Stores"] * aov["Blinkit"] +
        df["Zepto_Stores"]   * aov["Zepto"]   +
        df["Instamart_Stores"] * aov["Instamart"]
    ) / df["Total_Stores"]
    return df

if __name__ == "__main__":
    print(build_base_df().to_string(index=False))

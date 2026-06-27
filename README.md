# Dark Store Economy Viability Analyzer
### Is India's quick commerce expansion economically defensible — city by city?

---

## The Problem

Blinkit, Zepto, and Swiggy Instamart have collectively opened hundreds of dark stores across Indian cities in the last two years, backed by billions in venture funding and investor optimism. But the underlying question — **are these stores actually viable where they're being placed?** — has no public, structured answer.

Companies report total store counts and national-level metrics. They don't publish city-level profitability, per-store order volumes, or saturation analysis. Analysts and investors are left making expansion judgments without a comparable framework.

This project builds one.

---

## What I Built

A **Zone Viability Score (ZVS)** — a weighted composite index that quantifies how economically defensible dark store operations are across India's top 5 quick commerce markets: Mumbai, Delhi NCR, Bangalore, Hyderabad, and Pune.

The score is visualized in an **interactive Streamlit dashboard** that lets users explore city-level rankings, platform-level comparisons, and dimension-level breakdowns — and stress-test the model by adjusting weights in real time.

---

## Methodology

ZVS is built on three economic dimensions, each min-max normalized to [0, 100] before weighting:

| Dimension | Weight | What It Measures | Why It Matters |
|-----------|--------|-----------------|----------------|
| **Demand Potential** | 40% | Population density × Blended AOV | More people in a delivery radius + higher spend per order = more revenue per store |
| **Income Headroom** | 30% | Average household income | Higher income = lower price sensitivity, higher repeat purchase rate, lower churn |
| **Supply Saturation** | 30% | Inverse of stores per km² | More competing stores in the same radius = lower order share per store |

**Blended AOV** is computed per city by weighting each platform's AOV by its store count share — so a city dominated by Instamart (AOV ₹720) gets a higher blended AOV than one dominated by Zepto (AOV ₹500).

Weights are fully adjustable in the dashboard sidebar, allowing real-time sensitivity analysis.

---

## Key Findings

### 🥇 Mumbai is the only truly defensible market (ZVS: 82.2)
At 20,667 persons/km² — the highest density of any city in this study — Mumbai generates more potential orders per store than any other market. Combined with the highest household income and moderate store saturation, Mumbai is the only city where all three viability dimensions point positive simultaneously.

### 🏙️ Delhi NCR punches below its weight (ZVS: 55.8)
Delhi NCR has the highest store count by far (300+ Blinkit stores alone), yet ranks second — not first. The reason: NCR's vast geography (2,148 km²) dilutes saturation pressure but also means stores are spread thin across a low-density region. High store count without proportional demand density is exactly the kind of expansion pattern that pressures per-store economics.

### 📉 Hyderabad is the weakest market (ZVS: 19.5)
Hyderabad scores last on income headroom (lowest average household income across the 5 cities) and carries relatively high store saturation for its size. The combination — lower revenue per order, lower repeat rates, more competition per km² — creates the thinnest unit economics of any market studied.

### 💡 Instamart's AOV advantage outweighs its store deficit
Despite having the fewest stores in every city, Swiggy Instamart leads ZVS in Mumbai (89.5) — above Zepto (53.4) and Blinkit (65.8). Higher AOV (₹720 vs ₹525 and ₹500) means each order generates significantly more revenue per delivery trip. In dense markets, fewer stores with higher-value orders can be more defensible than more stores with lower-value orders.

---

## Dashboard

Four interactive tabs:

- **ZVS Rankings** — city-level scores, ranks, and viability verdicts
- **Store Landscape** — platform store counts, market share, and saturation heatmap
- **Score Breakdown** — radar chart showing dimension scores per city; expandable methodology explainer
- **Platform Deep-Dive** — per-platform ZVS with adjustable platform selector; cross-platform comparison

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core analysis and modeling |
| Pandas | Data wrangling and index computation |
| Plotly | Interactive visualizations |
| Streamlit | Dashboard framework |

---

## Data Sources

| Data Point | Source | Notes |
|------------|--------|-------|
| Store counts | Eternal/Zomato Q4 FY26 earnings; press reports | Blinkit city-level counts from investor presentations |
| Blinkit AOV (₹525) | Eternal Q4 FY26 earnings call | Confirmed net AOV figure |
| Zepto AOV (₹500) | Press range ₹450–₹550 | Midpoint used |
| Instamart AOV (₹720) | Press range ₹697–₹746 | Midpoint used |
| Population density | Census 2011 / municipal body estimates | BMC, BBMP, GHMC, PMC, NCR Planning Board |
| Household income | NSSO / CMIE city-level surveys | 2023–24 estimates |

---

## Project Structure

```
dark-store-analyzer/
│
├── data.py       # Raw dataset — store counts, AOV, population density, income
├── model.py      # ZVS model — normalization, dimension scoring, weighted composite
├── app.py        # Streamlit dashboard — 4 tabs, interactive Plotly charts
└── README.md
```

---

## How to Run

```bash
git clone https://github.com/riyaa0906/dark-store-analyzer
cd dark-store-analyzer

python3 -m venv venv
source venv/bin/activate

pip install streamlit pandas plotly

streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Limitations & Honest Caveats

- **Store counts** are from public filings and press reports — companies do not disclose exact real-time city-level figures
- **ZVS is relative**, not absolute — scores rank cities against each other within this study, not against an external profitability benchmark
- **AOV figures are national averages** — city-level AOV breakdowns are not publicly disclosed by any platform
- **Population and income data** uses Census 2011 as a base, updated with municipal estimates — not real-time
- The model assumes equal delivery radius efficiency across platforms and cities, which may not hold in practice

---

## What This Could Be Extended To

- Incorporating real order frequency data if platforms disclose it
- Adding tier-2 city analysis as Blinkit and Zepto expand beyond the top 8 markets
- Tracking ZVS change over time as store counts and AOV evolve quarter by quarter
- Integrating real estate rental cost data to model fixed cost per store more precisely

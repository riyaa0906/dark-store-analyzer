import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data import build_base_df
from model import compute_zvs, platform_zvs, WEIGHTS

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dark Store Economy Viability Analyzer",
    page_icon="🏪",
    layout="wide",
)

# ── Data ─────────────────────────────────────────────────────────────────────
base = build_base_df()
df   = compute_zvs(base)
pf   = platform_zvs(base)

# ── Colour palette ───────────────────────────────────────────────────────────
PLATFORM_COLORS = {
    "Blinkit":   "#F9C716",
    "Zepto":     "#8B2FC9",
    "Instamart": "#FC6011",
}
ZVS_COLORS = ["#d73027", "#f46d43", "#fdae61", "#a6d96a", "#1a9641"]

# ── Header ───────────────────────────────────────────────────────────────────
st.title("🏪 Dark Store Economy Viability Analyzer")
st.markdown(
    "**Is quick commerce expansion actually defensible, city by city?**  \n"
    "This tool computes a **Zone Viability Score (ZVS)** for Blinkit, Zepto, and "
    "Swiggy Instamart across India's top 5 quick-commerce markets — "
    "Mumbai, Delhi NCR, Bangalore, Hyderabad, and Pune."
)
st.divider()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Model Weights")
    st.caption("Adjust how each dimension contributes to the ZVS. Must sum to 100%.")
    w_demand = st.slider("Demand Potential (%)", 10, 80, int(WEIGHTS["demand"] * 100), 5)
    w_income = st.slider("Income Headroom (%)",  10, 80, int(WEIGHTS["income"] * 100), 5)
    w_satur  = st.slider("Supply Saturation (%)", 10, 80, int(WEIGHTS["saturation"] * 100), 5)
    total_w  = w_demand + w_income + w_satur

    if total_w != 100:
        st.warning(f"Weights sum to {total_w}%. Adjust to reach 100%.")
        custom_weights = None
    else:
        st.success("Weights sum to 100% ✓")
        custom_weights = {
            "demand":     w_demand / 100,
            "income":     w_income / 100,
            "saturation": w_satur  / 100,
        }

    st.divider()
    st.header("🔍 Data Sources")
    st.caption(
        "• Store counts: Company filings & press reports (2025–26)\n"
        "• AOV: Eternal Q4 FY26 earnings (Blinkit); press ranges (Zepto, Instamart)\n"
        "• Population density: Census 2011 / municipal estimates\n"
        "• Household income: NSSO / CMIE city surveys (2023–24)"
    )

# ── Recompute if weights changed ──────────────────────────────────────────────
if custom_weights:
    import model as _m
    orig = dict(_m.WEIGHTS)
    _m.WEIGHTS.update(custom_weights)
    df = compute_zvs(base)
    pf = platform_zvs(base)
    _m.WEIGHTS.update(orig)

# ── KPI row ───────────────────────────────────────────────────────────────────
st.subheader("📊 Quick Stats")
k1, k2, k3, k4, k5 = st.columns(5)
for col, row in zip([k1, k2, k3, k4, k5], df.itertuples()):
    delta_color = "normal" if row.ZVS >= 50 else "inverse"
    col.metric(
        label=row.City,
        value=f"{row.ZVS}/100",
        delta=f"Rank #{row.ZVS_Rank}",
        delta_color=delta_color,
    )

st.divider()

# ── Tab layout ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🏆 ZVS Rankings", "📦 Store Landscape", "📐 Score Breakdown", "🔬 Platform Deep-Dive"
])

# ═══════════════════════════════ TAB 1 ═══════════════════════════════════════
with tab1:
    st.markdown("### Zone Viability Score — Combined Rankings")
    st.caption(
        "ZVS combines Demand Potential (population density × AOV), "
        "Income Headroom (avg household income), and Supply Saturation (inverse of store density). "
        f"Weights: Demand {w_demand}% · Income {w_income}% · Saturation {w_satur}%"
    )

    col_chart, col_table = st.columns([3, 2])

    with col_chart:
        fig = px.bar(
            df, x="ZVS", y="City", orientation="h",
            color="ZVS",
            color_continuous_scale=ZVS_COLORS,
            range_color=[0, 100],
            text="ZVS",
            labels={"ZVS": "Zone Viability Score", "City": ""},
        )
        fig.update_traces(texttemplate="%{text}", textposition="outside")
        fig.update_layout(
            height=350,
            coloraxis_showscale=False,
            margin=dict(l=0, r=40, t=10, b=10),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_table:
        display = df[["City", "ZVS", "ZVS_Rank"]].copy()
        display.columns = ["City", "ZVS Score", "Rank"]
        display["Verdict"] = display["ZVS Score"].apply(
            lambda x: "✅ Highly Viable" if x >= 70
            else "🟡 Moderately Viable" if x >= 40
            else "🔴 Low Viability"
        )
        st.dataframe(display, hide_index=True, use_container_width=True)

    st.info(
        "**Key Finding:** Mumbai leads with a ZVS of 82.2 — extreme population density combined "
        "with high household income creates the most defensible dark store economics in India. "
        "Delhi NCR ranks second (55.8) despite having the highest store count, because its vast "
        "geographic spread reduces saturation pressure. Hyderabad (19.5) is the weakest market — "
        "lower income headroom and relatively high store density make unit economics difficult."
    )

# ═══════════════════════════════ TAB 2 ═══════════════════════════════════════
with tab2:
    st.markdown("### Store Landscape by City & Platform")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Total Stores per City")
        fig2 = px.bar(
            df, x="City", y=["Blinkit_Stores", "Zepto_Stores", "Instamart_Stores"],
            barmode="group",
            color_discrete_map={
                "Blinkit_Stores":   PLATFORM_COLORS["Blinkit"],
                "Zepto_Stores":     PLATFORM_COLORS["Zepto"],
                "Instamart_Stores": PLATFORM_COLORS["Instamart"],
            },
            labels={"value": "Stores", "variable": "Platform", "City": ""},
        )
        newnames = {
            "Blinkit_Stores": "Blinkit",
            "Zepto_Stores":   "Zepto",
            "Instamart_Stores": "Instamart",
        }
        fig2.for_each_trace(lambda t: t.update(name=newnames[t.name]))
        fig2.update_layout(
            height=350, margin=dict(l=0, r=0, t=10, b=10),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig2, use_container_width=True)

    with col_b:
        st.markdown("#### Market Share by Store Count (All Cities)")
        totals = {
            "Blinkit":   int(base["Blinkit_Stores"].sum()),
            "Zepto":     int(base["Zepto_Stores"].sum()),
            "Instamart": int(base["Instamart_Stores"].sum()),
        }
        fig3 = px.pie(
            names=list(totals.keys()),
            values=list(totals.values()),
            color=list(totals.keys()),
            color_discrete_map=PLATFORM_COLORS,
            hole=0.4,
        )
        fig3.update_layout(
            height=350, margin=dict(l=0, r=0, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown("#### Stores per km² (Supply Saturation Heatmap)")
    sat_df = df[["City", "Stores_per_km2"]].copy()
    sat_df["Stores_per_km2"] = sat_df["Stores_per_km2"].round(3)
    fig4 = px.bar(
        sat_df, x="City", y="Stores_per_km2",
        color="Stores_per_km2",
        color_continuous_scale=["#1a9641", "#fdae61", "#d73027"],
        labels={"Stores_per_km2": "Stores / km²", "City": ""},
        text="Stores_per_km2",
    )
    fig4.update_traces(texttemplate="%{text:.3f}", textposition="outside")
    fig4.update_layout(
        height=320, coloraxis_showscale=False,
        margin=dict(l=0, r=0, t=10, b=10),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig4, use_container_width=True)
    st.caption("Higher stores/km² = more competition within the same delivery radius = lower viability per store.")

# ═══════════════════════════════ TAB 3 ═══════════════════════════════════════
with tab3:
    st.markdown("### Score Breakdown — What's Driving Each City's ZVS?")

    radar_df = df[["City", "Demand_Score", "Income_Score", "Saturation_Score"]].copy()

    fig5 = go.Figure()
    categories = ["Demand Potential", "Income Headroom", "Supply Saturation (inv)"]
    colors_list = ["#2196F3", "#4CAF50", "#FF5722", "#9C27B0", "#FF9800"]

    for i, row in radar_df.iterrows():
        fig5.add_trace(go.Scatterpolar(
            r=[row["Demand_Score"], row["Income_Score"], row["Saturation_Score"]],
            theta=categories,
            fill="toself",
            name=row["City"],
            line_color=colors_list[i],
            opacity=0.6,
        ))

    fig5.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        height=450,
        margin=dict(l=40, r=40, t=40, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig5, use_container_width=True)

    st.markdown("#### Dimension Scores Table")
    breakdown = df[["City", "Demand_Score", "Income_Score", "Saturation_Score", "ZVS"]].copy()
    breakdown.columns = ["City", "Demand (40%)", "Income (30%)", "Saturation (30%)", "ZVS"]
    breakdown = breakdown.round(1)
    st.dataframe(breakdown, hide_index=True, use_container_width=True)

    with st.expander("📖 How is ZVS calculated?"):
        st.markdown(f"""
**Zone Viability Score (ZVS)** is a weighted composite of three dimensions:

| Dimension | Weight | What it measures |
|-----------|--------|-----------------|
| Demand Potential | {w_demand}% | Population density × Blended AOV — proxy for order volume potential |
| Income Headroom | {w_income}% | Average household income — proxy for repeat purchase rate & lower churn |
| Supply Saturation | {w_satur}% | Inverse of stores/km² — less competition = higher per-store viability |

Each dimension is **min-max normalised** to [0, 100] before weighting, so scores are relative across the 5 cities.  
Use the sidebar to adjust weights and see how the rankings shift.
        """)

# ═══════════════════════════════ TAB 4 ═══════════════════════════════════════
with tab4:
    st.markdown("### Per-Platform Deep Dive")

    selected_platform = st.radio(
        "Select Platform", ["Blinkit", "Zepto", "Instamart"], horizontal=True
    )

    pf_filtered = pf[pf["Platform"] == selected_platform].copy()
    pf_filtered = pf_filtered.sort_values("ZVS", ascending=False).reset_index(drop=True)

    col_p1, col_p2 = st.columns([3, 2])

    with col_p1:
        fig6 = px.bar(
            pf_filtered, x="ZVS", y="City", orientation="h",
            color="ZVS",
            color_continuous_scale=ZVS_COLORS,
            range_color=[0, 100],
            text="ZVS",
            title=f"{selected_platform} — Zone Viability Score by City",
            labels={"ZVS": "ZVS", "City": ""},
        )
        fig6.update_traces(
            marker_color=PLATFORM_COLORS[selected_platform],
            texttemplate="%{text}",
            textposition="outside",
        )
        fig6.update_layout(
            height=350, coloraxis_showscale=False,
            margin=dict(l=0, r=40, t=40, b=10),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig6, use_container_width=True)

    with col_p2:
        st.markdown(f"#### {selected_platform} Stats")
        aov_map = {"Blinkit": 525, "Zepto": 500, "Instamart": 720}
        store_col = f"{selected_platform}_Stores"
        st.metric("Average Order Value", f"₹{aov_map[selected_platform]}")
        st.metric("Total Stores (5 cities)", int(base[store_col].sum()))
        st.metric("Strongest Market", pf_filtered.iloc[0]["City"])
        st.metric("Weakest Market",   pf_filtered.iloc[-1]["City"])

    st.markdown("#### City-Level Comparison Across All Platforms")
    fig7 = px.bar(
        pf, x="City", y="ZVS", color="Platform",
        barmode="group",
        color_discrete_map=PLATFORM_COLORS,
        labels={"ZVS": "Zone Viability Score", "City": ""},
    )
    fig7.update_layout(
        height=380, margin=dict(l=0, r=0, t=10, b=10),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig7, use_container_width=True)

    st.info(
        "**Platform Insight:** Instamart leads on ZVS in Mumbai (89.5) due to its significantly "
        "higher AOV (₹720 vs ₹525/₹500), meaning each order generates more revenue per delivery. "
        "Zepto has the widest spread of stores in Mumbai (115) but lower AOV creates more "
        "pressure on per-store profitability. Blinkit's Delhi NCR dominance (300+ stores) "
        "is offset by geographic spread, pulling its ZVS to 37.5 despite market leadership."
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "Dark Store Economy Viability Analyzer · Built with Python, Pandas & Plotly · "
    "Data: Public company filings, NSSO/CMIE, Census 2011 · "
    "ZVS is a relative index across the 5 cities studied, not an absolute measure of profitability."
)

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np
import io
import base64
from datetime import datetime

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Churn Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  — dark industrial theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@700;800&family=Inter:wght@400;500;600&display=swap');

/* ── global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0d0f14;
    color: #e2e8f0;
}
.stApp { background: #0d0f14; }

/* ── header banner ── */
.hero-banner {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 32px 40px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(99,102,241,0.3) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(90deg, #818cf8, #c084fc, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    line-height: 1.1;
}
.hero-sub {
    color: #94a3b8;
    font-size: 0.9rem;
    margin-top: 8px;
    font-family: 'DM Mono', monospace;
}

/* ── KPI cards ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}
.kpi-card {
    background: #141720;
    border: 1px solid #1e2435;
    border-radius: 12px;
    padding: 20px 24px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s;
}
.kpi-card:hover { border-color: #6366f1; }
.kpi-card::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 0 0 12px 12px;
}
.kpi-card.purple::after { background: linear-gradient(90deg, #6366f1, #8b5cf6); }
.kpi-card.pink::after   { background: linear-gradient(90deg, #ec4899, #f43f5e); }
.kpi-card.teal::after   { background: linear-gradient(90deg, #14b8a6, #06b6d4); }
.kpi-card.amber::after  { background: linear-gradient(90deg, #f59e0b, #f97316); }
.kpi-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    color: #64748b;
    text-transform: uppercase;
}
.kpi-value {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 4px 0 0;
}
.kpi-delta {
    font-size: 0.78rem;
    color: #94a3b8;
    margin-top: 2px;
}

/* ── section headings ── */
.section-heading {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #e2e8f0;
    border-left: 3px solid #6366f1;
    padding-left: 12px;
    margin-bottom: 16px;
}

/* ── sidebar ── */
[data-testid="stSidebar"] {
    background: #0b0d12 !important;
    border-right: 1px solid #1e2435;
}
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
.sidebar-logo {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 800;
    color: #818cf8 !important;
    margin-bottom: 4px;
}
.sidebar-version {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #475569 !important;
    margin-bottom: 24px;
}

/* ── buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 8px 18px !important;
    transition: opacity 0.2s, transform 0.1s !important;
}
.stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── download button ── */
.stDownloadButton > button {
    background: #1e2435 !important;
    color: #818cf8 !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
}
.stDownloadButton > button:hover {
    background: #252d42 !important;
    border-color: #6366f1 !important;
}

/* ── selectbox / slider labels ── */
.stSelectbox label, .stSlider label, .stMultiSelect label {
    color: #94a3b8 !important;
    font-size: 0.8rem !important;
    font-family: 'DM Mono', monospace !important;
    letter-spacing: 0.05em !important;
}

/* ── dataframe ── */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* ── chart containers ── */
.chart-card {
    background: #141720;
    border: 1px solid #1e2435;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 8px;
}

/* ── alert / info ── */
.stAlert { border-radius: 10px !important; }

/* ── divider ── */
hr { border-color: #1e2435 !important; }

/* ── tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #141720;
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
    color: #64748b;
}
.stTabs [aria-selected="true"] {
    background: #1e2435 !important;
    color: #818cf8 !important;
}

/* ── scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0d0f14; }
::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
PALETTE = {
    "bg":       "#0d0f14",
    "card":     "#141720",
    "border":   "#1e2435",
    "purple":   "#6366f1",
    "violet":   "#8b5cf6",
    "pink":     "#ec4899",
    "teal":     "#14b8a6",
    "amber":    "#f59e0b",
    "text":     "#e2e8f0",
    "muted":    "#64748b",
}

def apply_chart_style(ax, fig, title=""):
    fig.patch.set_facecolor(PALETTE["card"])
    ax.set_facecolor(PALETTE["card"])
    ax.tick_params(colors=PALETTE["muted"], labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor(PALETTE["border"])
    ax.xaxis.label.set_color(PALETTE["muted"])
    ax.yaxis.label.set_color(PALETTE["muted"])
    if title:
        ax.set_title(title, color=PALETTE["text"], fontsize=11,
                     fontweight="bold", pad=12)
    ax.grid(axis="y", color=PALETTE["border"], linewidth=0.6, linestyle="--", alpha=0.7)
    ax.set_axisbelow(True)

def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=PALETTE["card"])
    buf.seek(0)
    return buf.read()

def df_to_csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")


# ─────────────────────────────────────────────
# LOAD & CLEAN DATA
# ─────────────────────────────────────────────
@st.cache_data
def load_data(path="data/churn.csv"):
    df = pd.read_csv(path)
    df.drop(columns=[c for c in ["RowNumber","CustomerId","Surname"] if c in df.columns],
            inplace=True)
    df["Churn_Label"] = df["Exited"].map({0: "Retained", 1: "Churned"})
    df["Age_Group"] = pd.cut(df["Age"], bins=[17,30,40,50,60,100],
                             labels=["18-30","31-40","41-50","51-60","60+"])
    df["Balance_Tier"] = pd.cut(df["Balance"],
                                bins=[-1, 0, 50000, 100000, 150000, 999999],
                                labels=["Zero","Low","Mid","High","Premium"])
    return df

raw_data = load_data()


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">⬡ ChurnIQ</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-version">v2.0 · Analytics Platform</div>', unsafe_allow_html=True)

    st.markdown("### 🎛️ Filters")

    gender = st.selectbox("Gender", ["All", "Male", "Female"])
    geography = st.multiselect("Geography", options=sorted(raw_data["Geography"].unique()),
                                default=sorted(raw_data["Geography"].unique()))
    age_range = st.slider("Age Range", int(raw_data["Age"].min()),
                          int(raw_data["Age"].max()),
                          (int(raw_data["Age"].min()), int(raw_data["Age"].max())))
    credit_range = st.slider("Credit Score Range",
                             int(raw_data["CreditScore"].min()),
                             int(raw_data["CreditScore"].max()),
                             (int(raw_data["CreditScore"].min()), int(raw_data["CreditScore"].max())))
    churn_filter = st.selectbox("Churn Status", ["All", "Churned Only", "Retained Only"])

    st.markdown("---")
    st.markdown("### 🎨 Chart Style")
    chart_color = st.selectbox("Accent Color",
                               ["Indigo/Violet", "Pink/Rose", "Teal/Cyan", "Amber/Orange"])
    color_map = {
        "Indigo/Violet": (PALETTE["purple"], PALETTE["violet"]),
        "Pink/Rose":     (PALETTE["pink"],   "#f43f5e"),
        "Teal/Cyan":     (PALETTE["teal"],   "#06b6d4"),
        "Amber/Orange":  (PALETTE["amber"],  "#f97316"),
    }
    C1, C2 = color_map[chart_color]

    st.markdown("---")
    st.caption("📅 " + datetime.now().strftime("%d %b %Y  %H:%M"))


# ─────────────────────────────────────────────
# APPLY FILTERS
# ─────────────────────────────────────────────
data = raw_data.copy()
if gender != "All":
    data = data[data["Gender"] == gender]
if geography:
    data = data[data["Geography"].isin(geography)]
data = data[(data["Age"] >= age_range[0]) & (data["Age"] <= age_range[1])]
data = data[(data["CreditScore"] >= credit_range[0]) & (data["CreditScore"] <= credit_range[1])]
if churn_filter == "Churned Only":
    data = data[data["Exited"] == 1]
elif churn_filter == "Retained Only":
    data = data[data["Exited"] == 0]

n = len(data)
if n == 0:
    st.warning("⚠️ No data matches the current filters. Please adjust the sidebar settings.")
    st.stop()


# ─────────────────────────────────────────────
# HERO BANNER
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
  <p class="hero-title">Customer Churn Intelligence</p>
  <p class="hero-sub">Real-time analysis · Filterable · Exportable</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# ACTION BUTTONS (top row)
# ─────────────────────────────────────────────
b1, b2, b3, b4, b5 = st.columns(5)

with b1:
    st.download_button(
        "⬇️ Export CSV",
        data=df_to_csv_bytes(data),
        file_name=f"churn_filtered_{datetime.now():%Y%m%d}.csv",
        mime="text/csv",
        use_container_width=True,
    )

with b2:
    if st.button("🔄 Reset Filters", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

with b3:
    show_raw = st.button("📋 Raw Data Table", use_container_width=True)

with b4:
    show_corr = st.button("🔗 Correlation Map", use_container_width=True)

with b5:
    show_summary = st.button("📑 Summary Stats", use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# KPI CARDS
# ─────────────────────────────────────────────
churn_rate   = data["Exited"].mean() * 100
avg_balance  = data["Balance"].mean()
avg_credit   = data["CreditScore"].mean()
avg_tenure   = data["Tenure"].mean()

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card purple">
    <div class="kpi-label">Total Customers</div>
    <div class="kpi-value">{n:,}</div>
    <div class="kpi-delta">filtered from {len(raw_data):,} total</div>
  </div>
  <div class="kpi-card pink">
    <div class="kpi-label">Churn Rate</div>
    <div class="kpi-value">{churn_rate:.1f}%</div>
    <div class="kpi-delta">{int(data['Exited'].sum()):,} customers churned</div>
  </div>
  <div class="kpi-card teal">
    <div class="kpi-label">Avg Balance</div>
    <div class="kpi-value">${avg_balance:,.0f}</div>
    <div class="kpi-delta">Avg tenure {avg_tenure:.1f} yrs</div>
  </div>
  <div class="kpi-card amber">
    <div class="kpi-label">Avg Credit Score</div>
    <div class="kpi-value">{avg_credit:.0f}</div>
    <div class="kpi-delta">Range {data['CreditScore'].min()}–{data['CreditScore'].max()}</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CONDITIONAL PANELS
# ─────────────────────────────────────────────
if show_raw:
    with st.expander("📋 Raw Data Table", expanded=True):
        st.dataframe(data.drop(columns=["Churn_Label","Age_Group","Balance_Tier"], errors="ignore"),
                     use_container_width=True, height=320)

if show_summary:
    with st.expander("📑 Summary Statistics", expanded=True):
        st.dataframe(data.describe().T.style.format("{:.2f}"), use_container_width=True)

if show_corr:
    with st.expander("🔗 Correlation Heatmap", expanded=True):
        num_cols = data.select_dtypes(include=np.number).columns.tolist()
        corr = data[num_cols].corr()
        fig_c, ax_c = plt.subplots(figsize=(9, 6))
        fig_c.patch.set_facecolor(PALETTE["card"])
        ax_c.set_facecolor(PALETTE["card"])
        cmap = sns.diverging_palette(240, 320, as_cmap=True)
        sns.heatmap(corr, annot=True, fmt=".2f", cmap=cmap, ax=ax_c,
                    linewidths=0.5, linecolor=PALETTE["border"],
                    annot_kws={"size": 8}, cbar_kws={"shrink": 0.8})
        ax_c.tick_params(colors=PALETTE["text"], labelsize=8)
        st.pyplot(fig_c)
        st.download_button("⬇️ Download Heatmap", fig_to_bytes(fig_c),
                           file_name="correlation_heatmap.png", mime="image/png")

st.markdown("---")


# ─────────────────────────────────────────────
# TABS FOR CHARTS
# ─────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📊 Distributions", "🎯 Churn Analysis", "🔍 Deep Dive"])


# ──── TAB 1 : Distributions ────
with tab1:
    col1, col2 = st.columns(2)

    # Age Distribution
    with col1:
        st.markdown('<div class="section-heading">Age Distribution</div>', unsafe_allow_html=True)
        fig1, ax1 = plt.subplots(figsize=(6, 3.5))
        sns.histplot(data["Age"], bins=30, kde=True, ax=ax1,
                     color=C1, alpha=0.75, line_kws={"linewidth": 2, "color": C2})
        apply_chart_style(ax1, fig1, "")
        ax1.set_xlabel("Age")
        ax1.set_ylabel("Count")
        st.pyplot(fig1)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig1),
                           file_name="age_distribution.png", mime="image/png",
                           key="dl_age")

    # Balance Distribution
    with col2:
        st.markdown('<div class="section-heading">Balance Distribution</div>', unsafe_allow_html=True)
        fig2, ax2 = plt.subplots(figsize=(6, 3.5))
        sns.histplot(data["Balance"], bins=30, kde=True, ax=ax2,
                     color=C2, alpha=0.75, line_kws={"linewidth": 2, "color": C1})
        apply_chart_style(ax2, fig2, "")
        ax2.set_xlabel("Balance ($)")
        ax2.set_ylabel("Count")
        st.pyplot(fig2)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig2),
                           file_name="balance_distribution.png", mime="image/png",
                           key="dl_bal")

    col3, col4 = st.columns(2)

    # Credit Score Distribution
    with col3:
        st.markdown('<div class="section-heading">Credit Score Distribution</div>', unsafe_allow_html=True)
        fig3, ax3 = plt.subplots(figsize=(6, 3.5))
        sns.histplot(data["CreditScore"], bins=30, kde=True, ax=ax3,
                     color=PALETTE["teal"], alpha=0.75,
                     line_kws={"linewidth": 2, "color": "#06b6d4"})
        apply_chart_style(ax3, fig3, "")
        ax3.set_xlabel("Credit Score")
        st.pyplot(fig3)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig3),
                           file_name="credit_distribution.png", mime="image/png",
                           key="dl_cred")

    # Tenure Distribution
    with col4:
        st.markdown('<div class="section-heading">Tenure Distribution</div>', unsafe_allow_html=True)
        fig4, ax4 = plt.subplots(figsize=(6, 3.5))
        sns.countplot(x="Tenure", data=data, ax=ax4, color=PALETTE["amber"],
                      order=sorted(data["Tenure"].unique()))
        apply_chart_style(ax4, fig4, "")
        ax4.set_xlabel("Tenure (years)")
        st.pyplot(fig4)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig4),
                           file_name="tenure_distribution.png", mime="image/png",
                           key="dl_ten")


# ──── TAB 2 : Churn Analysis ────
with tab2:
    col5, col6 = st.columns(2)

    # Churn Pie Chart
    with col5:
        st.markdown('<div class="section-heading">Churn Distribution</div>', unsafe_allow_html=True)
        churn_counts = data["Exited"].value_counts()
        fig5, ax5 = plt.subplots(figsize=(5, 4))
        fig5.patch.set_facecolor(PALETTE["card"])
        wedge_colors = [PALETTE["teal"], PALETTE["pink"]]
        wedges, texts, autotexts = ax5.pie(
            churn_counts, labels=["Retained", "Churned"],
            autopct="%1.1f%%", colors=wedge_colors,
            wedgeprops={"edgecolor": PALETTE["bg"], "linewidth": 3},
            startangle=140, pctdistance=0.78,
        )
        for t in texts:   t.set_color(PALETTE["muted"])
        for a in autotexts: a.set_color(PALETTE["text"]); a.set_fontweight("bold")
        ax5.set_facecolor(PALETTE["card"])
        st.pyplot(fig5)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig5),
                           file_name="churn_pie.png", mime="image/png", key="dl_pie")

    # Churn by Geography
    with col6:
        st.markdown('<div class="section-heading">Churn Rate by Geography</div>', unsafe_allow_html=True)
        geo_churn = data.groupby("Geography")["Exited"].mean().reset_index()
        geo_churn.columns = ["Geography", "Churn Rate"]
        fig6, ax6 = plt.subplots(figsize=(5, 4))
        bars = ax6.barh(geo_churn["Geography"], geo_churn["Churn Rate"] * 100,
                        color=[C1, C2, PALETTE["amber"]], edgecolor=PALETTE["border"],
                        linewidth=0.8, height=0.5)
        apply_chart_style(ax6, fig6, "")
        ax6.set_xlabel("Churn Rate (%)")
        ax6.grid(axis="x", color=PALETTE["border"], linewidth=0.6, linestyle="--")
        ax6.grid(axis="y", visible=False)
        for bar in bars:
            ax6.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                     f"{bar.get_width():.1f}%", va="center",
                     color=PALETTE["text"], fontsize=9)
        st.pyplot(fig6)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig6),
                           file_name="churn_geo.png", mime="image/png", key="dl_geo")

    col7, col8 = st.columns(2)

    # Age Group vs Churn
    with col7:
        st.markdown('<div class="section-heading">Churn Rate by Age Group</div>', unsafe_allow_html=True)
        age_churn = data.groupby("Age_Group", observed=True)["Exited"].mean().reset_index()
        fig7, ax7 = plt.subplots(figsize=(5, 3.5))
        ax7.bar(age_churn["Age_Group"].astype(str), age_churn["Exited"] * 100,
                color=[C1, C2, PALETTE["pink"], PALETTE["amber"], PALETTE["teal"]],
                edgecolor=PALETTE["border"], linewidth=0.8, width=0.6)
        apply_chart_style(ax7, fig7, "")
        ax7.set_xlabel("Age Group")
        ax7.set_ylabel("Churn Rate (%)")
        st.pyplot(fig7)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig7),
                           file_name="churn_age.png", mime="image/png", key="dl_agec")

    # Balance Tier vs Churn
    with col8:
        st.markdown('<div class="section-heading">Churn Rate by Balance Tier</div>', unsafe_allow_html=True)
        bal_churn = data.groupby("Balance_Tier", observed=True)["Exited"].mean().reset_index()
        fig8, ax8 = plt.subplots(figsize=(5, 3.5))
        ax8.bar(bal_churn["Balance_Tier"].astype(str), bal_churn["Exited"] * 100,
                color=[C2, C1, PALETTE["teal"], PALETTE["pink"], PALETTE["amber"]],
                edgecolor=PALETTE["border"], linewidth=0.8, width=0.6)
        apply_chart_style(ax8, fig8, "")
        ax8.set_xlabel("Balance Tier")
        ax8.set_ylabel("Churn Rate (%)")
        st.pyplot(fig8)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig8),
                           file_name="churn_balance.png", mime="image/png", key="dl_balc")


# ──── TAB 3 : Deep Dive ────
with tab3:
    col9, col10 = st.columns(2)

    # Scatter: Age vs Balance
    with col9:
        st.markdown('<div class="section-heading">Age vs Balance (by Churn)</div>', unsafe_allow_html=True)
        fig9, ax9 = plt.subplots(figsize=(6, 4))
        retained = data[data["Exited"] == 0]
        churned  = data[data["Exited"] == 1]
        ax9.scatter(retained["Age"], retained["Balance"], alpha=0.35, s=18,
                    color=PALETTE["teal"], label="Retained")
        ax9.scatter(churned["Age"], churned["Balance"], alpha=0.55, s=18,
                    color=PALETTE["pink"], label="Churned")
        apply_chart_style(ax9, fig9, "")
        ax9.set_xlabel("Age")
        ax9.set_ylabel("Balance ($)")
        legend = ax9.legend(facecolor=PALETTE["card"], edgecolor=PALETTE["border"],
                            labelcolor=PALETTE["text"], fontsize=9)
        st.pyplot(fig9)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig9),
                           file_name="scatter_age_balance.png", mime="image/png",
                           key="dl_scat")

    # Box: Credit Score by Churn
    with col10:
        st.markdown('<div class="section-heading">Credit Score by Churn Status</div>', unsafe_allow_html=True)
        fig10, ax10 = plt.subplots(figsize=(6, 4))
        bp = ax10.boxplot(
            [retained["CreditScore"].dropna(), churned["CreditScore"].dropna()],
            labels=["Retained", "Churned"],
            patch_artist=True,
            medianprops={"color": PALETTE["amber"], "linewidth": 2},
            whiskerprops={"color": PALETTE["muted"]},
            capprops={"color": PALETTE["muted"]},
            flierprops={"markerfacecolor": PALETTE["muted"], "markersize": 3, "alpha": 0.5},
        )
        bp["boxes"][0].set_facecolor(PALETTE["teal"] + "55")
        bp["boxes"][1].set_facecolor(PALETTE["pink"] + "55")
        bp["boxes"][0].set_edgecolor(PALETTE["teal"])
        bp["boxes"][1].set_edgecolor(PALETTE["pink"])
        apply_chart_style(ax10, fig10, "")
        ax10.set_ylabel("Credit Score")
        st.pyplot(fig10)
        st.download_button("⬇️ Save Chart", fig_to_bytes(fig10),
                           file_name="credit_boxplot.png", mime="image/png",
                           key="dl_box")

    # Products Count by Churn
    st.markdown('<div class="section-heading">Products Held vs Churn Rate</div>',
                unsafe_allow_html=True)
    prod_churn = data.groupby("NumOfProducts")["Exited"].agg(["mean","count"]).reset_index()
    prod_churn.columns = ["Num Products", "Churn Rate", "Count"]

    fig11, ax11 = plt.subplots(figsize=(8, 3))
    ax11b = ax11.twinx()
    ax11.bar(prod_churn["Num Products"].astype(str), prod_churn["Churn Rate"] * 100,
             color=C1, alpha=0.8, width=0.5, label="Churn Rate %")
    ax11b.plot(prod_churn["Num Products"].astype(str), prod_churn["Count"],
               color=PALETTE["amber"], marker="o", linewidth=2, markersize=6,
               label="Customer Count")
    apply_chart_style(ax11, fig11, "")
    ax11.set_xlabel("Number of Products")
    ax11.set_ylabel("Churn Rate (%)", color=C1)
    ax11b.set_ylabel("Count", color=PALETTE["amber"])
    ax11b.tick_params(colors=PALETTE["muted"], labelsize=9)
    ax11b.set_facecolor(PALETTE["card"])
    ax11b.spines["right"].set_edgecolor(PALETTE["border"])
    handles = [mpatches.Patch(color=C1, label="Churn Rate %"),
               mpatches.Patch(color=PALETTE["amber"], label="Customer Count")]
    ax11.legend(handles=handles, facecolor=PALETTE["card"],
                edgecolor=PALETTE["border"], labelcolor=PALETTE["text"], fontsize=9)
    st.pyplot(fig11)
    st.download_button("⬇️ Save Chart", fig_to_bytes(fig11),
                       file_name="products_churn.png", mime="image/png", key="dl_prod")


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p style="text-align:center; color:#334155; font-size:0.75rem; '
    'font-family:\'DM Mono\',monospace;">ChurnIQ · Customer Analytics Platform · '
    + datetime.now().strftime("%Y") + '</p>',
    unsafe_allow_html=True
)
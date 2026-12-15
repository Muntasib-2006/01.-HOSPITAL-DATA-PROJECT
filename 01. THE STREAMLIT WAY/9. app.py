import sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
import os
import pandas as pd
import streamlit as st
import matplotlib
matplotlib.use("Agg")  # headless-safe backend for Streamlit Cloud / servers
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Hospital Emergency Admissions Intelligence Studio | Streamlit Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main { background-color: #060a14; color: #f8fafc; }
    .stApp { background-color: #060a14; }
    .metric-card {
        background: rgba(16, 26, 51, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.2);
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    .metric-title { font-size: 0.8rem; font-weight: 700; text-transform: uppercase; color: #94a3b8; }
    .metric-value { font-size: 1.8rem; font-weight: 800; color: #38bdf8; margin-top: 4px; }
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #10b981, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
CLEANED_CSV = os.path.join(PROJECT_DIR, "3. Cleaned_Hospital_Data.csv")


@st.cache_data
def load_data():
    return pd.read_csv(CLEANED_CSV)


df_master = load_data()

st.sidebar.markdown("## 🔍 Global Slicers & Filters")
st.sidebar.caption(f"Explore {len(df_master):,} validated records:")

cat_col_name = "Department"
if cat_col_name in df_master.columns:
    unique_cats = sorted(df_master[cat_col_name].dropna().unique())
    selected_cats = st.sidebar.multiselect("Select Category:", unique_cats, default=unique_cats)
    filtered_df = df_master[df_master[cat_col_name].isin(selected_cats)]
else:
    filtered_df = df_master

st.markdown('<div class="main-header">Hospital Emergency Admissions Intelligence Studio</div>', unsafe_allow_html=True)
st.caption("Live Real-Time Intelligence Stream • Streamlit Framework")

# ---------------------------------------------------------------------------
# KPI cards — every value is computed from the filtered cohort.
# ---------------------------------------------------------------------------
total_records = len(filtered_df)

if "Is_Admitted_Flag" in filtered_df.columns:
    admitted_count = int((filtered_df["Is_Admitted_Flag"] == 1).sum())
else:
    admitted_count = 0
admit_rate = (admitted_count / total_records * 100) if total_records else 0.0

if "Wait_Time_Minutes" in filtered_df.columns and total_records:
    avg_wait = float(filtered_df["Wait_Time_Minutes"].mean())
else:
    avg_wait = 0.0

total_cells = filtered_df.shape[0] * filtered_df.shape[1]
missing_cells = int(filtered_df.isna().sum().sum())
data_health = (100.0 * (1 - missing_cells / total_cells)) if total_cells else 0.0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Total Records", f"{total_records:,}")
with c2:
    st.metric("Admitted", f"{admitted_count:,}", delta=f"{admit_rate:.1f}% rate", delta_color="off")
with c3:
    st.metric("Avg Wait", f"{avg_wait:,.1f} min" if total_records else "N/A")
with c4:
    st.metric("Data Health", f"{data_health:.1f}%", delta=f"{missing_cells:,} blank cells", delta_color="off")

if "Satisfaction_Score" in filtered_df.columns:
    scored = int(filtered_df["Satisfaction_Score"].notna().sum())
    st.caption(
        f"Data Health is field-level completeness across the current cohort. "
        f"Satisfaction was scored in {scored:,} of {total_records:,} records."
    )

st.divider()

col_left, col_right = st.columns(2)
with col_left:
    st.subheader(f"📊 Distribution by {cat_col_name}")
    if cat_col_name in filtered_df.columns and not filtered_df.empty:
        fig, ax = plt.subplots(figsize=(6, 4))
        counts = filtered_df[cat_col_name].value_counts().head(8)
        ax.bar(counts.index.astype(str), counts.values, color="#38bdf8", edgecolor="#0f172a")
        ax.tick_params(axis='x', rotation=35)
        st.pyplot(fig)
        plt.close(fig)

with col_right:
    st.subheader("📈 Age Metric Spread")
    if "Age" in filtered_df.columns and not filtered_df.empty:
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        ax2.hist(filtered_df["Age"].dropna(), bins=20, color="#10b981", edgecolor="#0f172a")
        st.pyplot(fig2)
        plt.close(fig2)

st.subheader("📋 Filtered Cohort Data Grid")
st.dataframe(filtered_df.head(100), width="stretch")

import streamlit as st
import pandas as pd
# --- DESIGN ONLY - Black + Gold, does not delete your work ---
st.markdown("""
<style>
.stApp { background-color: #0B0B0F; }
h1, h2, h3 { color: #FFFDD0 !important; }
[data-testid="stSidebar"] { background-color: #0B0B0F !important; border-right: 1px solid #D4AF37; }
</style>
""", unsafe_allow_html=True)
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
st.markdown(f"""
<style>
.block-container {{
    width: 100% !important;
    max-width: 100% !important;
    height: auto !important;
    min-height: 0px !important;
    background: rgba(0,0,0,0.55) !important;
    border: none !important;
    border-radius: 0px !important;
    box-shadow: none !important;
    padding: 20px 30px !important;
    margin-top: 0px !important;
    display: block !important;
}}
</style>
""", unsafe_allow_html=True)


st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("🌍 Earthquake Dashboard")
st.caption("500 real earthquakes • Grouped by magnitude type • Average magnitude 3.7")
st.divider()
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c not in ["row_id", "id"]]
default_cat = text_columns.index("mag_type") if "mag_type" in text_columns else 0
default_val = number_columns.index("mag") if "mag" in number_columns else 0



category = st.sidebar.selectbox("Group by (text column)", text_columns, index=default_cat)
value = st.sidebar.selectbox("Measure (number column)", number_columns, index=default_val)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()
# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())
#st.subheader(f"Every row: {value}")
#st.line_chart(df[value].reset_index(drop=True))
# --- EXTRA: Gold World Map + Seismograph - for design, like the picture ---

import plotly.express as px
import numpy as np

st.markdown("### 🗺️ Gold World Map - Epicentre")

# Use your real filtered data, not a CSV
df_map = df_filtered.copy() if 'df_filtered' in locals() else df.copy()

# Check if your data actually has lat / lon columns
lat_col = "latitude" if "latitude" in df_map.columns else "lat" if "lat" in df_map.columns else None
lon_col = "longitude" if "longitude" in df_map.columns else "lon" if "lon" in df_map.columns else None

if lat_col and lon_col:
    col_map, col_seis = st.columns([2, 1])
    with col_map:
        fig = px.scatter_geo(df_map, lat=lat_col, lon=lon_col,
            size="mag" if "mag" in df_map.columns else None,
            color="mag" if "mag" in df_map.columns else None,
            projection="natural earth",
            color_continuous_scale=["#D4AF37", "#FFFDD0"])
        fig.update_geos(showland=True, landcolor="#1A1A1E",
            showocean=True, oceancolor="#0B0B0F",
            showcountries=True, countrycolor="#D4AF37")
        fig.update_layout(paper_bgcolor="#0B0B0F", plot_bgcolor="#0B0B0F",
            font_color="#FFFDD0", height=450)
        st.plotly_chart(fig, use_container_width=True)
    with col_seis:
        st.markdown("### 📈 Seismograph")
        x = np.arange(0, 200)
        y = np.sin(x/3) * np.exp(-abs(x-100)/60) * 10
        st.line_chart(pd.DataFrame({"time": x, "wave": y}), x="time", y="wave", color="#D4AF37")
else:
    st.info("Map needs latitude / longitude columns - seismograph still below.")
    x = np.arange(0, 200)
    y = np.sin(x/3) * np.exp(-abs(x-100)/60) * 10
    st.line_chart(pd.DataFrame({"time": x, "wave": y}), x="time", y="wave", color="#D4AF37")
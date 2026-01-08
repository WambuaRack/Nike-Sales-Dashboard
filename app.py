import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Nike Sales Performance Dashboard",
    page_icon="https://upload.wikimedia.org/wikipedia/commons/a/a6/Logo_NIKE.svg",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={'About': "Nike Sales Executive Dashboard\nPowered by Streamlit"}
)

# ---------------- STYLING ----------------
st.markdown("""
    <style>
    
    h1, h2, h3 { font-weight: 600 !important; color: #111111; }
    .stCaption { color: #555555; font-size: 0.95rem; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background-color: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border: 1px solid #eaeaea;
    }
    div[data-testid="metric-container"] label { font-size: 0.9rem !important; color: #666666 !important; }
    div[data-testid="metric-container"] p { font-size: 1.8rem !important; font-weight: 700 !important; color: #111111 !important; }

    /* Sidebar */
    section[data-testid="stSidebar"] { background-color: #111111; color: white; }
    .css-1v3fvcr, .css-1d391kg { color: white; }
    </style>
""", unsafe_allow_html=True)

# ---------------- DATA LOADING ----------------
@st.cache_data(ttl=3600)
def load_data():
    df = pd.read_csv("Nike_Sales_Cleaned.csv")
    df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')
    df = df.dropna(subset=['Order_Date', 'Revenue', 'Profit', 'Units_Sold']).reset_index(drop=True)

    numeric_cols = ['Revenue', 'Profit', 'Units_Sold', 'Discount_Applied']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

df = load_data()
if df.empty:
    st.warning("No data available.")
    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/a/a6/Logo_NIKE.svg", width=100)
st.sidebar.markdown("<h2 style='color:white; text-align:center;'>Nike Sales Dashboard</h2>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Date filter
min_date = df['Order_Date'].dt.date.min()
max_date = df['Order_Date'].dt.date.max()
default_start = max_date - timedelta(days=365)
default_end = max_date

date_range = st.sidebar.date_input("Analysis Period", value=[default_start, default_end], min_value=min_date, max_value=max_date)

# Region & Gender filter
st.sidebar.markdown("Filters")
regions = ["All Regions"] + sorted(df['Region'].unique())
selected_region = st.sidebar.selectbox("Region", regions)
genders = ["All Segments"] + sorted(df['Gender_Category'].unique())
selected_gender = st.sidebar.selectbox("Consumer Segment", genders)

# ---------------- FILTERING ----------------
start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
filtered_df = df[(df['Order_Date'] >= start_date) & (df['Order_Date'] <= end_date)]
if selected_region != "All Regions":
    filtered_df = filtered_df[filtered_df['Region'] == selected_region]
if selected_gender != "All Segments":
    filtered_df = filtered_df[filtered_df['Gender_Category'] == selected_gender]

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# Previous period for delta
period_days = (end_date - start_date).days
prev_start = start_date - timedelta(days=period_days + 1)
prev_end = start_date - timedelta(days=1)
prev_df = df[(df['Order_Date'] >= prev_start) & (df['Order_Date'] <= prev_end)]
if selected_region != "All Regions":
    prev_df = prev_df[prev_df['Region'] == selected_region]
if selected_gender != "All Segments":
    prev_df = prev_df[prev_df['Gender_Category'] == selected_gender]

# ---------------- KPIs ----------------
def calculate_kpis(data):
    return {
        'revenue': data['Revenue'].sum(),
        'units': data['Units_Sold'].sum(),
        'profit': data['Profit'].sum(),
        'avg_discount': data['Discount_Applied'].mean() if 'Discount_Applied' in data.columns else 0
    }

current_kpis = calculate_kpis(filtered_df)
previous_kpis = calculate_kpis(prev_df) if not prev_df.empty else {k: 0 for k in current_kpis}

def calc_delta(current, previous):
    return ((current - previous) / previous * 100) if previous > 0 else None

revenue_delta = calc_delta(current_kpis['revenue'], previous_kpis['revenue'])
units_delta = calc_delta(current_kpis['units'], previous_kpis['units'])
profit_delta = calc_delta(current_kpis['profit'], previous_kpis['profit'])

def format_delta(delta):
    if delta is None:
        return "N/A"
    return f"{delta:+.1f}%" if delta >= 0 else f"{delta:.1f}%"

# ---------------- HEADER ----------------
col_title, col_time = st.columns([3, 1])
with col_title:
    st.markdown("# Nike Global Sales Performance")
    st.caption(f"Period: {start_date.strftime('%b %d, %Y')} – {end_date.strftime('%b %d, %Y')}")
with col_time:
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

st.markdown("---")

# ---------------- KPI CARDS ----------------
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Total Revenue", f"${current_kpis['revenue']:,.0f}", format_delta(revenue_delta))
kpi2.metric("Units Sold", f"{current_kpis['units']:,.0f}", format_delta(units_delta))
kpi3.metric("Net Profit", f"${current_kpis['profit']:,.0f}", format_delta(profit_delta))
kpi4.metric("Average Discount", f"{current_kpis['avg_discount']:.1f}%", delta=None)

# ---------------- CHARTS ----------------
nike_red = "#E11D3F"
nike_gray = "#666666"

chart1, chart2 = st.columns([2, 1])

with chart1:
    st.subheader("Revenue Trend Over Time")
    daily_revenue = filtered_df.groupby('Order_Date')['Revenue'].sum().reset_index()
    fig_line = px.area(daily_revenue, x='Order_Date', y='Revenue',
                       template="plotly_white",
                       color_discrete_sequence=[nike_red],
                       hover_data={'Revenue': ':,.0f'})
    fig_line.update_traces(fill='tonexty', opacity=0.7, line=dict(width=3))
    fig_line.update_layout(hovermode='x unified', margin=dict(l=20, r=20, t=40, b=20), height=450)
    st.plotly_chart(fig_line, use_container_width=True, theme=None)

with chart2:
    st.subheader("Revenue by Region")
    region_rev = filtered_df.groupby('Region')['Revenue'].sum().sort_values(ascending=True).reset_index()
    fig_bar = px.bar(region_rev, x='Revenue', y='Region', orientation='h',
                     template="plotly_white",
                     color_discrete_sequence=[nike_red],
                     hover_data={'Revenue': ':,.0f'})
    fig_bar.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=450, showlegend=False)
    st.plotly_chart(fig_bar, use_container_width=True, theme=None)

# ---------------- Product Bubble Chart ----------------
st.subheader("Product Performance Matrix")
prod_perf = filtered_df.groupby('Product_Name').agg({
    'Revenue': 'sum', 'Profit': 'sum', 'Units_Sold': 'sum'
}).reset_index()
prod_perf['Units_Sold_Pos'] = prod_perf['Units_Sold'].clip(lower=1)  # avoid zero/negative size
prod_perf['Size_Normalized'] = (prod_perf['Units_Sold_Pos'] / prod_perf['Units_Sold_Pos'].max()) * 100

fig_bubble = px.scatter(prod_perf, x='Revenue', y='Profit', size='Size_Normalized',
                        hover_name='Product_Name',
                        hover_data={'Units_Sold': True, 'Revenue': ':,.0f', 'Profit': ':,.0f'},
                        template="plotly_white",
                        color='Units_Sold', color_continuous_scale=[nike_gray, nike_red])
fig_bubble.update_layout(height=550, margin=dict(t=40), coloraxis_colorbar=dict(title="Units Sold"))
st.plotly_chart(fig_bubble, use_container_width=True, theme=None)

# ---------------- TOP PRODUCTS & REGIONS ----------------
st.subheader("Top Products and Regions")
top_products = filtered_df.groupby('Product_Name')['Revenue'].sum().sort_values(ascending=False).head(5).reset_index()
top_regions = filtered_df.groupby('Region')['Revenue'].sum().sort_values(ascending=False).head(5).reset_index()

col_tp, col_tr = st.columns(2)
with col_tp:
    st.markdown("**Top Products by Revenue**")
    st.table(top_products.rename(columns={'Product_Name': 'Product', 'Revenue': 'Revenue ($)'}).style.format({'Revenue ($)': "{:,.0f}"}))
with col_tr:
    st.markdown("**Top Regions by Revenue**")
    st.table(top_regions.rename(columns={'Region': 'Region', 'Revenue': 'Revenue ($)'}).style.format({'Revenue ($)': "{:,.0f}"}))

# ---------------- DATA TABLE & EXPORT ----------------
with st.expander("View Detailed Transaction Data", expanded=False):
    st.dataframe(filtered_df.drop(columns=['index'], errors='ignore'), use_container_width=True, hide_index=True)
    csv_data = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button("Download Report as CSV",
                       data=csv_data,
                       file_name=f"nike_sales_report_{datetime.now().strftime('%Y%m%d')}.csv",
                       mime="text/csv", use_container_width=True)

# ---------------- FOOTER ----------------
st.markdown("---")
st.markdown("<p style='text-align: center; color: #888888; font-size: 0.9rem;'>Nike Sales Performance Dashboard | Confidential & Proprietary</p>", unsafe_allow_html=True)

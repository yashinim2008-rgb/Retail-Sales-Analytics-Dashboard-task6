
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Business Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Business Performance Analytics Dashboard")
st.caption("Interactive business insights and sales analysis")

# Load dataset
df = pd.read_csv("retail_sales_dataset.csv")
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
df = df.dropna(subset=['Date'])

# Sidebar filters
st.sidebar.header("Dashboard Filters")

categories = ["All"] + sorted(df['Product Category'].dropna().unique().tolist())

selected_category = st.sidebar.selectbox(
    "Select Product Category",
    categories
)

min_date = df['Date'].min().date()
max_date = df['Date'].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter data
filtered_df = df.copy()

if selected_category != "All":
    filtered_df = filtered_df[
        filtered_df['Product Category'] == selected_category
    ]

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df['Date'].dt.date >= date_range[0]) &
        (filtered_df['Date'].dt.date <= date_range[1])
    ]

# KPI calculations
total_sales = filtered_df['Total Amount'].sum()
total_orders = filtered_df['Transaction ID'].nunique()
total_customers = filtered_df['Customer ID'].nunique()
avg_order_value = (
    total_sales / total_orders if total_orders > 0 else 0
)

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{total_sales:,.2f}")
col2.metric("Total Orders", f"{total_orders:,}")
col3.metric("Total Customers", f"{total_customers:,}")
col4.metric("Average Order Value", f"₹{avg_order_value:,.2f}")

st.divider()

# Monthly sales trend
st.subheader("Monthly Sales Trend")

filtered_df['Month'] = filtered_df['Date'].dt.to_period('M').astype(str)

monthly_data = filtered_df.groupby(
    'Month', as_index=False
)['Total Amount'].sum()

fig1 = px.line(
    monthly_data,
    x='Month',
    y='Total Amount',
    markers=True,
    template='plotly_dark',
    title='Monthly Revenue'
)

st.plotly_chart(fig1, use_container_width=True)

# Category and gender charts
col1, col2 = st.columns(2)

with col1:
    category_data = filtered_df.groupby(
        'Product Category', as_index=False
    )['Total Amount'].sum()

    fig2 = px.bar(
        category_data,
        x='Product Category',
        y='Total Amount',
        color='Product Category',
        template='plotly_dark',
        title='Sales by Category'
    )

    st.plotly_chart(fig2, use_container_width=True)

with col2:
    gender_data = filtered_df.groupby(
        'Gender', as_index=False
    )['Total Amount'].sum()

    fig3 = px.pie(
        gender_data,
        names='Gender',
        values='Total Amount',
        hole=0.4,
        template='plotly_dark',
        title='Sales by Gender'
    )

    st.plotly_chart(fig3, use_container_width=True)

# Data table
st.subheader("Filtered Sales Records")
st.dataframe(filtered_df, use_container_width=True)

st.success("Dashboard generated successfully!")

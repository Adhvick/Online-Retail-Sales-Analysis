import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Online Retail Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Online Retail Sales Dashboard")
st.markdown("Sales analysis and business insights from the Online Retail dataset.")


# =====================================
# 2. LOAD DATA
# =====================================

@st.cache_data
def load_data():
    return pd.read_excel("Online Retail.xlsx")


try:
    df = load_data()
except FileNotFoundError:
    st.error("Online Retail.xlsx was not found. Place it in the same folder as app.py.")
    st.stop()
except Exception as e:
    st.error(f"Unable to load the Excel file: {e}")
    st.stop()


# =====================================
# 3. CHECK REQUIRED COLUMNS
# =====================================

required_columns = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()


# =====================================
# 4. DATA CLEANING
# =====================================

df = df.drop_duplicates().copy()

df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
df["CustomerID"] = pd.to_numeric(df["CustomerID"], errors="coerce")

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "InvoiceNo",
        "StockCode",
        "Quantity",
        "InvoiceDate",
        "UnitPrice"
    ]
).copy()

# Remove cancelled invoices
df = df[
    ~df["InvoiceNo"].astype(str).str.startswith("C")
].copy()

# Remove invalid quantities and prices
df = df[
    (df["Quantity"] > 0) &
    (df["UnitPrice"] > 0)
].copy()

# Clean text columns
df["Description"] = df["Description"].fillna("Unknown")
df["Country"] = df["Country"].fillna("Unknown")

# Calculate revenue
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# Extract date information
df["Year"] = df["InvoiceDate"].dt.year
df["Month"] = df["InvoiceDate"].dt.month
df["MonthName"] = df["InvoiceDate"].dt.strftime("%b")
df["YearMonth"] = df["InvoiceDate"].dt.strftime("%Y-%m")
df["Hour"] = df["InvoiceDate"].dt.hour
df["DayOfWeek"] = df["InvoiceDate"].dt.day_name()

if df.empty:
    st.error("No valid sales records remain after data cleaning.")
    st.stop()


# =====================================
# 5. SIDEBAR FILTERS
# =====================================

st.sidebar.header("Dashboard Filters")

countries = sorted(df["Country"].unique())

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=countries,
    default=countries
)

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = selected_dates[0]
    end_date = selected_dates[0]

filtered_df = df[
    (df["Country"].isin(selected_countries)) &
    (df["InvoiceDate"].dt.date >= start_date) &
    (df["InvoiceDate"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No sales records found for the selected filters.")
    st.stop()


# =====================================
# 6. KEY PERFORMANCE INDICATORS
# =====================================

total_revenue = filtered_df["Revenue"].sum()

total_orders = filtered_df["InvoiceNo"].nunique()

total_customers = filtered_df["CustomerID"].nunique()

total_products = filtered_df["StockCode"].nunique()

total_units = filtered_df["Quantity"].sum()

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0 else 0
)

sales_records = len(filtered_df)


st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"£{total_revenue:,.2f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col4.metric(
    "Total Products",
    f"{total_products:,}"
)


col5, col6, col7 = st.columns(3)

col5.metric(
    "Units Sold",
    f"{total_units:,.0f}"
)

col6.metric(
    "Average Order Value",
    f"£{average_order_value:,.2f}"
)

col7.metric(
    "Sales Records",
    f"{sales_records:,}"
)


st.divider()


# =====================================
# 7. MONTHLY REVENUE TREND
# =====================================

st.subheader("Monthly Revenue Trend")

monthly_revenue = (
    filtered_df.groupby("YearMonth")["Revenue"]
    .sum()
    .sort_index()
)

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    monthly_revenue.index,
    monthly_revenue.values,
    marker="o",
    linewidth=2
)

ax.set_title("Monthly Revenue")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (£)")
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.3)

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


st.divider()


# =====================================
# 8. TOP 10 PRODUCTS BY REVENUE
# =====================================

st.subheader("Top 10 Products by Revenue")

top_products = (
    filtered_df.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(12, 6))

top_products.sort_values().plot(
    kind="barh",
    ax=ax
)

ax.set_title("Top 10 Products")
ax.set_xlabel("Revenue (£)")
ax.set_ylabel("Product")

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


st.divider()


# =====================================
# 9. COUNTRY REVENUE ANALYSIS
# =====================================

st.subheader("Revenue by Country")

country_revenue = (
    filtered_df.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

fig, ax = plt.subplots(figsize=(12, 6))

country_revenue.head(10).sort_values().plot(
    kind="barh",
    ax=ax
)

ax.set_title("Top 10 Countries by Revenue")
ax.set_xlabel("Revenue (£)")
ax.set_ylabel("Country")

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)

st.write("Country Revenue Summary")

st.dataframe(
    country_revenue.reset_index().rename(
        columns={"Revenue": "Total Revenue"}
    ),
    use_container_width=True
)


st.divider()


# =====================================
# 10. CUSTOMER ANALYSIS
# =====================================

st.subheader("Customer Analysis")

customer_data = filtered_df.dropna(
    subset=["CustomerID"]
).copy()

customer_orders = (
    customer_data.groupby("CustomerID")["InvoiceNo"]
    .nunique()
)

repeat_customers = (customer_orders > 1).sum()
one_time_customers = (customer_orders == 1).sum()

col1, col2 = st.columns(2)

col1.metric(
    "Repeat Customers",
    f"{repeat_customers:,}"
)

col2.metric(
    "One-Time Customers",
    f"{one_time_customers:,}"
)


# Repeat vs One-Time Customer Chart

fig, ax = plt.subplots(figsize=(7, 5))

ax.pie(
    [repeat_customers, one_time_customers],
    labels=["Repeat Customers", "One-Time Customers"],
    autopct="%1.1f%%",
    startangle=90
)

ax.set_title("Customer Retention Overview")

st.pyplot(fig)
plt.close(fig)


# =====================================
# 11. TOP 10 CUSTOMERS
# =====================================

st.subheader("Top 10 Customers by Revenue")

top_customers = (
    customer_data.groupby("CustomerID")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(12, 6))

top_customers.sort_values().plot(
    kind="barh",
    ax=ax
)

ax.set_title("Top 10 Customers")
ax.set_xlabel("Revenue (£)")
ax.set_ylabel("Customer ID")

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


st.divider()


# =====================================
# 12. HOURLY SALES ANALYSIS
# =====================================

st.subheader("Hourly Sales Analysis")

hourly_sales = (
    filtered_df.groupby("Hour")["Revenue"]
    .sum()
    .reindex(range(24), fill_value=0)
)

fig, ax = plt.subplots(figsize=(12, 5))

ax.bar(
    hourly_sales.index,
    hourly_sales.values
)

ax.set_title("Revenue by Hour of Day")
ax.set_xlabel("Hour")
ax.set_ylabel("Revenue (£)")
ax.set_xticks(range(24))
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


st.divider()


# =====================================
# 13. RAW DATA VIEW
# =====================================

st.subheader("Explore Sales Data")

st.write(
    "View the cleaned transaction records used in this dashboard."
)

st.dataframe(
    filtered_df,
    use_container_width=True
)


# =====================================
# 14. DOWNLOAD CLEANED SALES DATA
# =====================================

st.subheader("Download Reports")

cleaned_csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Cleaned Sales Data",
    data=cleaned_csv,
    file_name="cleaned_sales_data.csv",
    mime="text/csv"
)


# =====================================
# 15. CUSTOMER REPORT DOWNLOAD
# =====================================

customer_report = (
    customer_data.groupby("CustomerID")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalQuantity=("Quantity", "sum")
    )
    .reset_index()
    .sort_values("TotalRevenue", ascending=False)
)

customer_csv = customer_report.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Customer Report",
    data=customer_csv,
    file_name="customer_report.csv",
    mime="text/csv"
)


# =====================================
# 16. FOOTER
# =====================================

st.divider()

st.markdown(
    """
    <div style="text-align: center;">
        <p>Online Retail Sales Dashboard</p>
        <p>Built with Python, Streamlit, Pandas, NumPy and Matplotlib</p>
    </div>
    """,
    unsafe_allow_html=True
)
import streamlit as st
import pandas as pd
from datetime import datetime
import yfinance as yf
import requests

# Page configuration
st.set_page_config(
    page_title="Luxury Retail Financial Dashboard",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and description
st.title("💎 Luxury Retail Companies Financial Dashboard")
st.markdown("**Top 5 Luxury Retail Companies - Latest Financial Metrics**")
st.markdown("---")

# Company configurations with ticker symbols
COMPANIES = {
    "LVMH": {
        "name": "LVMH Moët Hennessy Louis Vuitton",
        "ticker": "MC.PA",
        "exchange": "Euronext Paris",
        "currency": "EUR"
    },
    "Hermès": {
        "name": "Hermès International",
        "ticker": "RMS.PA",
        "exchange": "Euronext Paris",
        "currency": "EUR"
    },
    "Richemont": {
        "name": "Compagnie Financière Richemont",
        "ticker": "CFR.SW",
        "exchange": "SIX Swiss Exchange",
        "currency": "CHF"
    },
    "Watches of Switzerland": {
        "name": "Watches of Switzerland Group",
        "ticker": "WOSG.L",
        "exchange": "London Stock Exchange",
        "currency": "GBP"
    },
    "The Hour Glass": {
        "name": "The Hour Glass Limited",
        "ticker": "AGS.SI",
        "exchange": "Singapore Exchange",
        "currency": "SGD"
    }
}

# Manual data for companies (fallback/supplement to API data)
MANUAL_DATA = {
    "Watches of Switzerland": {
        "Revenue": 1652000000,  # GBP millions
        "EBITDA": 150000000,
        "PBT": None,
        "PAT": None,
        "Free_Cash_Flow": 98000000,
        "Period": "FY25 (52 weeks to April 27, 2025)",
        "Store_Count": 194,
        "Same_Store_Sales": "-6%",
        "Geographic_Mix": "UK: 45%, US: 55%",
        "Gross_Margin": "27.2%",
        "Operating_Margin": "9.1%"
    },
    "The Hour Glass": {
        "Revenue": 1162874000,  # SGD
        "EBITDA": None,
        "PBT": 175432000,
        "PAT": 136083000,
        "Free_Cash_Flow": None,
        "Period": "FY25 (Year ended March 31, 2025)",
        "Store_Count": 52,
        "Same_Store_Sales": "-14%",
        "Geographic_Mix": "Singapore: 45%, Australia: 25%, SEA: 30%",
        "Gross_Margin": "35.8%",
        "Operating_Margin": "15.1%"
    }
}

@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_financial_data(ticker, company_name):
    """Fetch financial data from Yahoo Finance"""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        financials = stock.financials
        balance_sheet = stock.balance_sheet
        cashflow = stock.cashflow

        # Extract key metrics
        data = {
            "Company": company_name,
            "Exchange": COMPANIES[list(COMPANIES.keys())[list(c["name"] for c in COMPANIES.values()).index(company_name)]]["exchange"],
            "Currency": COMPANIES[list(COMPANIES.keys())[list(c["name"] for c in COMPANIES.values()).index(company_name)]]["currency"],
            "Revenue": None,
            "EBITDA": None,
            "PBT": None,
            "PAT": None,
            "Free_Cash_Flow": None,
            "Period": "Latest Annual",
            "Store_Count": None,
            "Same_Store_Sales": None,
            "Geographic_Mix": None,
            "Gross_Margin": None,
            "Operating_Margin": None,
            "Market_Cap": info.get('marketCap', None)
        }

        # Try to get revenue from financials
        if not financials.empty:
            if 'Total Revenue' in financials.index:
                data["Revenue"] = financials.loc['Total Revenue'].iloc[0]
            elif 'TotalRevenue' in financials.index:
                data["Revenue"] = financials.loc['TotalRevenue'].iloc[0]

        # Try to get EBITDA
        if not financials.empty:
            if 'EBITDA' in financials.index:
                data["EBITDA"] = financials.loc['EBITDA'].iloc[0]

        # Try to get Net Income (PAT)
        if not financials.empty:
            if 'Net Income' in financials.index:
                data["PAT"] = financials.loc['Net Income'].iloc[0]
            elif 'NetIncome' in financials.index:
                data["PAT"] = financials.loc['NetIncome'].iloc[0]

        # Try to get Pretax Income (PBT)
        if not financials.empty:
            if 'Pretax Income' in financials.index:
                data["PBT"] = financials.loc['Pretax Income'].iloc[0]
            elif 'Income Before Tax' in financials.index:
                data["PBT"] = financials.loc['Income Before Tax'].iloc[0]

        # Try to get Free Cash Flow
        if not cashflow.empty:
            if 'Free Cash Flow' in cashflow.index:
                data["Free_Cash_Flow"] = cashflow.loc['Free Cash Flow'].iloc[0]
            elif 'FreeCashFlow' in cashflow.index:
                data["Free_Cash_Flow"] = cashflow.loc['FreeCashFlow'].iloc[0]

        # Get margins
        data["Gross_Margin"] = f"{info.get('grossMargins', 0) * 100:.1f}%" if info.get('grossMargins') else None
        data["Operating_Margin"] = f"{info.get('operatingMargins', 0) * 100:.1f}%" if info.get('operatingMargins') else None

        return data
    except Exception as e:
        st.warning(f"Error fetching data for {company_name}: {str(e)}")
        return None

def format_number(value, currency="USD"):
    """Format numbers in millions/billions"""
    if value is None or pd.isna(value):
        return "N/A"

    try:
        value = float(value)
        if abs(value) >= 1e9:
            return f"{currency} {value/1e9:.2f}B"
        elif abs(value) >= 1e6:
            return f"{currency} {value/1e6:.2f}M"
        else:
            return f"{currency} {value:,.0f}"
    except:
        return str(value)

def merge_with_manual_data(api_data, company_key):
    """Merge API data with manual data where available"""
    if company_key in MANUAL_DATA:
        manual = MANUAL_DATA[company_key]
        for key, value in manual.items():
            if value is not None and (api_data.get(key) is None or pd.isna(api_data.get(key))):
                api_data[key] = value
    return api_data

# Sidebar filters
st.sidebar.header("Dashboard Controls")
st.sidebar.markdown("### Data Source")
use_live_data = st.sidebar.checkbox("Use Live API Data (Yahoo Finance)", value=True)
st.sidebar.markdown("### Display Options")
show_operational = st.sidebar.checkbox("Show Operational Metrics", value=True)
currency_normalize = st.sidebar.selectbox("Display Currency", ["Original", "USD Equivalent"])

# Fetch data for all companies
st.sidebar.markdown("---")
st.sidebar.markdown("### Data Refresh")
if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown(f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

# Main dashboard
with st.spinner("Loading financial data..."):
    all_data = []

    for key, company in COMPANIES.items():
        if use_live_data:
            data = get_financial_data(company["ticker"], company["name"])
            if data:
                # Merge with manual data
                data = merge_with_manual_data(data, key)
                all_data.append(data)
        else:
            # Use only manual data
            if key in MANUAL_DATA:
                manual_entry = {
                    "Company": company["name"],
                    "Exchange": company["exchange"],
                    "Currency": company["currency"],
                    **MANUAL_DATA[key]
                }
                all_data.append(manual_entry)

# Create DataFrame
if all_data:
    df = pd.DataFrame(all_data)

    # Financial Metrics Section
    st.header("📊 Financial Metrics")

    # Prepare financial table
    financial_cols = ["Company", "Exchange", "Currency", "Revenue", "EBITDA", "PBT", "PAT", "Free_Cash_Flow", "Period"]
    financial_df = df[financial_cols].copy()

    # Format numbers
    for col in ["Revenue", "EBITDA", "PBT", "PAT", "Free_Cash_Flow"]:
        financial_df[col] = financial_df.apply(
            lambda row: format_number(row[col], row["Currency"]) if col in row else "N/A", 
            axis=1
        )

    # Display financial table
    st.dataframe(
        financial_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Company": st.column_config.TextColumn("Company Name", width="large"),
            "Exchange": st.column_config.TextColumn("Stock Exchange", width="medium"),
            "Currency": st.column_config.TextColumn("Currency", width="small"),
            "Revenue": st.column_config.TextColumn("Revenue", width="medium"),
            "EBITDA": st.column_config.TextColumn("EBITDA", width="medium"),
            "PBT": st.column_config.TextColumn("Profit Before Tax", width="medium"),
            "PAT": st.column_config.TextColumn("Profit After Tax", width="medium"),
            "Free_Cash_Flow": st.column_config.TextColumn("Free Cash Flow", width="medium"),
            "Period": st.column_config.TextColumn("Reporting Period", width="large")
        }
    )

    # Operational Metrics Section
    if show_operational:
        st.header("🏪 Operational Metrics")

        operational_cols = ["Company", "Store_Count", "Same_Store_Sales", "Geographic_Mix", "Gross_Margin", "Operating_Margin"]
        operational_df = df[operational_cols].copy()

        # Replace None with N/A
        operational_df = operational_df.fillna("N/A")

        st.dataframe(
            operational_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Company": st.column_config.TextColumn("Company Name", width="large"),
                "Store_Count": st.column_config.TextColumn("Number of Stores", width="small"),
                "Same_Store_Sales": st.column_config.TextColumn("Same-Store Sales Growth", width="medium"),
                "Geographic_Mix": st.column_config.TextColumn("Geographic Revenue Mix", width="large"),
                "Gross_Margin": st.column_config.TextColumn("Gross Margin %", width="small"),
                "Operating_Margin": st.column_config.TextColumn("Operating Margin %", width="small")
            }
        )

    # Key Insights
    st.header("💡 Key Insights")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Total Companies Tracked",
            value=len(df)
        )

    with col2:
        total_revenue = df["Revenue"].apply(lambda x: x if pd.notna(x) else 0).sum()
        st.metric(
            label="Combined Revenue",
            value=format_number(total_revenue, "Mixed")
        )

    with col3:
        exchanges = df["Exchange"].nunique()
        st.metric(
            label="Stock Exchanges",
            value=exchanges
        )

    # Download Section
    st.header("📥 Export Data")

    # Combine both tables
    export_df = pd.concat([financial_df, operational_df.drop(columns=["Company"])], axis=1)

    csv = export_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Complete Dashboard as CSV",
        data=csv,
        file_name=f"luxury_retail_dashboard_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

else:
    st.error("Unable to load data. Please check your internet connection and try again.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><strong>Luxury Retail Financial Dashboard</strong></p>
    <p>Data sources: Yahoo Finance API & Company Annual Reports</p>
    <p style='font-size: 0.8em; color: gray;'>This dashboard is for informational purposes only. Please verify all data with official company filings.</p>
</div>
""", unsafe_allow_html=True)

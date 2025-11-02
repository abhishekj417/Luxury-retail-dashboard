# 💎 Luxury Retail Financial Dashboard

A dynamic Streamlit dashboard tracking financial and operational metrics for the top 5 luxury retail companies globally.

## Companies Tracked

1. **LVMH Moët Hennessy Louis Vuitton** (MC.PA)
2. **Hermès International** (RMS.PA)
3. **Compagnie Financière Richemont** (CFR.SW)
4. **Watches of Switzerland Group** (WOSG.L)
5. **The Hour Glass Limited** (AGS.SI)

## Financial Metrics

- Revenue
- EBITDA
- Profit Before Tax (PBT)
- Profit After Tax (PAT)
- Free Cash Flow
- Reporting Period

## Operational Metrics

- Number of Stores
- Same-Store Sales Growth
- Geographic Revenue Mix
- Gross Margin %
- Operating Margin %

## Data Sources

- **Primary**: Yahoo Finance API (yfinance)
- **Supplementary**: Manual data from annual reports for Watches of Switzerland and The Hour Glass

## Installation

### Local Setup

1. Clone this repository:
```bash
git clone https://github.com/YOUR_USERNAME/luxury-retail-dashboard.git
cd luxury-retail-dashboard
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the dashboard:
```bash
streamlit run app.py
```

### Cloud Deployment (Streamlit Community Cloud)

1. Fork this repository to your GitHub account
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click "New app"
4. Select this repository
5. Set main file path: `app.py`
6. Click "Deploy"

## Features

- ✅ Real-time data fetching from Yahoo Finance
- ✅ Manual data override for accuracy
- ✅ Clean, professional tabular display
- ✅ Export to CSV functionality
- ✅ Automatic data refresh
- ✅ Responsive design
- ✅ Easy to update and maintain

## Usage

1. **Live Data**: Toggle "Use Live API Data" in the sidebar to fetch real-time data
2. **Refresh**: Click the refresh button to update all data
3. **Export**: Download the complete dashboard as CSV for further analysis
4. **Customize**: Edit the `MANUAL_DATA` dictionary in `app.py` to update manual entries

## Updating Data

To update manual data (quarterly/annual reports):

1. Open `app.py`
2. Find the `MANUAL_DATA` dictionary (around line 45)
3. Update values for each company
4. Commit and push to GitHub (auto-deploys if hosted on Streamlit Cloud)

## License

MIT License - Feel free to use and modify

## Disclaimer

This dashboard is for informational purposes only. Please verify all financial data with official company filings and investor relations sources.

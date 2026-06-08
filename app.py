import streamlit as st
import yfinance as yf
import plotly.express as px

# 1. Page Configuration
st.set_page_config(page_title="ZPS Stock Tracker", page_icon="📈", layout="wide")

st.title("📈 Live Stock Price Tracker")
st.write("Track real-time prices, historical data, and performance charts.")

# 2. Sidebar Navigation / User Input
st.sidebar.header("Configure Your Tracker")

# Preset list of popular stocks (you can add any ticker like 'AAPL', 'TSLA', 'D05.SI')
ticker_input = st.sidebar.text_input("Enter Stock Ticker Symbol:", value="AAPL").upper()

# Time frame selection
time_period = st.sidebar.selectbox(
    "Select Time Period:",
    options=["5d", "1mo", "6mo", "1y", "5y"],
    index=2
)

# 3. Fetch Data using yfinance
try:
    stock_data = yf.Ticker(ticker_input)
    # Get historical data for the chart
    hist_df = stock_data.history(period=time_period)
    
    # Get current info for key metrics
    info = stock_data.info
    current_price = info.get("currentPrice", hist_df['Close'].iloc[-1] if not hist_df.empty else 0)
    previous_close = info.get("previousClose", hist_df['Close'].iloc[-2] if len(hist_df) > 1 else current_price)
    
    # Calculate price change
    price_change = current_price - previous_close
    pct_change = (price_change / previous_close) * 100

    # 4. Display Key Metrics
    st.subheader(f"📊 {info.get('longName', ticker_input)} ({ticker_input})")
    
    col1, col2, col3 = st.columns(3)
    col1.metric(
        label="Current Price", 
        value=f"${current_price:,.2f}", 
        delta=f"{price_change:+.2f} ({pct_change:+.2f}%)"
    )
    col2.metric(label="52 Week High", value=f"${info.get('fiftyTwoWeekHigh', 0):,.2f}")
    col3.metric(label="52 Week Low", value=f"${info.get('fiftyTwoWeekLow', 0):,.2f}")

    st.write("---")

    # 5. Interactive Stock Price Chart
    st.subheader("📉 Historical Price Trend")
    if not hist_df.empty:
        # Create an interactive line chart using Plotly
        fig = px.line(
            hist_df, 
            x=hist_df.index, 
            y="Close", 
            labels={"x": "Date", "Close": "Price ($)"},
            title=f"{ticker_input} Closing Prices over {time_period}"
        )
        fig.update_xaxes(rangeslider_visible=True) # Adds a zoom slider at the bottom
        st.plotly_chart(fig, use_container_width=True)
        
        # Optional: Show raw data table
        with st.expander("View Raw Data Table"):
            st.dataframe(hist_df[['Open', 'High', 'Low', 'Close', 'Volume']].sort_index(ascending=False))
    else:
        st.warning("No historical data found for this period.")

except Exception as e:
    st.error(f"Could not fetch data for ticker '{ticker_input}'. Please check the symbol and try again!")

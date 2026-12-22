"""Live dashboard. Run: streamlit run app.py"""
import plotly.graph_objects as go
import streamlit as st

from analyzer import detect_anomalies, fetch_demo, fetch_live

st.set_page_config(page_title="Real-Time Anomaly Detector", layout="wide")
st.title("Real-time market anomaly detector")

symbol = st.sidebar.selectbox("Coin pair", ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"])
demo = st.sidebar.checkbox("Demo mode (simulated data)")
share = st.sidebar.slider("Expected share of anomalies", 0.01, 0.10, 0.03)


@st.fragment(run_every=10)
def dashboard():
    source = "Simulated data"
    if demo:
        raw = fetch_demo()
    else:
        try:
            raw, source = fetch_live(symbol), f"Live Binance data: {symbol}"
        except Exception as error:
            st.warning(f"Live data unavailable ({error}). Showing simulated data.")
            raw = fetch_demo()

    df = detect_anomalies(raw, share)
    odd = df[df["anomaly"]]
    last = df.iloc[-1]
    st.caption(source)

    a, b, c = st.columns(3)
    a.metric("Latest price", f"{last['price']:,.2f}", f"{last['return_pct']:.3f}%")
    b.metric("Volatility (20 min)", f"{last['volatility']:.3f}%")
    c.metric("Anomalies found", len(odd))

    fig = go.Figure()
    fig.add_scatter(x=df["time"], y=df["price"], name="Price")
    fig.add_scatter(x=df["time"], y=df["moving_avg"], name="20-min average")
    fig.add_scatter(x=odd["time"], y=odd["price"], mode="markers", name="Anomaly",
                    marker=dict(color="red", size=10))
    st.plotly_chart(fig)
    st.dataframe(odd[["time", "price", "volume", "return_pct"]].tail(10), hide_index=True)


dashboard()

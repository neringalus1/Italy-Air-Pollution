
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Air Pollution in Italy",
    layout="wide"
)

uploaded_file = st.sidebar.file_uploader(
    "Upload historical data",
    type="csv"
)

if uploaded_file is None:
    st.info("Please upload historical_data.csv")
    st.stop()

myDataFull = pd.read_csv(
    uploaded_file,
    parse_dates=['Date']
)

st.title("Air Pollution Analysis & Forecasting in Italy")
st.caption("SDG 3 & SDG 11")

myCity = st.sidebar.selectbox(
    "Select city",
    sorted(myDataFull['City'].unique())
)

cityData = myDataFull[myDataFull['City'] == myCity]

st.header(myCity)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Historical analysis",
    "Backtesting",
    "API forecasting",
    "Pollutant forecasting",
    "Model components",
    "Conclusions"
])

with tab1:
    st.subheader("Historical API dynamics")

    fig = px.line(
        cityData,
        x='Date',
        y='API'
    )

    st.plotly_chart(fig, use_container_width=True)

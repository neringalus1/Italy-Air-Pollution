
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.title("Air Pollution Analysis & Forecasting in Italy")
st.set_page_config(
    page_title="Air Pollution in Italy",
    layout="wide"
)
st.caption(
    "Source: World Air Quality Index (WAQI). "
    "Cities have different data availability."
)

uploaded_files = st.sidebar.file_uploader(
    "Upload dashboard data",
    type="csv",
    accept_multiple_files=True
)

files = {file.name: file for file in uploaded_files}

if "historical_data.csv" not in files:
    st.info("Please upload dashboard data files")
    st.stop()

myDataFull = pd.read_csv(
    files["historical_data.csv"],
    parse_dates=["Date"]
)

allCities = sorted(myDataFull['City'].unique())

selectedCities = st.sidebar.multiselect(
    "Select cities",
    options=allCities,
    default=allCities
)

cityData = myDataFull[
    myDataFull['City'].isin(selectedCities)
].copy()

myCity = (
    "All cities"
    if len(selectedCities) == len(allCities)
    else ", ".join(selectedCities)
)

tab1, tab2, tab3 = st.tabs([
    "Historical analysis",
    "Backtesting",
    "Forecasting"
])

with tab1:

    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        selectedCities = st.multiselect(
            "Selected cities",
            options=sorted(myDataFull['City'].unique()),
            default=sorted(myDataFull['City'].unique()),
            key="historical_cities"
        )

    with col2:
        start_year, end_year = st.slider(
            "Analysis period",
            min_value=2019,
            max_value=2026,
            value=(2019, 2021)
        )

    with col3:
        aggregation = st.selectbox(
            "Aggregation",
            ["Monthly", "Quarterly", "Yearly"]
        )

    analysisData = myDataFull[
        myDataFull['Date'].dt.year.between(
            start_year, end_year
        )
    ].copy()

    cityData = analysisData[
        analysisData['City'].isin(selectedCities)
    ].copy()

    cityRanking = (
        analysisData.groupby('City')['API']
        .mean()
        .sort_values(ascending=False)
        .reset_index()
    )

    if len(cityRanking) >= 3:
        cols = st.columns(4)

        for i in range(3):
            cols[i].metric(
                f"TOP {i+1} polluted city",
                cityRanking.iloc[i]['City'],
                f"{cityRanking.iloc[i]['API']:.2f} API",
                delta_color="off"
            )

        cols[3].metric(
            "Least polluted city",
            cityRanking.iloc[-1]['City'],
            f"{cityRanking.iloc[-1]['API']:.2f} API",
            delta_color="off"
        )
    row1_col1, row1_col2, row1_col3 = st.columns(3)
    row2_col1, row2_col2, row2_col3 = st.columns(3)

    fig = px.bar(
        cityRanking,
        x='API',
        y='City',
        orientation='h',
        text_auto='.1f',
        title='Average API by city',
        color='API',
        color_continuous_scale='RdYlGn_r'
    )

    fig.update_layout(
        yaxis={'autorange': 'reversed'},
        xaxis_title='Average API',
        yaxis_title=None,
        coloraxis_showscale=False,
        height=280,
        margin=dict(l=5, r=10, t=35, b=5)
    )

    row1_col1.plotly_chart(
        fig,
        use_container_width=True,
        key="city_ranking"
    )
    frequency = {
        'Monthly': 'M',
        'Quarterly': 'Q',
        'Yearly': 'Y'
    }[aggregation]

    dynamicsData = cityData.copy()

    dynamicsData['Period'] = (
        dynamicsData['Date']
        .dt.to_period(frequency)
        .dt.to_timestamp()
    )

    dynamicsAPI = (
        dynamicsData.groupby(['City', 'Period'])['API']
        .mean()
        .reset_index()
    )

    fig = px.line(
        dynamicsAPI,
        x='Period',
        y='API',
        color='City',
        markers=True,
        title=f'{aggregation} API dynamics'
    )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title='Average API',
        legend_title=None,
        height=280,
        margin=dict(l=5, r=10, t=35, b=5),
        legend=dict(
            orientation='h',
            y=-0.2
        )
    )

    row1_col2.plotly_chart(
        fig,
        use_container_width=True,
        key="api_dynamics"
    )

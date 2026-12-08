
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.title("Air Pollution Analysis & Forecasting in Italy")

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

st.header(myCity)

tab1, tab2, tab3 = st.tabs([
    "Historical analysis",
    "Backtesting",
    "Forecasting"
])

with tab1:
    st.subheader("Air pollution ranking in Italy")

    # Period selection
    start_year, end_year = st.slider(
        "Select analysis period",
        min_value=2019,
        max_value=2026,
        value=(2019, 2021)
    )

    analysisData = myDataFull[
        myDataFull['Date'].dt.year.between(
            start_year, end_year
        )
    ]

    # Average API by city
    cityRanking = (
        analysisData.groupby('City')['API']
        .mean()
        .sort_values(ascending=False)
        .reset_index()
    )

    # KPI cards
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

    # City ranking chart
    cityRanking['Category'] = 'Other cities'

    cityRanking.loc[
        cityRanking.index[:3], 'Category'
    ] = 'TOP 3 most polluted'

    cityRanking.loc[
        cityRanking.index[-1:], 'Category'
    ] = 'Least polluted'

    fig = px.bar(
        cityRanking,
        x='API',
        y='City',
        color='Category',
        orientation='h',
        text_auto='.2f',
        color_discrete_map={
            'TOP 3 most polluted': '#D9534F',
            'Least polluted': '#2E8B57',
            'Other cities': '#8DA9C4'
        },
        title='Average API by city'
    )

    fig.update_layout(
        yaxis={'autorange': 'reversed'},
        xaxis_title='Average API',
        yaxis_title=None,
        legend_title=None,
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)



    st.divider()

     # Historical dynamics of selected city
    st.subheader("Historical API dynamics – " + myCity)

    fig = px.line(
        cityData,
        x='Date',
        y='API',
        color='City'
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Seasonality of air pollution – " + myCity)

    seasonalData = analysisData[
        analysisData['City'].isin(selectedCities)
    ].copy()

    seasonalData['Month'] = seasonalData['Date'].dt.month
    seasonalData['MonthName'] = seasonalData['Date'].dt.strftime('%b')

    seasonalData['Season'] = seasonalData['Month'].map({
        12: 'Winter', 1: 'Winter', 2: 'Winter',
        3: 'Spring', 4: 'Spring', 5: 'Spring',
        6: 'Summer', 7: 'Summer', 8: 'Summer',
        9: 'Autumn', 10: 'Autumn', 11: 'Autumn'
    })

    monthlyAPI = (
        seasonalData.groupby(['Month', 'MonthName'])['API']
        .mean()
        .reset_index()
        .sort_values('Month')
    )

    seasonAPI = (
        seasonalData.groupby('Season')['API']
        .mean()
        .reset_index()
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            monthlyAPI,
            x='MonthName',
            y='API',
            color='API',
            color_continuous_scale='RdYlGn_r',
            text_auto='.1f',
            title='Average API by month'
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title='Average API',
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="monthly_api_chart"
        )

    with col2:
        fig = px.bar(
            seasonAPI,
            x='Season',
            y='API',
            color='Season',
            text_auto='.1f',
            category_orders={
                'Season': ['Winter', 'Spring', 'Summer', 'Autumn']
            },
            color_discrete_map={
                'Winter': '#6495ED',
                'Spring': '#77B77D',
                'Summer': '#E8B84A',
                'Autumn': '#CD853F'
            },
            title='Average API by season'
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title='Average API',
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    if not monthlyAPI.empty and not seasonAPI.empty:
        highestMonth = monthlyAPI.loc[monthlyAPI['API'].idxmax()]
        highestSeason = seasonAPI.loc[seasonAPI['API'].idxmax()]
        lowestSeason = seasonAPI.loc[seasonAPI['API'].idxmin()]

        st.markdown(
            f"**Key findings:** The highest average API is observed "
            f"in **{highestMonth['MonthName']}** "
            f"({highestMonth['API']:.1f}). "
            f"The most polluted season is **{highestSeason['Season']}**, "
            f"while the least polluted season is **{lowestSeason['Season']}**."
        )
    st.divider()
    st.subheader("Historical changes in air pollution")

    annualData = analysisData[
        analysisData['City'].isin(selectedCities)
    ].copy()

    annualData['Year'] = annualData['Date'].dt.year

    annualAPI = (
        annualData.groupby(['City', 'Year'])['API']
        .mean()
        .reset_index()
    )

    fig = px.line(
        annualAPI,
        x='Year',
        y='API',
        color='City',
        markers=True,
        title='Annual average API by city'
    )

    fig.update_layout(
        xaxis_title='Year',
        yaxis_title='Average API',
        legend_title='City',
        height=450
    )

    fig.update_xaxes(dtick=1)

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="annual_api_chart"
    )
    st.divider()
    st.subheader("Changes in air pollution by city")

    changeData = annualAPI.pivot(
        index='City',
        columns='Year',
        values='API'
    ).reindex(columns=[start_year, end_year])

    if start_year == end_year:
        st.info("Select at least two different years.")

    else:
        changeData.columns = ['Start API', 'End API']

        changeData = changeData.dropna()
        changeData = changeData[changeData['Start API'] > 0]

        changeData['Change (%)'] = (
            (changeData['End API'] - changeData['Start API'])
            / changeData['Start API'] * 100
        )

        changeData = changeData.reset_index().sort_values(
            'Change (%)'
        )

        changeData['Direction'] = changeData['Change (%)'].apply(
            lambda x: 'Increase' if x > 0
            else 'Decrease' if x < 0
            else 'No change'
        )

        fig = px.bar(
            changeData,
            x='Change (%)',
            y='City',
            color='Direction',
            orientation='h',
            text_auto='.1f',
            color_discrete_map={
                'Increase': '#D9534F',
                'Decrease': '#2E8B57',
                'No change': '#999999'
            },
            title=f'API change: {start_year}–{end_year}'
        )

        fig.add_vline(x=0, line_color='gray')

        fig.update_layout(
            yaxis_title=None,
            xaxis_title='Change in average API (%)',
            legend_title=None,
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="api_change_chart"
        )

        st.dataframe(
            changeData.round(2),
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "Only cities with data in both selected years "
            "are included. Incomplete years may affect comparability."
        )
    st.divider()
    st.subheader("Dominant pollutants by city")

    pollutantData = analysisData[
        analysisData['City'].isin(selectedCities)
    ].copy()

    selectedVars = ['pm10', 'pm25', 'no2', 'o3', 'so2', 'co']

    pollutantData['Dominant pollutant'] = (
        pollutantData[selectedVars].idxmax(axis=1)
    )

    dominantPollutants = (
        pollutantData.groupby('City')['Dominant pollutant']
        .value_counts(normalize=True)
        .mul(100)
        .rename('Share (%)')
        .reset_index()
    )

    dominantPollutants['Dominant pollutant'] = (
        dominantPollutants['Dominant pollutant'].replace({
            'pm25': 'PM2.5',
            'pm10': 'PM10',
            'no2': 'NO2',
            'o3': 'O3',
            'so2': 'SO2',
            'co': 'CO'
        })
    )
    dominantPollutants['Rank'] = (
        dominantPollutants.groupby('City')['Share (%)']
        .rank(method='first', ascending=False)
    )

    dominantPollutants['Label'] = dominantPollutants.apply(
        lambda row: f"{row['Share (%)']:.1f}%"
        if row['Rank'] <= 2 else '',
        axis=1
    )
    fig = px.bar(
        dominantPollutants,
        x='Share (%)',
        y='City',
        color='Dominant pollutant',
        text='Label',
        orientation='h',
        barmode='stack',
        title='Dominant pollutants by city'
    )

    fig.update_traces(textposition='inside')

    fig.update_layout(
        xaxis_title='Share of days (%)',
        yaxis_title=None,
        legend_title='Pollutant',
        height=500
    )

    fig.update_xaxes(range=[0, 100])

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="dominant_pollutants_chart"
    )
    st.divider()
    st.subheader("Share of high pollution days")

    threshold = st.slider(
        "API threshold",
        min_value=50,
        max_value=150,
        value=100,
        step=10
    )

    highPollutionData = analysisData[
        analysisData['City'].isin(selectedCities)
    ].copy()

    highPollutionData['High pollution'] = (
        highPollutionData['API'] > threshold
    )

    highPollutionShare = (
        highPollutionData.groupby('City')['High pollution']
        .mean()
        .mul(100)
        .reset_index(name='Share (%)')
        .sort_values('Share (%)', ascending=True)
    )

    fig = px.bar(
        highPollutionShare,
        x='Share (%)',
        y='City',
        orientation='h',
        color='Share (%)',
        color_continuous_scale='RdYlGn_r',
        text_auto='.1f',
        title=f'Share of days with API above {threshold}'
    )

    fig.update_traces(
        texttemplate='%{x:.1f}%',
        textposition='outside',
        cliponaxis=False
    )

    fig.update_layout(
        xaxis_title='Share of days (%)',
        yaxis_title=None,
        coloraxis_showscale=False,
        height=500
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="high_pollution_chart"
    )
    st.divider()
    st.subheader("Monthly air pollution heatmap")

    heatmapData = analysisData[
        analysisData['City'].isin(selectedCities)
    ].copy()

    heatmapData['Year'] = heatmapData['Date'].dt.year
    heatmapData['Month'] = heatmapData['Date'].dt.month

    heatmapAPI = heatmapData.pivot_table(
        index='Year',
        columns='Month',
        values='API',
        aggfunc='mean'
    )

    heatmapAPI = heatmapAPI.reindex(
        index=range(start_year, end_year + 1),
        columns=range(1, 13)
    )

    heatmapAPI.columns = [
        'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ]

    fig = px.imshow(
        heatmapAPI,
        color_continuous_scale='RdYlGn_r',
        text_auto='.1f',
        aspect='auto',
        labels=dict(
            x='Month',
            y='Year',
            color='Average API'
        )
    )

    fig.update_layout(
        height=400,
        xaxis_title=None,
        yaxis_title=None
    )

    fig.update_yaxes(type='category')

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="monthly_heatmap"
    )
with tab2:
    st.header("Backtesting")

    backtesting = pd.read_csv(
        files["backtesting.csv"],
        parse_dates=["ds"]
    )

    st.subheader("Reality vs. forecast")

        for city in selectedCities:
        if city not in backtesting['City'].unique():
            continue

        cityHistory = (
            myDataFull[myDataFull['City'] == city]
            .sort_values('Date')
            .tail(21)
            [['Date', 'API']]
            .rename(columns={'Date': 'ds'})
        )

        cityBacktest = backtesting[
            backtesting['City'] == city
        ]

        cityPlot = cityHistory.merge(
            cityBacktest[
                ['ds', 'API_univariate', 'API_multivariate']
            ],
            on='ds',
            how='left'
        )

        fig = px.line(
            cityPlot,
            x='ds',
            y=['API', 'API_univariate', 'API_multivariate'],
            markers=True,
            title=f'Reality vs. forecast – {city}',
            color_discrete_map={
                'API': 'black',
                'API_univariate': '#2878B5',
                'API_multivariate': '#D9534F'
            }
        )

        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='API',
            legend_title=None,
            height=350
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key=f"backtesting_{city}"
        )
with tab3:
    st.header("Air pollution forecasting")

    apiForecasts = pd.read_csv(
        files["api_forecasts.csv"],
        parse_dates=["ds"]
    )

    st.subheader("7-day API forecast")

    for city in selectedCities:
    if city not in apiForecasts['City'].unique():
        continue

        cityHistory = myDataFull[
            myDataFull['City'] == city
        ].sort_values('Date')

        lastDate = cityHistory['Date'].max()

        cityHistory = cityHistory[
            cityHistory['Date'] > lastDate - pd.Timedelta(days=30)
        ]

        cityForecast = apiForecasts[
            (apiForecasts['City'] == city) &
            (apiForecasts['ds'] > lastDate)
        ].sort_values('ds')

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=cityForecast['ds'],
            y=cityForecast['yhat_upper'],
            mode='lines',
            line=dict(width=0),
            showlegend=False
        ))

        fig.add_trace(go.Scatter(
            x=cityForecast['ds'],
            y=cityForecast['yhat_lower'],
            mode='lines',
            line=dict(width=0),
            fill='tonexty',
            fillcolor='rgba(40,120,181,0.2)',
            name='80% prediction interval'
        ))

        fig.add_trace(go.Scatter(
            x=cityHistory['Date'],
            y=cityHistory['API'],
            mode='lines+markers',
            name='Actual API',
            line=dict(color='gray')
        ))

        fig.add_trace(go.Scatter(
            x=cityForecast['ds'],
            y=cityForecast['yhat'],
            mode='lines+markers',
            name='Forecasted API',
            line=dict(color='#2878B5', width=3)
        ))

        fig.add_vline(
            x=lastDate.timestamp() * 1000,
            line_dash='dash',
            line_color='red'
        )

        fig.update_layout(
            title=f'7-day API forecast – {city}',
            xaxis_title='Date',
            yaxis_title='API',
            height=400,
            legend_title=None
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key=f"api_forecast_{city}"
        )

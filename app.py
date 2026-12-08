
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
    seasonality = row1_col3.radio(
        "Seasonality",
        ["Monthly", "Seasonal"],
        horizontal=True,
        key="seasonality_filter"
    )

    seasonalData = cityData.copy()

    seasonalData['Month'] = seasonalData['Date'].dt.month

    seasonalData['MonthName'] = (
        seasonalData['Date'].dt.strftime('%b')
    )

    seasonalData['Season'] = seasonalData['Month'].map({
        12: 'Winter', 1: 'Winter', 2: 'Winter',
        3: 'Spring', 4: 'Spring', 5: 'Spring',
        6: 'Summer', 7: 'Summer', 8: 'Summer',
        9: 'Autumn', 10: 'Autumn', 11: 'Autumn'
    })

    if seasonality == 'Monthly':

        seasonalAPI = (
            seasonalData.groupby(['Month', 'MonthName'])['API']
            .mean()
            .reset_index()
            .sort_values('Month')
        )

        fig = px.bar(
            seasonalAPI,
            x='MonthName',
            y='API',
            color='API',
            color_continuous_scale='RdYlGn_r',
            text_auto='.1f',
            title='Average API by month'
        )

    else:

        seasonalAPI = (
            seasonalData.groupby('Season')['API']
            .mean()
            .reset_index()
        )

        fig = px.bar(
            seasonalAPI,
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
        coloraxis_showscale=False,
        showlegend=False,
        height=230,
        margin=dict(l=5, r=10, t=35, b=5)
    )

    row1_col3.plotly_chart(
        fig,
        use_container_width=True,
        key="seasonality_chart"
    )
    annualData = cityData.copy()
    annualData['Year'] = annualData['Date'].dt.year

    annualAPI = (
        annualData.groupby(['City', 'Year'])['API']
        .mean()
        .reset_index()
    )

    if start_year == end_year:

        row2_col1.info("Select at least two different years.")

    else:

        changeData = annualAPI.pivot(
            index='City',
            columns='Year',
            values='API'
        ).reindex(columns=[start_year, end_year])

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
            xaxis_title='Change (%)',
            showlegend=False,
            height=280,
            margin=dict(l=5, r=10, t=35, b=5)
        )

        row2_col1.plotly_chart(
            fig,
            use_container_width=True,
            key="api_change_chart"
        )
    heatmapData = cityData.copy()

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
        title='Monthly air pollution heatmap',
        labels=dict(color='API')
    )

    fig.update_layout(
        height=280,
        xaxis_title=None,
        yaxis_title=None,
        margin=dict(l=5, r=10, t=35, b=5),
        font=dict(size=10)
    )

    fig.update_yaxes(type='category')

    row2_col2.plotly_chart(
        fig,
        use_container_width=True,
        key="monthly_heatmap"
    )
    pollutantData = cityData.copy()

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
        legend_title=None,
        height=280,
        margin=dict(l=5, r=10, t=35, b=5),
        legend=dict(
            orientation='h',
            y=-0.2
        ),
        font=dict(size=10)
    )

    fig.update_xaxes(range=[0, 100])

    row2_col3.plotly_chart(
        fig,
        use_container_width=True,
        key="dominant_pollutants_chart"
    )

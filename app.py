        
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Oro tarša Italijoje",
    layout="wide"
)

st.markdown("""
<style>
    div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        flex-wrap: wrap !important;
        height: auto !important;
    }

    div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div > div:first-child {
        flex-wrap: wrap !important;
        overflow: visible !important;
    }
    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border-radius: 10px;
        box-shadow: 0 0 0 1px #D6E0E8;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 12px;
        box-shadow: 0 0 0 1px #D6E0E8;
    }
</style>
""", unsafe_allow_html=True)

st.title("Oro taršos Italijos miestuose analizė ir prognozės")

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
    "Visi miestai"
    if len(selectedCities) == len(allCities)
    else ", ".join(selectedCities)
)

tab1, tab3 = st.tabs([
    "Istorinė analizė",
    "Prognozavimas"
])

with tab1:

    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        with st.expander("Pasirinkti miestus"):
            selectedCities = st.multiselect(
                "Miestai",
                options=allCities,
                default=allCities,
                key="historical_cities"
            )

        st.caption(
            f"Pasirinkta miestų: {len(selectedCities)} iš {len(allCities)}"
        )

    with col2:
        start_year, end_year = st.slider(
            "Analizuojamas laikotarpis",
            min_value=2019,
            max_value=2026,
            value=(2019, 2021)
        )

    with col3:
        aggregation = st.selectbox(
            "Duomenų detalumas",
            ["Mėnesiais", "Ketvirčiais", "Metais"]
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
                f"TOP {i+1} pagal taršą",
                cityRanking.iloc[i]['City'],
                f"{cityRanking.iloc[i]['API']:.2f} API",
                delta_color="off",
                delta_arrow="off"
            )

        cols[3].metric(
            "Mažiausiai užterštas miestas",
            cityRanking.iloc[-1]['City'],
            f"{cityRanking.iloc[-1]['API']:.2f} API",
            delta_color="off",
            delta_arrow="off"
        )
    row1_col1, row1_col2, row1_col3 = st.columns(3)
    row2_col1, row2_col2 = st.columns(2)

    fig = px.bar(
        cityRanking,
        x='API',
        y='City',
        orientation='h',
        text_auto='.1f',
        title='API vidurkis pagal miestą',
        labels={'City': 'Miestas', 'API': 'API vidurkis'},
        color='API',
        color_continuous_scale=[
            '#61998D',
            '#E8E8E8',
            '#C17B69'
        ]
    )

    fig.update_layout(
        yaxis={'autorange': 'reversed'},
        xaxis_title='API vidurkis',
        yaxis_title=None,
        coloraxis_showscale=False,
        height=300,
        margin=dict(l=15, r=15, t=40, b=65),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        legend=dict(
            orientation='h',
            yanchor='top',
            y=-0.25,
            font=dict(size=10)
        )
    )

    row1_col1.plotly_chart(
        fig,
        use_container_width=True,
        key="city_ranking"
    )
    frequency = {
        'Mėnesiais': 'M',
        'Ketvirčiais': 'Q',
        'Metais': 'Y'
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
        labels={'City': 'Miestas', 'Period': 'Laikotarpis', 'API': 'API vidurkis'},
        markers=False,
        color_discrete_sequence=px.colors.qualitative.Safe,
        title=f'API dinamika ({aggregation.lower()})'
    )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title='API vidurkis',
        legend_title=None,
        height=300,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=15, r=10, t=35, b=5),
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
        
        
    season_col1, season_col2 = row1_col3.columns([1, 2])

    season_col1.markdown("Sezoniškumas")

    seasonality = season_col2.radio(
        "Sezoniškumas",
        ["Mėnesiais", "Metų laikais"],
        horizontal=True,
        label_visibility="collapsed"
    )

    seasonalData = cityData.copy()

    seasonalData['Month'] = seasonalData['Date'].dt.month

    seasonalData['MonthName'] = (
        seasonalData['Month'].map(dict(enumerate(['Sau', 'Vas', 'Kov', 'Bal', 'Geg', 'Bir', 'Lie', 'Rgp', 'Rgs', 'Spa', 'Lap', 'Grd'], 1)))
    )

    seasonalData['Season'] = seasonalData['Month'].map({
        12: 'Žiema', 1: 'Žiema', 2: 'Žiema',
        3: 'Pavasaris', 4: 'Pavasaris', 5: 'Pavasaris',
        6: 'Vasara', 7: 'Vasara', 8: 'Vasara',
        9: 'Ruduo', 10: 'Ruduo', 11: 'Ruduo'
    })

    if seasonality == 'Mėnesiais':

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
            color_continuous_scale=['#C9DCE8', '#527FA3', '#24476A'],
            text_auto='.1f',
            labels={'MonthName': 'Mėnuo', 'API': 'API vidurkis'},
            title='API vidurkis pagal mėnesį'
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
                'Season': ['Žiema', 'Pavasaris', 'Vasara', 'Ruduo']
            },
            color_discrete_map={
                'Žiema': '#24476A',
                'Pavasaris': '#91B1CA',
                'Vasara': '#D6B77D',
                'Ruduo': '#527FA3'
            },
            labels={'Season': 'Metų laikas', 'API': 'API vidurkis'},
            title='API vidurkis pagal metų laiką'
        )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title='API vidurkis',
        coloraxis_showscale=False,
        showlegend=False,
        height=245,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=15, r=15, t=40, b=40)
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

        row2_col1.info("Pasirinkite bent dvejus skirtingus metus.")

    else:

        changeData = annualAPI.pivot(
            index='City',
            columns='Year',
            values='API'
        ).reindex(columns=[start_year, end_year])

        changeData.columns = ['Start API', 'End API']

        changeData = changeData.dropna()
        changeData = changeData[changeData['Start API'] > 0]

        changeData['Pokytis (%)'] = (
            (changeData['End API'] - changeData['Start API'])
            / changeData['Start API'] * 100
        )

        changeData = changeData.reset_index().sort_values(
            'Pokytis (%)'
        )

        changeData['Direction'] = changeData['Pokytis (%)'].apply(
            lambda x: 'Didėjimas' if x > 0
            else 'Mažėjimas' if x < 0
            else 'Nepakito'
        )

        fig = px.bar(
            changeData,
            x='Pokytis (%)',
            y='City',
            color='Direction',
            orientation='h',
            text_auto='.1f',
            color_discrete_map={
                'Didėjimas': '#C17B69',
                'Mažėjimas': '#61998D',
                'Nepakito': '#999999'
            },
            labels={'City': 'Miestas', 'Direction': 'Kryptis'},
            title=f'API pokytis: {start_year}–{end_year}'
        )

        fig.add_vline(x=0, line_color='gray')

        fig.update_layout(
            yaxis_title=None,
            xaxis_title='Pokytis (%)',
            showlegend=False,
            height=300,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(l=15, r=15, t=40, b=65)
        )

        row2_col1.plotly_chart(
            fig,
            use_container_width=True,
            key="api_change_chart"
        )
    pollutantData = cityData.copy()

    selectedVars = ['pm10', 'pm25', 'no2', 'o3', 'so2', 'co']

    pollutantData['Dominuojantis teršalas'] = (
        pollutantData[selectedVars].idxmax(axis=1)
    )

    dominantPollutants = (
        pollutantData.groupby('City')['Dominuojantis teršalas']
        .value_counts(normalize=True)
        .mul(100)
        .rename('Dalis (%)')
        .reset_index()
    )

    dominantPollutants['Dominuojantis teršalas'] = (
        dominantPollutants['Dominuojantis teršalas'].replace({
            'pm25': 'PM2.5',
            'pm10': 'PM10',
            'no2': 'NO2',
            'o3': 'O3',
            'so2': 'SO2',
            'co': 'CO'
        })
    )

    dominantPollutants['Rank'] = (
        dominantPollutants.groupby('City')['Dalis (%)']
        .rank(method='first', ascending=False)
    )

    dominantPollutants['Label'] = dominantPollutants.apply(
        lambda row: f"{row['Dalis (%)']:.1f}%"
        if row['Rank'] <= 2 else '',
        axis=1
    )

    fig = px.bar(
        dominantPollutants,
        x='Dalis (%)',
        y='City',
        color='Dominuojantis teršalas',
        text='Label',
        orientation='h',
        barmode='stack',
        color_discrete_map={
            'PM2.5': '#24476A',
            'PM10': '#D6B77D',
            'O3': '#91B1CA',
            'NO2': '#C17B69',
            'SO2': '#61998D',
            'CO': '#999999'
        },
        labels={'City': 'Miestas', 'Label': 'Dalis'},
        title='Teršalų struktūra pagal miestą'
    )

    fig.update_traces(textposition='inside')

    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        legend_title=None,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=300,
        margin=dict(l=15, r=15, t=40, b=65),
        legend=dict(
            orientation='h',
            yanchor='top',
            y=-0.2,
            font=dict(size=11)
        ),
        font=dict(size=11)
    )

    fig.update_xaxes(range=[0, 100], ticksuffix="%")
    fig.update_yaxes(dtick=1)
    fig.update_traces(textfont_size=11)    


    fig.update_xaxes(range=[0, 100])

    row2_col2.plotly_chart(
        fig,
        use_container_width=True,
        key="dominant_pollutants_chart"
    )
with tab3:

    if "api_forecasts.csv" not in files:
        st.info("Įkelkite prognozavimo duomenis.")
    else:

        apiForecasts = pd.read_csv(
            files["api_forecasts.csv"],
            parse_dates=["ds"]
        )

        forecastCities = sorted(apiForecasts['City'].unique())

        selectedForecastCities = st.multiselect(
            "Pasirinkti prognozuojamus miestus",
            options=forecastCities,
            default=forecastCities,
            key="forecast_cities"
        )

        st.subheader("7 dienų oro taršos prognozė")

        for i, city in enumerate(selectedForecastCities):

            if i % 3 == 0:
                cols = st.columns(3)

            cityHistory = myDataFull[
                myDataFull['City'] == city
            ].sort_values('Date')

            lastDate = cityHistory['Date'].max()

            cityHistory = cityHistory[
                cityHistory['Date'] >
                lastDate - pd.Timedelta(days=30)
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
                fillcolor='rgba(82,127,163,0.2)',
                name='80 % prognozavimo intervalas'
            ))

            fig.add_trace(go.Scatter(
                x=cityHistory['Date'],
                y=cityHistory['API'],
                mode='lines+markers',
                name='Faktinės reikšmės',
                line=dict(color='#999999')
            ))

            fig.add_trace(go.Scatter(
                x=cityForecast['ds'],
                y=cityForecast['yhat'],
                mode='lines+markers',
                name='Prognozė',
                line=dict(color='#24476A', width=3)
            ))

            fig.add_vline(
                x=lastDate.timestamp()*1000,
                line_dash='dash',
                line_color='#C17B69'
            )

            fig.update_layout(
                title=city,
                height=320,
                xaxis_title=None,
                yaxis_title='API',
                paper_bgcolor='#FFFFFF',
                plot_bgcolor='#FFFFFF',
                margin=dict(l=15, r=15, t=40, b=65),
                legend=dict(
                    orientation='h',
                    yanchor='top',
                    y=-0.2,
                    font=dict(size=10)
                )
            )

            cols[i % 3].plotly_chart(
                fig,
                use_container_width=True,
                key=f"api_forecast_{city}"
            )

        st.caption(
            "Prognozės sudarytos septynioms dienoms "
            "nuo paskutinės turimos faktinių duomenų datos."
        )

    # Modelių tikslumo vertinimas

    if "forecasting_errors.csv" in files:

        with st.expander("Modelių prognozavimo tikslumo vertinimas"):

            errorsTable = pd.read_csv(
                files["forecasting_errors.csv"]
            )

            errorsTable = errorsTable.rename(columns={
                'City': 'Miestas',
                'Method': 'Metodas'
            })

            errorsTable['Metodas'] = errorsTable['Metodas'].replace({
                'API_univariate': 'Vienmatis',
                'API_multivariate': 'Daugiamatis'
            })

            st.dataframe(
                errorsTable.round(2),
                use_container_width=True,
                hide_index=True
            )

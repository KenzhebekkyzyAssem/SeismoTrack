import streamlit as st
import plotly.express as px

from utils.data_loader import load_earthquakes
from utils.model import calculate_priority


def show():

    df = load_earthquakes()

    st.title("Priority Assessment")

    st.caption(
        "Comparative earthquake preparedness priority index"
    )

    st.divider()

    st.subheader("Model Settings")

    col1, col2 = st.columns(2)

    with col1:

        frequency = st.slider(
            "Earthquake Frequency",
            min_value=0,
            max_value=100,
            value=25,
            step=5
        )

        magnitude = st.slider(
            "Average Magnitude",
            min_value=0,
            max_value=100,
            value=25,
            step=5
        )

    with col2:

        shallow = st.slider(
            "Shallow Earthquakes",
            min_value=0,
            max_value=100,
            value=25,
            step=5
        )

        density = st.slider(
            "Population Density",
            min_value=0,
            max_value=100,
            value=25,
            step=5
        )

    total_weight = (
        frequency + magnitude + shallow + density
    )

    if total_weight == 0:
        st.warning(
            "At least one weight must be greater than zero."
        )
        return

    result = calculate_priority(
        df,
        frequency_weight=frequency,
        magnitude_weight=magnitude,
        shallow_weight=shallow,
        density_weight=density
    )

    st.divider()

    top_country = result.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Countries Analyzed",
        len(result)
    )

    col2.metric(
        "Highest Priority",
        top_country["country_name"]
    )

    col3.metric(
        "Highest Score",
        f'{top_country["priority_score"]:.2f}'
    )

    col4.metric(
        "Average Score",
        f'{result["priority_score"].mean():.2f}'
    )

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Priority Score by Country")

        fig = px.bar(
            result.sort_values("priority_score"),
            x="priority_score",
            y="country_name",
            orientation="h",
            color="priority_score",
            color_continuous_scale="Purples",
            text="priority_score",
            template="plotly_dark"
        )

        fig.update_traces(
            texttemplate="%{text:.2f}"
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Priority Score",
            yaxis_title="Country"
        )

        fig.update_xaxes(range=[0, 110])

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader("Model Weights")

        weights = {
            "Factor": [
                "Frequency",
                "Magnitude",
                "Shallow Events",
                "Population Density"
            ],
            "Weight": [
                frequency,
                magnitude,
                shallow,
                density
            ]
        }

        pie = px.pie(
            weights,
            names="Factor",
            values="Weight",
            hole=0.65,
            template="plotly_dark",
            color_discrete_sequence=[
                "#6366F1",
                "#8B5CF6",
                "#0EA5E9",
                "#14B8A6"
            ]
        )

        st.plotly_chart(
            pie,
            use_container_width=True
        )

    st.divider()

    st.subheader("Country Priority Ranking")

    ranking = result[
        [
            "rank",
            "country_name",
            "earthquake_count",
            "average_magnitude",
            "maximum_magnitude",
            "average_depth",
            "population_density",
            "priority_score"
        ]
    ].copy()

    ranking.columns = [
        "Rank",
        "Country",
        "Earthquakes",
        "Avg. Magnitude",
        "Max. Magnitude",
        "Avg. Depth (km)",
        "Population Density",
        "Priority Score"
    ]

    st.dataframe(
        ranking.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Country Details")

    selected_country = st.selectbox(
        "Select a country",
        result["country_name"].tolist()
    )

    country = result[
        result["country_name"] == selected_country
    ].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Earthquake Count",
        int(country["earthquake_count"])
    )

    col2.metric(
        "Average Magnitude",
        f'{country["average_magnitude"]:.2f}'
    )

    col3.metric(
        "Shallow Earthquakes",
        f'{country["shallow_share"] * 100:.1f}%'
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Population Density",
        f'{country["population_density"]:.2f}'
    )

    col2.metric(
        "Priority Score",
        f'{country["priority_score"]:.2f}'
    )

    col3.metric(
        "Priority Rank",
        int(country["rank"])
    )

    st.subheader("Country Factor Profile")

    factors = {
        "Factor": [
            "Frequency",
            "Magnitude",
            "Shallow Events",
            "Population Density"
        ],
        "Score": [
            country["frequency_normalized"] * 100,
            country["magnitude_normalized"] * 100,
            country["shallow_normalized"] * 100,
            country["density_normalized"] * 100
        ]
    }

    radar = px.line_polar(
        factors,
        r="Score",
        theta="Factor",
        line_close=True,
        template="plotly_dark",
        range_r=[0, 100]
    )

    radar.update_traces(
        fill="toself",
        line_color="#818CF8"
    )

    st.plotly_chart(
        radar,
        use_container_width=True
    )

    st.download_button(
        label="Download Priority Assessment",
        data=result.to_csv(index=False),
        file_name="earthquake_priority_results.csv",
        mime="text/csv"
    )

    st.divider()

    with st.expander("How is the Priority Score calculated?"):

        st.markdown("""
        The model uses four factors:

        - Earthquake frequency
        - Average magnitude
        - Share of shallow earthquakes
        - Population density

        Each factor is normalized using Min-Max
        normalization. The final score is calculated
        as a weighted average between 0 and 100.

        Higher scores indicate higher relative
        priority for further investigation and
        preparedness planning.
        """)

        st.latex(
            r"P_i = 100 \times "
            r"\frac{\sum_{j=1}^{4} w_j x_{ij}}"
            r"{\sum_{j=1}^{4} w_j}"
        )

    st.warning(
        "This index is not an earthquake prediction "
        "or an official seismic risk assessment. "
        "Population density represents national-level "
        "data, not local exposure near epicenters."
    )

    st.caption(
        "Sources: USGS 2025 and World Bank "
        "Population Density 2024."
    )
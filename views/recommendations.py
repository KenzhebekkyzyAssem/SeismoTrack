import streamlit as st
import plotly.express as px

from utils.data_loader import load_earthquakes
from utils.model import calculate_priority


def show():

    df = load_earthquakes()
    result = calculate_priority(df)

    st.title("Recommendations")

    st.caption(
        "Data-driven earthquake preparedness strategies"
    )

    st.divider()

    st.subheader("Key Findings")

    most_events = result.loc[
        result["earthquake_count"].idxmax()
    ]

    strongest = result.loc[
        result["maximum_magnitude"].idxmax()
    ]

    highest_density = result.loc[
        result["population_density"].idxmax()
    ]

    highest_priority = result.iloc[0]

    col1, col2 = st.columns(2)

    col1.metric(
        "Most Recorded Earthquakes",
        most_events["country_name"],
        f'{int(most_events["earthquake_count"])} events',
        delta_color="off"
    )

    col2.metric(
        "Maximum Recorded Magnitude",
        strongest["country_name"],
        f'M {strongest["maximum_magnitude"]:.1f}',
        delta_color="off"
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Highest Population Density",
        highest_density["country_name"],
        f'{highest_density["population_density"]:.1f} people/km²',
        delta_color="off"
    )

    col2.metric(
        "Highest Priority Score",
        highest_priority["country_name"],
        f'{highest_priority["priority_score"]:.2f}/100',
        delta_color="off"
    )

    st.divider()

    st.subheader("Priority Countries")

    top_countries = result.head(3)

    for _, country in top_countries.iterrows():

        with st.container(border=True):

            st.markdown(
                f'### #{int(country["rank"])} — '
                f'{country["country_name"]}'
            )

            st.progress(
                float(country["priority_score"] / 100)
            )

            st.write(
                f'Priority Score: '
                f'{country["priority_score"]:.2f}/100'
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Earthquakes",
                int(country["earthquake_count"])
            )

            col2.metric(
                "Average Magnitude",
                f'{country["average_magnitude"]:.2f}'
            )

            col3.metric(
                "Population Density",
                f'{country["population_density"]:.1f}'
            )

    st.divider()

    st.subheader("Country-Specific Recommendations")

    selected_country = st.selectbox(
        "Select a country",
        result["country_name"].tolist()
    )

    country = result[
        result["country_name"] == selected_country
    ].iloc[0]

    st.markdown(f"### {selected_country}")

    recommendations = []

    if country["frequency_normalized"] >= 0.5:

        recommendations.append(
            "Review seismic monitoring coverage and "
            "investigate areas with concentrated "
            "earthquake activity."
        )

    if country["magnitude_normalized"] >= 0.5:

        recommendations.append(
            "Prioritize detailed seismic hazard studies "
            "and review earthquake-resistant "
            "building standards."
        )

    if country["shallow_normalized"] >= 0.5:

        recommendations.append(
            "Assess local infrastructure vulnerability "
            "and emergency response readiness."
        )

    if country["density_normalized"] >= 0.5:

        recommendations.append(
            "Collect local population exposure data "
            "and review evacuation and shelter capacity."
        )

    if not recommendations:

        recommendations.append(
            "Maintain routine seismic monitoring "
            "and community preparedness activities."
        )

    for number, recommendation in enumerate(
        recommendations, start=1
    ):

        with st.container(border=True):

            st.markdown(f"**Recommendation {number}**")

            st.write(recommendation)

    st.divider()

    st.subheader("Preparedness Resource Simulation")

    st.caption(
        "Illustrative allocation of a hypothetical "
        "preparedness budget based on priority scores."
    )

    budget = st.number_input(
        "Available Budget (USD)",
        min_value=10000,
        max_value=10000000,
        value=1000000,
        step=10000
    )

    allocation = result.copy()

    total_score = allocation["priority_score"].sum()

    if total_score > 0:

        allocation["budget_share"] = (
            allocation["priority_score"] / total_score
        )

    else:

        allocation["budget_share"] = 1 / len(allocation)

    allocation["allocated_budget"] = (
        allocation["budget_share"] * budget
    )

    fig = px.bar(
        allocation.sort_values("allocated_budget"),
        x="allocated_budget",
        y="country_name",
        orientation="h",
        color="allocated_budget",
        color_continuous_scale="Purples",
        template="plotly_dark"
    )

    fig.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Allocated Budget (USD)",
        yaxis_title="Country"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    budget_table = allocation[
        [
            "rank",
            "country_name",
            "priority_score",
            "allocated_budget"
        ]
    ].copy()

    budget_table.columns = [
        "Rank",
        "Country",
        "Priority Score",
        "Allocated Budget (USD)"
    ]

    st.dataframe(
        budget_table.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Resource Allocation",
        data=allocation.to_csv(index=False),
        file_name="resource_allocation.csv",
        mime="text/csv"
    )

    st.divider()

    st.subheader("Model Limitations")

    st.markdown("""
    - The earthquake dataset covers recorded events
      in the selected study area during 2025.

    - Population density is based on national-level
      World Bank data from 2024.

    - National population density does not measure
      population exposure near earthquake epicenters.

    - The priority score depends on selected weights
      and normalization methods.

    - The budget simulation is hypothetical and
      does not include real implementation costs.

    - The model does not predict future earthquakes.
    """)

    st.warning(
        "The recommendations are exploratory planning "
        "suggestions, not official emergency decisions."
    )

    st.caption(
        "Sources: USGS Earthquake Catalog and World Bank."
    )
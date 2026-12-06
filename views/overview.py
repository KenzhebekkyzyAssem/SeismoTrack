import streamlit as st
import plotly.express as px
from utils.data_loader import load_earthquakes


def show():

    df = load_earthquakes()

    st.title("Earthquake Overview")
    st.caption(
        "Seismic activity across Central Asia and surrounding regions — 2025"
    )

    st.divider()

    countries = st.multiselect(
        "Select countries",
        options=sorted(df["country_name"].unique()),
        default=sorted(df["country_name"].unique())
    )

    magnitude_range = st.slider(
        "Magnitude range",
        min_value=float(df["mag"].min()),
        max_value=float(df["mag"].max()),
        value=(
            float(df["mag"].min()),
            float(df["mag"].max())
        ),
        step=0.1
    )

    filtered = df[
        (df["country_name"].isin(countries))
        & (df["mag"].between(*magnitude_range))
    ]

    if filtered.empty:
        st.warning("No earthquakes match the selected filters.")
        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Earthquakes",
        filtered["id"].nunique()
    )

    col2.metric(
        "Average Magnitude",
        f'{filtered["mag"].mean():.2f}'
    )

    col3.metric(
        "Maximum Magnitude",
        f'{filtered["mag"].max():.1f}'
    )

    col4.metric(
        "Average Depth",
        f'{filtered["depth"].mean():.1f} km'
    )

    st.divider()

    st.subheader("Earthquake Epicenters")

    map_fig = px.scatter_map(
        filtered,
        lat="latitude",
        lon="longitude",
        size="mag",
        color="magnitude_group",
        hover_name="place",
        hover_data=[
            "mag",
            "depth",
            "country_name"
        ],
        zoom=3.5,
        size_max=18,
        map_style="carto-darkmatter",
        height=500,
        center={
            "lat": filtered["latitude"].mean(),
            "lon": filtered["longitude"].mean()
        },
    )

    map_fig.update_layout(
        template="plotly_dark",
        autosize=True,
        margin=dict(l=10, r=10, t=10, b=60),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.05,
            xanchor="center",
            x=0.5,
            title_text=""
        )
    )

    st.plotly_chart(
        map_fig,
        use_container_width=True
    )

    left, right = st.columns(2)

    country_counts = (
        filtered.groupby("country_name")["id"]
        .nunique()
        .reset_index(name="earthquake_count")
        .sort_values("earthquake_count")
    )

    with left:

        st.subheader("Earthquakes by Country")

        country_fig = px.bar(
            country_counts,
            x="earthquake_count",
            y="country_name",
            orientation="h",
            text="earthquake_count",
            color="earthquake_count",
            color_continuous_scale="Purples",
            template="plotly_dark"
        )

        country_fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Earthquakes",
            yaxis_title="Country"
        )

        st.plotly_chart(
            country_fig,
            use_container_width=True
        )

    monthly = (
        filtered.groupby("month")["id"]
        .nunique()
        .reset_index(name="earthquake_count")
        .sort_values("month")
    )

    with right:

        st.subheader("Monthly Earthquake Frequency")

        monthly_fig = px.line(
            monthly,
            x="month",
            y="earthquake_count",
            markers=True,
            template="plotly_dark"
        )

        monthly_fig.update_traces(
            line_color="#818CF8",
            line_width=3
        )

        monthly_fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Earthquakes"
        )

        monthly_fig.update_xaxes(dtick=1)

        st.plotly_chart(
            monthly_fig,
            use_container_width=True
        )

    st.divider()

    with st.expander("View Earthquake Records"):

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Filtered Data",
            data=filtered.to_csv(index=False),
            file_name="filtered_earthquakes.csv",
            mime="text/csv"
        )

    st.caption(
        "Sources: USGS Earthquake Catalog and World Bank. "
        "Statistics represent the selected dataset, not all global earthquakes."
    )
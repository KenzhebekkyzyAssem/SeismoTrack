import streamlit as st
import plotly.express as px

from utils.data_loader import load_earthquakes
from utils.model import run_dbscan


def show():

    df = load_earthquakes()

    st.title("Cluster Analysis")
    st.caption("Geospatial earthquake clustering using DBSCAN")

    st.divider()

    st.subheader("Model Parameters")

    left, right = st.columns(2)

    with left:
        eps_km = st.slider(
            "Search Radius (km)",
            min_value=25,
            max_value=200,
            value=75,
            step=5
        )

    with right:
        min_samples = st.slider(
            "Minimum Samples",
            min_value=3,
            max_value=15,
            value=5
        )

    result = run_dbscan(
        df,
        eps_km=eps_km,
        min_samples=min_samples
    )

    total = len(result)

    clustered = result[result["cluster"] != -1]

    unclustered = result[result["cluster"] == -1]

    cluster_count = clustered["cluster"].nunique()

    coverage = len(clustered) / total * 100

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Detected Clusters",
        cluster_count
    )

    col2.metric(
        "Clustered Events",
        len(clustered)
    )

    col3.metric(
        "Unclustered Events",
        len(unclustered)
    )

    col4.metric(
        "Clustering Coverage",
        f"{coverage:.1f}%"
    )

    st.divider()

    st.subheader("Earthquake Cluster Map")

    show_noise = st.checkbox(
        "Show unclustered earthquakes",
        value=True
    )

    map_data = result if show_noise else clustered

    if not map_data.empty:

        fig = px.scatter_map(
            map_data,
            lat="latitude",
            lon="longitude",
            color="cluster_label",
            size="mag",
            hover_name="place",
            hover_data=[
                "mag",
                "depth",
                "country_name"
            ],
            color_discrete_map={
                "Unclustered": "#64748B"
            },
            zoom=3.5,
            size_max=15,
            map_style="carto-darkmatter",
            height=550,
            center={
                "lat": map_data["latitude"].mean(),
                "lon": map_data["longitude"].mean()
            }
        )

        fig.update_layout(
            template="plotly_dark",
            autosize=True,
            margin=dict(l=10, r=10, t=10, b=80),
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
            fig,
            use_container_width=True
        )

    else:
        st.info("No clusters found with these parameters.")

    st.divider()

    if not clustered.empty:

        cluster_summary = clustered.groupby(
            "cluster_label"
        ).agg(
            earthquake_count=("id", "nunique"),
            average_magnitude=("mag", "mean"),
            maximum_magnitude=("mag", "max"),
            average_depth=("depth", "mean")
        ).reset_index()

        cluster_summary = cluster_summary.sort_values(
            "earthquake_count",
            ascending=False
        )

        left, right = st.columns(2)

        with left:

            st.subheader("Earthquakes per Cluster")

            bar_fig = px.bar(
                cluster_summary,
                x="cluster_label",
                y="earthquake_count",
                color="cluster_label",
                text="earthquake_count",
                template="plotly_dark"
            )

            bar_fig.update_layout(
                showlegend=False,
                xaxis_title="Cluster",
                yaxis_title="Earthquakes",
                height=450,
                margin=dict(l=30, r=30, t=30, b=100),
                xaxis=dict(
                    tickangle=-45,
                    automargin=True
                )
            )

            st.plotly_chart(
                bar_fig,
                use_container_width=True
            )

        with right:

            st.subheader("Clustering Distribution")

            distribution = {
                "Category": [
                    "Clustered",
                    "Unclustered"
                ],
                "Events": [
                    len(clustered),
                    len(unclustered)
                ]
            }

            pie_fig = px.pie(
                distribution,
                names="Category",
                values="Events",
                hole=0.65,
                color="Category",
                color_discrete_map={
                    "Clustered": "#6366F1",
                    "Unclustered": "#64748B"
                },
                template="plotly_dark"
            )

            st.plotly_chart(
                pie_fig,
                use_container_width=True
            )

        st.subheader("Cluster Statistics")

        st.dataframe(
            cluster_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "Try increasing the radius or reducing "
            "the minimum number of samples."
        )

    st.download_button(
        label="Download Clustering Results",
        data=result.to_csv(index=False),
        file_name="earthquake_clusters.csv",
        mime="text/csv"
    )

    st.divider()

    with st.expander("How does DBSCAN work?"):

        st.markdown("""
        DBSCAN is an unsupervised machine learning
        algorithm that groups geographically close
        earthquake events.

        - **Search Radius:** Maximum neighborhood
          distance between events.

        - **Minimum Samples:** Minimum number of
          neighboring events required to form a
          dense region.

        - **Unclustered Events:** Events that do not
          belong to a detected cluster.

        The Haversine distance is used to calculate
        geographical distances on the Earth's surface.
        """)

    st.caption(
        "Clusters represent historical seismic activity. "
        "They do not predict future earthquakes."
    )
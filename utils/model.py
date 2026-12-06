import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN


EARTH_RADIUS_KM = 6371.0088


def run_dbscan(df, eps_km=75, min_samples=5):
    result = df.copy()

    coordinates = np.radians(
        result[["latitude", "longitude"]].to_numpy()
    )

    model = DBSCAN(
        eps=eps_km / EARTH_RADIUS_KM,
        min_samples=min_samples,
        metric="haversine",
        algorithm="ball_tree"
    )

    result["cluster"] = model.fit_predict(coordinates)

    result["cluster_label"] = result["cluster"].apply(
        lambda x: "Unclustered" if x == -1
        else f"Cluster {x + 1}"
    )

    return result


def normalize(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(0.0, index=series.index)

    return (series - minimum) / (maximum - minimum)


def calculate_priority(
    df,
    frequency_weight=25,
    magnitude_weight=25,
    shallow_weight=25,
    density_weight=25
):
    data = df.copy()

    data["is_shallow"] = data["depth"] < 70

    summary = data.groupby("country_name").agg(
        earthquake_count=("id", "nunique"),
        average_magnitude=("mag", "mean"),
        maximum_magnitude=("mag", "max"),
        average_depth=("depth", "mean"),
        shallow_share=("is_shallow", "mean"),
        population_density=("population_density", "mean")
    ).reset_index()

    summary["frequency_normalized"] = normalize(
        summary["earthquake_count"]
    )

    summary["magnitude_normalized"] = normalize(
        summary["average_magnitude"]
    )

    summary["shallow_normalized"] = normalize(
        summary["shallow_share"]
    )

    summary["density_normalized"] = normalize(
        summary["population_density"]
    )

    total_weight = (
        frequency_weight
        + magnitude_weight
        + shallow_weight
        + density_weight
    )

    if total_weight == 0:
        raise ValueError("Total weight must be greater than zero.")

    summary["priority_score"] = (
        summary["frequency_normalized"] * frequency_weight
        + summary["magnitude_normalized"] * magnitude_weight
        + summary["shallow_normalized"] * shallow_weight
        + summary["density_normalized"] * density_weight
    ) / total_weight * 100

    summary = summary.sort_values(
        "priority_score",
        ascending=False
    ).reset_index(drop=True)

    summary["rank"] = summary.index + 1

    return summary
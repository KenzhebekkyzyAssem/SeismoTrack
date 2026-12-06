import pandas as pd
import streamlit as st
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def load_earthquakes():
    return pd.read_csv(
        DATA_DIR / "usgs_population_integrated.csv"
    )


@st.cache_data
def load_clusters():
    return pd.read_csv(
        DATA_DIR / "earthquake_clusters.csv"
    )


@st.cache_data
def load_priority():
    return pd.read_csv(
        DATA_DIR / "earthquake_country_priority.csv"
    )
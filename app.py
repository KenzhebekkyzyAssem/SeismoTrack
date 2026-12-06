import streamlit as st
from pathlib import Path

from views import overview
from views import cluster_analysis
from views import priority_assessment
from views import recommendations
from streamlit_option_menu import option_menu


st.set_page_config(
    page_title="SeismoTrack",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)


css_path = Path(__file__).parent / "assets" / "style.css"

if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )


with st.sidebar:

    st.markdown("""
    <div class="brand-logo">
        <div class="brand-icon">
            <svg width="28" height="28"
                viewBox="0 0 28 28"
                    fill="none">
                <path d="M1 14 H7 L10 5 L15 23 L19 9 L22 14 H27"
                    stroke="white"
                    stroke-width="2.5"
                    stroke-linecap="round"
                    stroke-linejoin="round"/>
            </svg>
        </div>
        <div>
            <div class="brand-title">SeismoTrack</div>
            <div class="brand-subtitle">SEISMIC INTELLIGENCE</div>
            </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = option_menu(
    menu_title=None,
    options=[
        "Overview",
        "Cluster Analysis",
        "Priority Assessment",
        "Recommendations"
    ],
    icons=[
        "grid-1x2",
        "geo-alt",
        "bar-chart-line",
        "clipboard-check"
    ],
    default_index=0,
    styles={
        "container": {
            "padding": "0!important",
            "background-color": "transparent"
        },
        "icon": {
            "color": "#A5B4FC",
            "font-size": "18px"
        },
        "nav-link": {
            "font-size": "14px",
            "text-align": "left",
            "margin": "5px 0",
            "padding": "14px",
            "color": "#CBD5E1",
            "--hover-color": "#202940"
        },
        "nav-link-selected": {
            "background-color": "#6366F1",
            "color": "#FFFFFF",
            "font-weight": "600"
        }
    }
)

    st.divider()

    st.markdown("### Data Sources")

    st.markdown("""
    - [USGS Earthquake Catalog](https://earthquake.usgs.gov/)
    - [World Bank](https://data.worldbank.org/indicator/EN.POP.DNST)
    """)

    st.divider()

    st.caption("CSS 330 Final Project")
    st.caption("Data Wrangling and Visualization")


if page == "Overview":
    overview.show()

elif page == "Cluster Analysis":
    cluster_analysis.show()

elif page == "Priority Assessment":
    priority_assessment.show()

elif page == "Recommendations":
    recommendations.show()


st.markdown("""
<div class="custom-footer">
    SEISMOTRACK &nbsp;·&nbsp; 2026
    <br><br>
    CSS 330 — Data Wrangling and Visualization
    <br>
    Educational Research Project
</div>
""", unsafe_allow_html=True)
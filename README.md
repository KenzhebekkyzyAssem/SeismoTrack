# SeismoTrack

### Seismic Intelligence & Priority Assessment System

CSS 330 — Data Wrangling and Visualization
Final Project

## About the Project

SeismoTrack is an interactive web application for
analyzing recorded earthquake activity across
Central Asia and surrounding regions.

The project combines earthquake records with
population density data to support exploratory
preparedness planning.

## Features

- Interactive earthquake maps
- Country and magnitude filters
- Geospatial analysis using DBSCAN
- Adjustable clustering parameters
- Weighted priority assessment
- Country-specific recommendations
- Resource allocation simulation
- CSV export

## Data Sources

- USGS Earthquake Catalog (2025)
  https://earthquake.usgs.gov/

- World Bank Population Density (2024)
  https://data.worldbank.org/indicator/EN.POP.DNST

## Technologies

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- Scikit-learn

## Advanced Methods

- DBSCAN Clustering
- Haversine Distance
- Min-Max Normalization
- Weighted Priority Score
- Resource Allocation Simulation

## Installation

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Limitations

The application does not predict future earthquakes.
Population density represents national-level data.
Priority scores are exploratory indicators, not
official seismic risk assessments.
Budget allocation is hypothetical.

## Academic Project

CSS 330 — Data Wrangling and Visualization
SDU University, 2026
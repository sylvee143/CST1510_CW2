# CST1510 CW2 - Earthquake App

A Streamlit app to explore 500 earthquake records, manage records, and ask AI questions about the data. It is for anyone who wants to search, filter, and understand abiut the earthquake data without writing code.

**Data:** 500 most recent earthquakes with magnitude 2.5+ from the USGS Earthquake Catalog API (https://earthquake.usgs.gov/fdsnws/event/1/query), saved to `DATA/raw.csv` by `fetch_data.py`

## How to run

1. Open this folder in VS Code
2. In Terminal, run:

```bash
python -m pip install -r requirements.txt
python fetch_data.py   # get the data from the API
python load_data.py    # put it in the database
streamlit run main.py  # start the app

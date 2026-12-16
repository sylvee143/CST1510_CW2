# Earthquake Monitoring Data App

GitHub Repository: https://github.com/sylvee143/CST1510_CW2
Live app: https://cst1510-cw2.streamlit.app

Look at earthquakes around the world. Filter them, see them on a map, change records, and ask the AI about the data you are looking at.

Data is from USGS, 500 most recent quakes.

## What it does

Make an account, log in, then you can use it.

Data shows the table, with search and a mag slider. Dashboard shows the map and charts. Manage lets you add, edit, or delete a record, with validation. Ask AI answers only from the filtered data you are looking at. It shows only the latest answer, no history.

You can download the filtered data as CSV.

## Install

You need Python 3.11 or newer. I used 3.13 locally.

```bash
pip install -r requirements.txt
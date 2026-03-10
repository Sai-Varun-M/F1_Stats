# 🏎️ F1 Data Analysis & Live Telemetry Dashboard

A clean, interactive Streamlit web application that uses the `fastf1` and `plotly` Python packages to analyze historical Formula 1 data and map live telemetry.

## Features
- **Past Race Analysis**: View session results, compare driver lap times, and analyze telemetry (speed, throttle, brake, gear) and tire strategies for any past race session.
- **Circuit Track Mapping**: View an accurate 2D representation of any F1 circuit by parsing physical X/Y telemetry data.
- **Live Event Tracker**: Real-time integration skeleton to display the track layout alongside a dashboard leaderboard.

## Prerequisites
- Python 3.9+
- pip

## Installation

1. Clone or download this repository.
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Dashboard

Start the application using Streamlit:
```bash
streamlit run app.py
```
This will automatically open the UI in your default web browser (typically at http://localhost:8501).

## Usage
- The application will cache F1 data locally in a `cache/` folder automatically. The first time you load a specific session (like the 2023 Monaco Grand Prix), it may take 10-20 seconds to download the telemetry securely from the FIA servers. Subsequent loads of the same session will be nearly instantaneous. 
- Use the sidebar on the left to navigate between **Past Race Analysis** and the **Live Event Tracker**. 
- Wait for the loading spinners to complete before interacting with the graphs.

import fastf1
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from fastf1.livetiming.data import LiveTimingData

def get_track_layout(year, event, session_type):
    # We load a past session's telemetry to get the X/Y coordinates of the track.
    session = fastf1.get_session(year, event, session_type)
    with st.spinner("Loading track map telemetry..."):
        session.load(weather=False, messages=False)
    
    if session.laps.empty:
        return None
        
    fastest_lap = session.laps.pick_fastest()
    tel = fastest_lap.get_telemetry()
    return tel

def plot_track_map(tel):
    if tel is None or tel.empty:
        st.error("No telemetry available to build track map.")
        return
        
    x = tel['X']
    y = tel['Y']
    
    fig = go.Figure()
    
    # Base track layout
    fig.add_trace(go.Scatter(
        x=x, y=y,
        mode='lines',
        line=dict(color='gray', width=4),
        name='Track Layout',
    ))
    
    # In a real live environment, we would overplot driver X/Y coordinates here
    # For demonstration, we just show the start/finish line
    try:
        start_x = x.iloc[0]
        start_y = y.iloc[0]
        fig.add_trace(go.Scatter(
            x=[start_x], y=[start_y],
            mode='markers',
            marker=dict(size=12, color='green', symbol='square'),
            name='Start/Finish'
        ))
    except:
        pass

    fig.update_layout(
        title="Live Track Map (Simulated Overlay)",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, scaleanchor="x", scaleratio=1),
        margin=dict(l=0, r=0, t=40, b=0),
        height=600
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_dummy_leaderboard(session_loaded):
    st.subheader("Leaderboard")
    if not session_loaded:
        st.info("Load a circuit to see the leaderboard.")
        return
        
    # Simulated live leaderboard
    df = pd.DataFrame({
        'POS': [1, 2, 3, 4, 5],
        'DRIVER': ['VER', 'NOR', 'HAM', 'LEC', 'SAI'],
        'GAP': ['Interval', '+2.341', '+5.123', '+8.901', '+10.233'],
        'TYRE': ['M', 'H', 'M', 'S', 'H']
    })
    
    # Use st.dataframe for a neat table
    st.dataframe(df, hide_index=True, use_container_width=True)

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
        line=dict(color='#e10600', width=6),
        name='Track Layout',
        hoverinfo='skip'
    ))
    
    # In a real live environment, we would overplot driver X/Y coordinates here
    # For demonstration, we just show some dummy driver positions
    try:
        start_x = x.iloc[0]
        start_y = y.iloc[0]
        
        # Simulate two cars battling
        offset = len(x) // 10
        
        fig.add_trace(go.Scatter(
            x=[start_x], y=[start_y],
            mode='markers+text',
            text=['VER'],
            textposition="top center",
            textfont=dict(color='#0600ef', size=14, family="Outfit, sans-serif"),
            marker=dict(size=14, color='#0600ef', symbol='circle', line=dict(color='white', width=2)),
            name='VER',
            hoverinfo="text",
            hovertext="VER<br>P1"
        ))
        
        fig.add_trace(go.Scatter(
            x=[x.iloc[offset]], y=[y.iloc[offset]],
            mode='markers+text',
            text=['NOR'],
            textposition="top center",
            textfont=dict(color='#ff8700', size=14, family="Outfit, sans-serif"),
            marker=dict(size=14, color='#ff8700', symbol='circle', line=dict(color='white', width=2)),
            name='NOR',
            hoverinfo="text",
            hovertext="NOR<br>P2"
        ))
    except:
        pass

    fig.update_layout(
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, scaleanchor="x", scaleratio=1),
        margin=dict(l=0, r=0, t=10, b=0),
        height=500,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_dummy_leaderboard(session_loaded):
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
    st.dataframe(
        df, 
        hide_index=True, 
        use_container_width=True,
    )

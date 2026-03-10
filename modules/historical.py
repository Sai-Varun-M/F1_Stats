import fastf1
import fastf1.plotting
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

fastf1.plotting.setup_mpl(misc_mpl_mods=False)

def load_session(year, grand_prix, session_type):
    # FastF1 offline caching will handle the speedup
    session = fastf1.get_session(year, grand_prix, session_type)
    with st.spinner(f"Loading {year} {grand_prix} {session_type}..."):
        session.load()
    return session

def plot_session_results(session):
    st.subheader("Session Results")
    results = session.results
    if results is None or results.empty:
        st.warning("No results available for this session.")
        return
        
    df = results[['Position', 'DriverNumber', 'BroadcastName', 'Abbreviation', 'TeamName', 'Time', 'Status', 'Points']].copy()
    # Convert timedelta to string for display if needed
    df['Time'] = df['Time'].astype(str).str.replace('0 days ', '')
    st.dataframe(df, use_container_width=True, hide_index=True)

def plot_lap_times(session, driver1, driver2):
    st.subheader(f"Lap Times: {driver1} vs {driver2}")
    try:
        laps_d1 = session.laps.pick_drivers(driver1)
        laps_d2 = session.laps.pick_drivers(driver2)
        
        # Convert timedelta lap times to seconds for plotting
        laps_d1 = laps_d1.copy()
        laps_d2 = laps_d2.copy()
        laps_d1['LapTime_s'] = laps_d1['LapTime'].dt.total_seconds()
        laps_d2['LapTime_s'] = laps_d2['LapTime'].dt.total_seconds()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=laps_d1['LapNumber'], y=laps_d1['LapTime_s'], mode='lines+markers', name=driver1))
        fig.add_trace(go.Scatter(x=laps_d2['LapNumber'], y=laps_d2['LapTime_s'], mode='lines+markers', name=driver2))
        
        fig.update_layout(xaxis_title="Lap Number", yaxis_title="Lap Time (s)", hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Could not load lap times: {e}")

def plot_fastest_lap_telemetry(session, driver1, driver2):
    st.subheader(f"Fastest Lap Telemetry: {driver1} vs {driver2}")
    try:
        lap_d1 = session.laps.pick_drivers(driver1).pick_fastest()
        lap_d2 = session.laps.pick_drivers(driver2).pick_fastest()
        
        tel_d1 = lap_d1.get_telemetry()
        tel_d2 = lap_d2.get_telemetry()
        
        # Color based on fastf1 driver colors if available, otherwise default
        c1 = fastf1.plotting.driver_color(driver1)
        c2 = fastf1.plotting.driver_color(driver2)
        
        # 1. Speed
        fig_speed = go.Figure()
        fig_speed.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['Speed'], name=f"{driver1} Speed", line=dict(color=c1)))
        fig_speed.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['Speed'], name=f"{driver2} Speed", line=dict(color=c2)))
        fig_speed.update_layout(title="Speed", xaxis_title="Distance (m)", yaxis_title="Speed (km/h)", hovermode="x unified")
        st.plotly_chart(fig_speed, use_container_width=True)
        
        # 2. Throttle & Brake
        fig_inputs = go.Figure()
        fig_inputs.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['Throttle'], name=f"{driver1} Throttle", line=dict(color=c1, dash='solid')))
        fig_inputs.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['Throttle'], name=f"{driver2} Throttle", line=dict(color=c2, dash='solid')))
        
        # Normalize brake to 0-100% for plotting on same axis as throttle
        fig_inputs.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['Brake']*100, name=f"{driver1} Brake", line=dict(color=c1, dash='dot')))
        fig_inputs.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['Brake']*100, name=f"{driver2} Brake", line=dict(color=c2, dash='dot')))
        fig_inputs.update_layout(title="Throttle and Brake", xaxis_title="Distance (m)", yaxis_title="Percentage (%)", hovermode="x unified")
        st.plotly_chart(fig_inputs, use_container_width=True)
        
        # 3. Gear
        fig_gear = go.Figure()
        fig_gear.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['nGear'], name=f"{driver1} Gear", line=dict(color=c1)))
        fig_gear.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['nGear'], name=f"{driver2} Gear", line=dict(color=c2)))
        fig_gear.update_layout(title="Gear Selection", xaxis_title="Distance (m)", yaxis_title="Gear", hovermode="x unified")
        st.plotly_chart(fig_gear, use_container_width=True)
        
    except Exception as e:
        st.error(f"Could not load telemetry: {e}")

def plot_tire_strategy(session):
    st.subheader("Tire Strategy")
    laps = session.laps
    if laps.empty:
        st.warning("No lap data available for tire strategy.")
        return
        
    drivers = pd.unique(laps['Driver'])
    
    fig = go.Figure()
    
    # Manual fallback for compound colors
    compound_colors = {
        'SOFT': '#FF3333',
        'MEDIUM': '#FFE541',
        'HARD': '#EBEBEB',
        'INTERMEDIATE': '#39B54A',
        'WET': '#00AEEF',
    }
    
    for driver in drivers:
        driver_laps = laps.pick_drivers(driver)
        
        if driver_laps.empty:
            continue
            
        stints = driver_laps[['Driver', 'Stint', 'Compound', 'LapNumber']].groupby(
            ['Driver', 'Stint', 'Compound']
        ).agg(
            StartLap=('LapNumber', 'min'), 
            EndLap=('LapNumber', 'max')
        ).reset_index()
        
        for _, stint in stints.iterrows():
            compound = str(stint['Compound'])
            color = compound_colors.get(compound, '#FFFFFF') # default to white format
            if pd.isna(stint['StartLap']) or pd.isna(stint['EndLap']):
                continue
                
            fig.add_trace(go.Bar(
                y=[driver],
                x=[stint['EndLap'] - stint['StartLap'] + 1],
                base=[stint['StartLap'] - 1],
                orientation='h',
                marker=dict(color=color, line=dict(color='black', width=1)),
                name=compound,
                showlegend=False,
                hoverinfo="text",
                hovertext=f"{compound} (Laps {stint['StartLap']}-{stint['EndLap']})"
            ))
            
    fig.update_layout(
        xaxis_title="Lap Number",
        yaxis_title="Driver",
        barmode='stack',
        height=600,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    # Reverse y-axis to match finishing order if list ordered correctly
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)

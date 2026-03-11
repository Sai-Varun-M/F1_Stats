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
        session.load(telemetry=True)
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
        
        fig.update_layout(
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Lap Number", 
            yaxis_title="Lap Time (s)", 
            hovermode="x unified",
            xaxis=dict(showgrid=True, gridcolor='#333333'),
            yaxis=dict(showgrid=True, gridcolor='#333333')
        )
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
        try:
            c1 = fastf1.plotting.driver_color(driver1)
        except AttributeError:
            c1 = '#1f77b4'
            
        try:
            c2 = fastf1.plotting.driver_color(driver2)
        except AttributeError:
            c2 = '#ff7f0e'
        
        # 1. Speed
        fig_speed = go.Figure()
        fig_speed.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['Speed'], name=f"{driver1} Speed", line=dict(color=c1)))
        fig_speed.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['Speed'], name=f"{driver2} Speed", line=dict(color=c2)))
        fig_speed.update_layout(
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title="Speed", 
            xaxis_title="Distance (m)", 
            yaxis_title="Speed (km/h)", 
            hovermode="x unified",
            xaxis=dict(showgrid=True, gridcolor='#333333'),
            yaxis=dict(showgrid=True, gridcolor='#333333')
        )
        st.plotly_chart(fig_speed, use_container_width=True)
        
        # 2. Throttle & Brake
        fig_inputs = go.Figure()
        fig_inputs.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['Throttle'], name=f"{driver1} Throttle", line=dict(color=c1, dash='solid')))
        fig_inputs.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['Throttle'], name=f"{driver2} Throttle", line=dict(color=c2, dash='solid')))
        
        # Normalize brake to 0-100% for plotting on same axis as throttle
        fig_inputs.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['Brake']*100, name=f"{driver1} Brake", line=dict(color=c1, dash='dot')))
        fig_inputs.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['Brake']*100, name=f"{driver2} Brake", line=dict(color=c2, dash='dot')))
        fig_inputs.update_layout(
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title="Throttle and Brake", 
            xaxis_title="Distance (m)", 
            yaxis_title="Percentage (%)", 
            hovermode="x unified",
            xaxis=dict(showgrid=True, gridcolor='#333333'),
            yaxis=dict(showgrid=True, gridcolor='#333333')
        )
        st.plotly_chart(fig_inputs, use_container_width=True)
        
        # 3. Gear
        fig_gear = go.Figure()
        fig_gear.add_trace(go.Scatter(x=tel_d1['Distance'], y=tel_d1['nGear'], name=f"{driver1} Gear", line=dict(color=c1)))
        fig_gear.add_trace(go.Scatter(x=tel_d2['Distance'], y=tel_d2['nGear'], name=f"{driver2} Gear", line=dict(color=c2)))
        fig_gear.update_layout(
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title="Gear Selection", 
            xaxis_title="Distance (m)", 
            yaxis_title="Gear", 
            hovermode="x unified",
            xaxis=dict(showgrid=True, gridcolor='#333333'),
            yaxis=dict(showgrid=True, gridcolor='#333333')
        )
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
    
    # Pirelli authentic tire compound colors for F1
    compound_colors = {
        'SOFT': '#FF2800',       # Pirelli Red
        'MEDIUM': '#EBD25F',     # Pirelli Yellow
        'HARD': '#FFFFFF',       # Pirelli White
        'INTERMEDIATE': '#39B54A', # Pirelli Green
        'WET': '#00AEEF',        # Pirelli Blue
    }
    
    legend_html = " | ".join(
        [f"<span style='color: {color}; font-size: 16px; margin-right: 2px;'>■</span> <span>{compound}</span>" 
         for compound, color in compound_colors.items()]
    )
    st.markdown(f"<div style='margin-bottom: 20px; font-size: 15px;'><b>Tire Legend:</b> &nbsp; {legend_html}</div>", unsafe_allow_html=True)
    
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
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis_title="Lap Number",
        yaxis_title="Driver",
        barmode='stack',
        height=600,
        margin=dict(l=0, r=0, t=30, b=0),
        xaxis=dict(showgrid=True, gridcolor='#333333')
    )
    # Reverse y-axis to match finishing order if list ordered correctly
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)

def plot_race_replay(session):
    st.subheader("On-Track Race Replay")
    st.markdown("Watch the drivers battle on track! Click **Play Replay ▶** below.")
    
    with st.spinner("Processing telemetry for replay (this may take a moment)..."):
        # 1. Get track layout from fastest lap
        if session.laps.empty:
            st.warning("No lap data available.")
            return
            
        fastest_lap = session.laps.pick_fastest()
        track_tel = fastest_lap.get_telemetry()
        track_x = track_tel['X']
        track_y = track_tel['Y']

        # 2. Extract driver position data
        if not hasattr(session, 'pos_data') or not session.pos_data:
            st.warning("No position data available for this session.")
            return
            
        drivers = list(session.pos_data.keys())
        if not drivers:
            st.warning("No drivers found in position data.")
            return
            
        # Find global min and max SessionTime
        min_time = min([session.pos_data[d]['SessionTime'].min() for d in drivers])
        max_time = max([session.pos_data[d]['SessionTime'].max() for d in drivers])
        
        # We sample every 10 seconds to keep the frame count reasonable (~500-600 frames)
        timestamps = pd.timedelta_range(start=min_time, end=max_time, freq='10s')
        target_df = pd.DataFrame({'SessionTime': timestamps})
        
        # Get driver abbreviations for labels
        driver_abbr = {}
        if hasattr(session, 'results') and session.results is not None:
            for d in drivers:
                # Results index usually matches the driver number (as string) or contains it
                try:
                    abbr = session.results.loc[session.results['DriverNumber'] == str(d), 'Abbreviation'].iloc[0]
                    driver_abbr[d] = abbr
                except Exception:
                    driver_abbr[d] = str(d)
        else:
            driver_abbr = {d: str(d) for d in drivers}
        
        driver_positions = {}
        for d in drivers:
            d_pos = session.pos_data[d].dropna(subset=['X', 'Y', 'SessionTime'])
            # FastF1 pos data might not be perfectly monotonically increasing in some edge cases, so sort
            d_pos = d_pos.sort_values('SessionTime')
            
            # Interpolate coordinates at our target timestamps
            merged = pd.merge_asof(target_df, d_pos[['SessionTime', 'X', 'Y', 'Status']], on='SessionTime', direction='nearest', tolerance=pd.Timedelta('5s'))
            driver_positions[d] = merged
            
    # 3. Build the Plotly Animation with Subplots
    from plotly.subplots import make_subplots
    fig = make_subplots(
        rows=1, cols=2, 
        column_widths=[0.75, 0.25], 
        specs=[[{"type": "scatter"}, {"type": "bar"}]],
        horizontal_spacing=0.05
    )

    # Base track layout trace (index 0, Row 1, Col 1)
    fig.add_trace(go.Scatter(
        x=track_x, y=track_y,
        mode='lines',
        line=dict(color='#333333', width=8),
        name='Track Layout',
        hoverinfo='skip'
    ), row=1, col=1)
    
    # Base driver traces for Track Map (index 1 to N, Row 1, Col 1)
    import plotly.colors as pc
    fallback_colors = pc.qualitative.Plotly * 3
    driver_colors_list = []
    
    for i, d in enumerate(drivers):
        try:
            color = fastf1.plotting.driver_color(d)
        except AttributeError:
            color = fallback_colors[i]
        driver_colors_list.append(color)
            
        initial_x = driver_positions[d]['X'].iloc[0]
        initial_y = driver_positions[d]['Y'].iloc[0]
        abbr = driver_abbr.get(d, str(d))
        
        fig.add_trace(go.Scatter(
            x=[initial_x] if not pd.isna(initial_x) else [0],
            y=[initial_y] if not pd.isna(initial_y) else [0],
            mode='markers+text',
            name=abbr,
            text=[abbr],
            textposition="top center",
            textfont=dict(color=color, size=12, family="Outfit, sans-serif"),
            hoverinfo="text",
            hovertext=[f"Driver: {abbr}<br>Status: On Track"],
            marker=dict(size=12, color=color, line=dict(color='white', width=1))
        ), row=1, col=1)
        
    # Leaderboard Base Trace (index N+1, Row 1, Col 2)
    # We initialize it with the starting positions (using Status or simply index order if position not perfectly known)
    # For a robust leaderboard, we calculate distance from start or just rely on 'Position' from session.pos_data if available.
    # FastF1 pos_data doesn't always have live 'Position'. We will use the driver order from session.results or just the driver list order as initial
    
    initial_y_bars = [driver_abbr.get(d, str(d)) for d in drivers]
    # Reverse so P1 is at the top
    initial_y_bars.reverse()
    initial_x_bars = [1] * len(drivers) # dummy values
    
    fig.add_trace(go.Bar(
        x=initial_x_bars,
        y=initial_y_bars,
        orientation='h',
        marker=dict(color=list(reversed(driver_colors_list))),
        name='Leaderboard',
        hoverinfo='skip',
        text=initial_y_bars,
        textposition='inside',
        insidetextanchor='middle',
        textfont=dict(color='white', size=12, family="Outfit, sans-serif")
    ), row=1, col=2)
        
    # Animation Frames
    frames = []
    
    # To animate the leaderboard, we need a proxy for race position. 
    # If the session has laps data, we can try to join laps data to get interpolatable positions,
    # or simple distance. But pos_data doesn't strictly give 1..20 position cleanly per millisecond.
    # As an approximation, we can use the order of X,Y progression, or if session.laps is available, fallback to lap positions.
    # We will use lap positions to determine leaderboard order to ensure it matches the physical race accurately.
    
    # Extract all laps with Sector times to calculate progress more granularly
    laps_df = session.laps[['Driver', 'LapNumber', 'Position', 'Time', 'LapStartTime', 'Sector1SessionTime', 'Sector2SessionTime', 'Sector3SessionTime']].dropna(subset=['Time'])
    
    for idx in range(len(timestamps)):
        current_time = timestamps[idx]
        frame_data = []
        
        # Trace 0: Track (stays same)
        frame_data.append(go.Scatter(x=track_x, y=track_y))
        
        # Determine Leaderboard Order for this frame
        current_positions = []
        
        # Trace 1-N: Drivers on track
        for i, d in enumerate(drivers):
            x_val = driver_positions[d]['X'].iloc[idx]
            y_val = driver_positions[d]['Y'].iloc[idx]
            status = driver_positions[d]['Status'].iloc[idx]
            abbr = driver_abbr.get(d, str(d))
            
            frame_data.append(go.Scatter(
                x=[x_val] if not pd.isna(x_val) else [None],
                y=[y_val] if not pd.isna(y_val) else [None],
                text=[abbr],
                hovertext=[f"Driver: {abbr}<br>Status: {status}"]
            ))
            
            # Leaderboard Sorting Logic:
            # We want to sort by: 1. Laps Completed (descending), 2. Progress in current lap (descending)
            
            d_laps_completed = laps_df[(laps_df['Driver'] == d) & (laps_df['Time'] <= current_time)]
            d_current_lap = laps_df[(laps_df['Driver'] == d) & (laps_df['LapStartTime'] <= current_time) & (laps_df['Time'] > current_time)]
            
            lap_count = len(d_laps_completed)
            progress = 0.0
            
            if not d_current_lap.empty:
                # Driver is currently on a lap, calculate approximate progress
                curr_lap_data = d_current_lap.iloc[0]
                lap_start = curr_lap_data['LapStartTime']
                
                # Check sectors to give better progressive sorting
                if not pd.isna(curr_lap_data['Sector1SessionTime']) and current_time > curr_lap_data['Sector1SessionTime']:
                    progress = 0.33
                    if not pd.isna(curr_lap_data['Sector2SessionTime']) and current_time > curr_lap_data['Sector2SessionTime']:
                        progress = 0.66
                else:
                    progress = 0.1 # Just started lap
                    
                # Add tiny micro-progress based on raw time past sector to break ties
                time_into_lap = (current_time - lap_start).total_seconds()
                progress += (time_into_lap / 10000.0) # small tiebreaker
                
            elif lap_count > 0:
                # Finished or between laps
                progress = 1.0
                
            # Tiebreaker based on historical position if completely tied
            base_pos = 0
            if lap_count > 0:
                 base_pos = d_laps_completed.iloc[-1]['Position']
                 
            # If status isn't OnTrack/PitTrack, penalize
            is_active = 1 if status in ['OnTrack', 'PitTrack', 'Finished'] else 0
                 
            # Sort Key: Active (1/0) max, LapCount max, Progress max, BasePos min
            sort_score = (is_active * 100000) + (lap_count * 1000) + progress - (base_pos / 100.0)
                 
            current_positions.append({
                'abbr': abbr, 
                'score': sort_score, 
                'color': driver_colors_list[i]
            })
            
        # Sort current positions to build leaderboard (Descending score)
        current_positions.sort(key=lambda x: x['score'], reverse=True)
        
        # Reverse because Plotly horizontal bars draw from bottom to top
        current_positions.reverse()
        y_bars = [p['abbr'] for p in current_positions]
        x_bars = [1] * len(drivers) # We just want identical width bars acting as names
        c_bars = [p['color'] for p in current_positions]
        
        # Trace N+1: Leaderboard
        frame_data.append(go.Bar(
            x=x_bars,
            y=y_bars,
            marker=dict(color=c_bars),
            text=y_bars
        ))
            
        frames.append(go.Frame(data=frame_data, name=str(idx)))
        
    fig.frames = frames

    # 4. Layout & Play Button
    fig.update_layout(
        updatemenus=[
            dict(
                type="buttons",
                buttons=[
                    dict(label="Play Replay ▶",
                          method="animate",
                          args=[None, {"frame": {"duration": 200, "redraw": False},
                                       "fromcurrent": True, "transition": {"duration": 100, "easing": "linear"}}]),
                    dict(label="Pause ⏸",
                          method="animate",
                          args=[[None], {"frame": {"duration": 0, "redraw": False},
                                         "mode": "immediate",
                                         "transition": {"duration": 0}}])
                ],
                direction="left",
                pad={"r": 10, "t": 20},
                showactive=False,
                x=0.05,
                xanchor="right",
                y=1.08,
                yanchor="bottom",
                font=dict(color="#e10600"),
                bgcolor="#1a1a24",
                bordercolor="#e10600"
            )
        ],
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, scaleanchor="x", scaleratio=1),
        xaxis2=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 1.2]),
        yaxis2=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=700,
        margin=dict(l=0, r=0, t=60, b=0),
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

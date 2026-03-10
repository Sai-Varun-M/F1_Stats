import streamlit as st
import fastf1
import os

# Setup page configuration
st.set_page_config(page_title="F1 Data Dashboard", page_icon="🏎️", layout="wide")

# Setup cache directory for fastf1
CACHE_DIR = os.path.join(os.path.dirname(__file__), 'cache')
os.makedirs(CACHE_DIR, exist_ok=True)
fastf1.Cache.enable_cache(CACHE_DIR)

def main():
    st.title("🏎️ F1 Data Analysis & Live Telemetry")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Select Tab", ["Past Race Analysis", "Live Event Tracker"])
    
    if page == "Past Race Analysis":
        show_past_analysis()
    elif page == "Live Event Tracker":
        show_live_tracker()

def show_past_analysis():
    st.header("Past Race Analysis")
    import datetime
    current_year = datetime.date.today().year
    
    # Selection controls
    col1, col2, col3 = st.columns(3)
    with col1:
        year = st.selectbox("Select Year", list(reversed(range(2020, current_year + 1))))
    
    with st.spinner("Loading schedule..."):
        schedule = fastf1.get_event_schedule(year)
        # Filter out testing events where possible
        events = schedule[schedule['EventFormat'] != 'testing']['EventName'].tolist() if 'EventFormat' in schedule.columns else schedule['EventName'].tolist()
    
    with col2:
        event = st.selectbox("Select Grand Prix", events)
    
    with col3:
        session_type = st.selectbox("Select Session", ["Race", "Qualifying", "Sprint", "Sprint Shootout", "FP1", "FP2", "FP3"])
        
    session_map = {"Race": "R", "Qualifying": "Q", "Sprint": "S", "Sprint Shootout": "SS", "FP1": "FP1", "FP2": "FP2", "FP3": "FP3"}
    
    if st.button("Load Session Data", type="primary"):
        from modules.historical import load_session, plot_session_results, plot_lap_times, plot_fastest_lap_telemetry, plot_tire_strategy
        try:
            session = load_session(year, event, session_map[session_type])
            st.session_state['loaded_session'] = session
            st.success("Session loaded successfully!")
        except Exception as e:
            st.error(f"Error loading session: {e}")
            
    # If session is loaded, display data
    if 'loaded_session' in st.session_state:
        session = st.session_state['loaded_session']
        from modules.historical import plot_session_results, plot_lap_times, plot_fastest_lap_telemetry, plot_tire_strategy
        
        plot_session_results(session)
        
        st.divider()
        st.subheader("Compare Telemetry")
        if session.results is not None and not session.results.empty:
            drivers = session.results['Abbreviation'].dropna().tolist()
            if len(drivers) > 1:
                tc1, tc2 = st.columns(2)
                with tc1:
                    d1 = st.selectbox("Driver 1", drivers, index=0)
                with tc2:
                    d2 = st.selectbox("Driver 2", drivers, index=min(1, len(drivers)-1))
                
                # Checkbox or button to render plots (avoids auto-render lag)
                if st.button("Render Comparison Plots"):
                    with st.spinner("Generating plots..."):
                        plot_lap_times(session, d1, d2)
                        plot_fastest_lap_telemetry(session, d1, d2)
            else:
                st.info("Not enough drivers found to compare.")
        
        st.divider()
        with st.spinner("Generating tire strategy plot..."):
            plot_tire_strategy(session)

def show_live_tracker():
    st.header("Live Event Tracker")
    st.info("True live telemetry requires an active F1 session. This tool connects to FastF1. For demonstration, we render the track map using cached telemetry and provide a live dashboard template.")
    
    import datetime
    current_year = datetime.date.today().year
    
    col1, col2 = st.columns(2)
    with col1:
        year = st.selectbox("Select Year for Track Base", list(reversed(range(2020, current_year + 1))), key='live_year')
        
    with st.spinner("Loading schedule..."):
        schedule = fastf1.get_event_schedule(year)
        events = schedule[schedule['EventFormat'] != 'testing']['EventName'].tolist() if 'EventFormat' in schedule.columns else schedule['EventName'].tolist()
        
    with col2:
        event = st.selectbox("Select Circuit", events, key='live_event')
    
    if st.button("Generate Track Dashboard", type="primary"):
        from modules.live_tracker import get_track_layout, plot_track_map, render_dummy_leaderboard
        try:
            # We use FP1 as a reliable session to just get the track map coordinates
            track_data = get_track_layout(year, event, 'FP1')
            st.session_state['track_data'] = track_data
            st.success("Track generated!")
        except Exception as e:
            st.error(f"Error fetching circuit data: {e}")
            
    if 'track_data' in st.session_state:
        from modules.live_tracker import plot_track_map, render_dummy_leaderboard
        
        map_col, board_col = st.columns([3, 1])
        
        with map_col:
            plot_track_map(st.session_state['track_data'])
            
        with board_col:
            render_dummy_leaderboard(True)


if __name__ == "__main__":
    main()

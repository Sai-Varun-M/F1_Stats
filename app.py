import streamlit as st
import fastf1
import os

# Setup page configuration
st.set_page_config(page_title="F1 Data Dashboard", page_icon="🏎️", layout="wide")

# Load Custom CSS
def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

try:
    load_css('style.css')
except Exception:
    pass

# Setup cache directory for fastf1
CACHE_DIR = os.path.join(os.path.dirname(__file__), 'cache')
os.makedirs(CACHE_DIR, exist_ok=True)
fastf1.Cache.enable_cache(CACHE_DIR)

def main():
    # Sidebar navigation
    st.sidebar.markdown('<h1>🏎️ F1 DASHBOARD</h1>', unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio("MODE", [ "Past Race Analysis", "Live Event Tracker"])
    st.sidebar.markdown("---")
    
    if page == "Past Race Analysis":
        show_past_analysis()
    elif page == "Live Event Tracker":
        show_live_tracker()

def show_past_analysis():
    st.markdown("<h1>PAST RACE ANALYSIS</h1>", unsafe_allow_html=True)
    st.markdown("Analyze historical telemetry, timing, and tire strategies.")
    
    import datetime
    current_year = datetime.date.today().year
    
    # Sidebar Selection controls
    st.sidebar.subheader("Session Settings")
    year = st.sidebar.selectbox("Select Year", list(reversed(range(2020, current_year + 1))))
    
    with st.spinner("Loading schedule..."):
        schedule = fastf1.get_event_schedule(year)
        # Filter out testing events where possible
        events = schedule[schedule['EventFormat'] != 'testing']['EventName'].tolist() if 'EventFormat' in schedule.columns else schedule['EventName'].tolist()
    
    event = st.sidebar.selectbox("Select Grand Prix", events)
    session_type = st.sidebar.selectbox("Select Session", ["Race", "Qualifying", "Sprint", "Sprint Shootout", "FP1", "FP2", "FP3"])
        
    session_map = {"Race": "R", "Qualifying": "Q", "Sprint": "S", "Sprint Shootout": "SS", "FP1": "FP1", "FP2": "FP2", "FP3": "FP3"}
    
    if st.sidebar.button("LOAD SESSION DATA", type="primary"):
        from modules.historical import load_session
        try:
            session = load_session(year, event, session_map[session_type])
            st.session_state['loaded_session'] = session
            st.sidebar.success("Session loaded!")
        except Exception as e:
            st.sidebar.error(f"Error loading session: {e}")
            
    # If session is loaded, display data in TABS
    if 'loaded_session' in st.session_state:
        session = st.session_state['loaded_session']
        from modules.historical import plot_session_results, plot_lap_times, plot_fastest_lap_telemetry, plot_tire_strategy, plot_race_replay
        
        # Track the active tab in session state to prevent reset on widget interaction
        if 'active_tab' not in st.session_state:
            st.session_state['active_tab'] = "🏁 RESULTS"
            
        # We use radio buttons styled as tabs if we really want strict state control,
        # but Streamlit's st.tabs now holds state reasonably well unless the whole component remounts.
        # Actually, Streamlit tabs reset if the page reruns from top and they aren't keyed or if parents change.
        # To fix the driver selectbox issue specifically, we just need to ensure the selectboxes don't throw away the tab state.
        
        tab1, tab2, tab3, tab4 = st.tabs(["🏁 RESULTS", "📊 TELEMETRY & COMPARISON", "🏎️ TIRE STRATEGY", "🔄 RACE REPLAY"])
        
        with tab1:
            plot_session_results(session)
            
        with tab2:
            st.subheader("Compare Drivers")
            if session.results is not None and not session.results.empty:
                drivers = session.results['Abbreviation'].dropna().tolist()
                if len(drivers) > 1:
                    tc1, tc2 = st.columns(2)
                    with tc1:
                        # Use keys so state is preserved
                        d1 = st.selectbox("Driver 1", drivers, index=0, key='d1_select')
                    with tc2:
                        d2 = st.selectbox("Driver 2", drivers, index=min(1, len(drivers)-1), key='d2_select')
                    
                    if st.button("Generate Telemetry Plots", type="primary"):
                        with st.spinner("Generating lap comparison..."):
                            plot_lap_times(session, d1, d2)
                        with st.spinner("Generating telemetry comparison..."):
                            plot_fastest_lap_telemetry(session, d1, d2)
                else:
                    st.info("Not enough drivers found to compare.")
            else:
                 st.info("No result data to determine drivers.")
                 
        with tab3:
            with st.spinner("Generating tire strategy..."):
                plot_tire_strategy(session)
                
        with tab4:
            with st.spinner("Generating race replay..."):
                plot_race_replay(session)
    else:
        # Show placeholder
        st.info("👈 Configure session settings in the sidebar to get started.")

def show_live_tracker():
    st.markdown("<h1>LIVE EVENT TRACKER</h1>", unsafe_allow_html=True)
    st.info("True live telemetry requires an active F1 session. This tool connects to FastF1. For demonstration, we render the track map using cached telemetry and provide a live dashboard template.")
    
    import datetime
    current_year = datetime.date.today().year
    
    st.sidebar.subheader("Live Settings")
    year = st.sidebar.selectbox("Select Year for Track Base", list(reversed(range(2020, current_year + 1))), key='live_year')
        
    with st.spinner("Loading schedule..."):
        schedule = fastf1.get_event_schedule(year)
        events = schedule[schedule['EventFormat'] != 'testing']['EventName'].tolist() if 'EventFormat' in schedule.columns else schedule['EventName'].tolist()
        
    event = st.sidebar.selectbox("Select Circuit", events, key='live_event')
    
    if st.sidebar.button("GENERATE DASHBOARD", type="primary"):
        from modules.live_tracker import get_track_layout
        try:
            # We use FP1 as a reliable session to just get the track map coordinates
            track_data = get_track_layout(year, event, 'FP1')
            st.session_state['track_data'] = track_data
            st.sidebar.success("Track generated!")
        except Exception as e:
            st.sidebar.error(f"Error fetching circuit data: {e}")
            
    if 'track_data' in st.session_state:
        from modules.live_tracker import plot_track_map, render_dummy_leaderboard
        
        # Dashboard layout using container cards
        st.markdown('<div class="stDataFrame">', unsafe_allow_html=True)
        map_col, board_col = st.columns([2.5, 1])
        
        with map_col:
            st.markdown("### TRACK MAP (SIMULATED OVERLAY)")
            plot_track_map(st.session_state['track_data'])
            
        with board_col:
            st.markdown("### LEADERBOARD")
            render_dummy_leaderboard(True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
         st.info("👈 Select a circuit in the sidebar and generate the dashboard.")


if __name__ == "__main__":
    main()

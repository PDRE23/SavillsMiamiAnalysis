import streamlit as st
import json
import pandas as pd
from datetime import datetime
import io
import base64

def save_scenario_data(scenario_data, scenario_name, analysis_type, input_params=None):
    """
    Save scenario data to session state and provide download option.
    
    Args:
        scenario_data (dict): The scenario data to save
        scenario_name (str): Name for the scenario
        analysis_type (str): 'lease' or 'purchase'
        input_params (dict): Input parameters used for the analysis
    """
    # Create a timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    
    # Create the save data structure
    save_data = {
        "scenario_name": scenario_name,
        "analysis_type": analysis_type,
        "timestamp": timestamp,
        "data": scenario_data,
        "input_params": input_params
    }
    
    # Save to session state
    if "saved_scenarios" not in st.session_state:
        st.session_state.saved_scenarios = []

    # Ensure DataFrames inside scenario_data are serialized safely if present
    def _serialize(obj):
        try:
            import pandas as pd
            if isinstance(obj, pd.DataFrame):
                return {
                    "__type__": "dataframe",
                    "columns": list(obj.columns),
                    "data": obj.to_dict(orient="records"),
                }
            if isinstance(obj, (list, tuple)):
                return [ _serialize(x) for x in obj ]
            if isinstance(obj, dict):
                return { k: _serialize(v) for k, v in obj.items() }
            return obj
        except Exception:
            return obj

    safe_save_data = _serialize(save_data)
    st.session_state.saved_scenarios.append(safe_save_data)
    
    # Create JSON string for download
    json_str = json.dumps(safe_save_data, indent=2, default=str)
    
    return json_str

def load_scenario_data(uploaded_file):
    """
    Load scenario data from uploaded file.
    
    Args:
        uploaded_file: Streamlit uploaded file object
        
    Returns:
        dict: The loaded scenario data
    """
    try:
        # Read the uploaded file
        content = uploaded_file.read()
        data = json.loads(content.decode('utf-8'))
        
        # Validate the data structure
        required_keys = ["scenario_name", "analysis_type", "timestamp", "data"]
        if not all(key in data for key in required_keys):
            raise ValueError("Invalid file format")
        
        return data
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None

def create_download_link(data, filename):
    """
    Create a download link for the data.
    
    Args:
        data (str): JSON string data
        filename (str): Name for the downloaded file
        
    Returns:
        str: HTML download link
    """
    b64 = base64.b64encode(data.encode()).decode()
    href = f'<a href="data:application/json;base64,{b64}" download="{filename}.json">Download {filename}</a>'
    return href

def render_save_load_interface():
    """
    Render the save/load interface in the sidebar.
    """
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💾 Save & Load Scenarios")
    
    # Save section
    st.sidebar.markdown("#### Save Current Scenario")
    
    # Get current analysis type from session state
    analysis_mode = st.session_state.get("analysis_mode", "Lease Analyzer")
    
    # Get scenario name
    scenario_name = st.sidebar.text_input(
        "Scenario Name",
        value=f"{analysis_mode.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}",
        key="save_scenario_name"
    )
    
    if st.sidebar.button("💾 Save Scenario"):
        # Get current data based on analysis type
        if analysis_mode == "Lease Analyzer":
            current_data = get_current_lease_data()
            analysis_type = "lease"
        else:
            current_data = get_current_purchase_data()
            analysis_type = "purchase"
        
        if current_data:
            # Save the data
            json_data = save_scenario_data(current_data, scenario_name, analysis_type)
            
            # Create download link
            download_link = create_download_link(json_data, scenario_name)
            st.sidebar.markdown(download_link, unsafe_allow_html=True)
            st.sidebar.success(f"✅ Scenario '{scenario_name}' saved!")
        else:
            st.sidebar.error("❌ No data to save. Please run an analysis first.")
    
    # Load section
    st.sidebar.markdown("#### Load Saved Scenario")
    
    uploaded_file = st.sidebar.file_uploader(
        "Choose a saved scenario file (.json)",
        type=['json'],
        key="load_file"
    )
    
    if uploaded_file is not None:
        loaded_data = load_scenario_data(uploaded_file)
        if loaded_data:
            st.sidebar.success(f"✅ Loaded: {loaded_data['scenario_name']}")
            
            if st.sidebar.button("📋 Apply Loaded Scenario"):
                apply_loaded_scenario(loaded_data)
                st.sidebar.success("✅ Scenario applied! Switch to the appropriate analysis mode.")

def get_current_lease_data():
    """
    Get current lease analysis data from session state.
    
    Returns:
        dict: Current lease data or None
    """
    if "results" in st.session_state and st.session_state.results:
        # Get the most recent lease analysis results
        return {
            "type": "lease",
            "results": st.session_state.results,
            "timestamp": datetime.now().isoformat()
        }
    return None

def get_current_purchase_data():
    """
    Get current purchase analysis data from session state.
    
    Returns:
        dict: Current purchase data or None
    """
    if "purchase_results" in st.session_state and st.session_state.purchase_results:
        # Get the most recent purchase analysis results
        return {
            "type": "purchase",
            "results": st.session_state.purchase_results,
            "timestamp": datetime.now().isoformat()
        }
    return None

def get_current_input_params(analysis_mode):
    """
    Get current input parameters from session state.
    
    Args:
        analysis_mode (str): Current analysis mode
        
    Returns:
        dict: Current input parameters or None
    """
    # This is a placeholder - in a full implementation, you would capture
    # the actual input parameters from the forms
    # For now, we'll return a basic structure
    return {
        "analysis_mode": analysis_mode,
        "timestamp": datetime.now().isoformat(),
        "note": "Input parameters would be captured here in a full implementation"
    }

def apply_loaded_scenario(loaded_data):
    """
    Apply loaded scenario data to the current session.
    
    Args:
        loaded_data (dict): The loaded scenario data
    """
    try:
        analysis_type = loaded_data["analysis_type"]
        data = loaded_data["data"]
        
        if analysis_type == "lease":
            st.session_state.results = data.get("results", [])
            st.sidebar.info("📋 Lease scenario loaded. Switch to 'Lease Analyzer' mode.")
        elif analysis_type == "purchase":
            st.session_state.purchase_results = data.get("results", [])
            st.sidebar.info("📋 Purchase scenario loaded. Switch to 'Purchase Analyzer' mode.")
        
    except Exception as e:
        st.error(f"Error applying scenario: {str(e)}")

def render_saved_scenarios_list():
    """
    Render a list of saved scenarios in the session.
    """
    if "saved_scenarios" in st.session_state and st.session_state.saved_scenarios:
        st.sidebar.markdown("#### 📋 Saved Scenarios")
        
        for i, scenario in enumerate(st.session_state.saved_scenarios):
            col1, col2 = st.sidebar.columns([3, 1])
            
            with col1:
                st.caption(f"📄 {scenario['scenario_name']}")
                st.caption(f"Type: {scenario['analysis_type'].title()}")
                st.caption(f"Saved: {scenario['timestamp']}")
            
            with col2:
                if st.button("🗑️", key=f"delete_{i}"):
                    st.session_state.saved_scenarios.pop(i)
                    st.rerun()
        
        if st.sidebar.button("🗑️ Clear All Saved"):
            st.session_state.saved_scenarios = []
            st.rerun() 
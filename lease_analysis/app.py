import streamlit as st
from PIL import Image
import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from lease_analysis.ui.inputs import render_inputs_tab
from lease_analysis.ui.analysis import render_analysis_tab
from lease_analysis.ui.comparison import render_comparison_tab
from lease_analysis.ui.purchase_inputs import render_purchase_inputs_tab
from lease_analysis.ui.purchase_analysis import render_purchase_analysis_tab
from lease_analysis.ui.purchase_comparison import render_purchase_comparison_tab
from lease_analysis.utils.save_load import render_save_load_interface, render_saved_scenarios_list
from lease_analysis.ui.lease_vs_purchase import render_lease_vs_purchase_page

def main():
    """Main application entry point."""
    # Configure page
    st.set_page_config(page_title="Property Analyzer", layout="wide")
    
    # Enhanced CSS with professional styling
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap');
        
        /* CSS Variables for consistent theming */
        :root {
            --primary-blue: #1B365D;
            --secondary-blue: #2C5AA0;
            --accent-blue: #4A90E2;
            --light-blue: #E8F2FF;
            --text-primary: #1A202C;
            --text-secondary: #4A5568;
            --background-light: #F7FAFC;
            --border-color: #E2E8F0;
            --success-green: #38A169;
            --warning-orange: #ED8936;
            --error-red: #E53E3E;
            --gradient-primary: linear-gradient(135deg, #1B365D 0%, #2C5AA0 100%);
            --gradient-secondary: linear-gradient(135deg, #4A90E2 0%, #2C5AA0 100%);
        }
        
        /* Global font settings */
        .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        
        /* Enhanced header styling */
        .main-header {
            background: var(--gradient-primary);
            padding: 2rem 0;
            margin: -2rem -2rem 2rem -2rem;
            border-bottom: 4px solid var(--accent-blue);
            text-align: center;
            color: white;
            position: relative;
            overflow: hidden;
        }
        
        .main-header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(45deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
            pointer-events: none;
        }
        
        .main-header h1 {
            font-family: 'Playfair Display', serif !important;
            font-size: 4rem !important;
            font-weight: 700 !important;
            margin: 0 !important;
            padding: 0 !important;
            color: white !important;
            text-shadow: 0 2px 4px rgba(0,0,0,0.3);
            letter-spacing: -0.02em;
            line-height: 1.1;
            position: relative;
            z-index: 1;
        }
        
        .main-header p {
            font-family: 'Inter', sans-serif !important;
            font-size: 1.2rem !important;
            font-weight: 400 !important;
            margin: 0.5rem 0 0 0 !important;
            padding: 0 !important;
            color: rgba(255,255,255,0.9) !important;
            text-shadow: 0 1px 2px rgba(0,0,0,0.2);
            letter-spacing: 0.02em;
            position: relative;
            z-index: 1;
        }
        
        /* Enhanced caption styling */
        .stCaption {
            font-family: 'Inter', sans-serif !important;
            font-size: 0.9rem !important;
            font-weight: 500 !important;
            color: var(--text-secondary) !important;
            text-align: center !important;
            margin: 0.5rem 0 2rem 0 !important;
            letter-spacing: 0.02em;
            opacity: 0.8;
        }
        
        /* Enhanced sidebar styling */
        .css-1d391kg {
            background: linear-gradient(135deg, #1B365D 0%, #2C5AA0 50%, #4A90E2 100%) !important;
            backdrop-filter: blur(20px) !important;
            border-right: 3px solid rgba(255, 255, 255, 0.1) !important;
            padding: 2.5rem 1.5rem !important;
            font-family: 'Inter', sans-serif !important;
            position: relative;
            overflow: hidden;
        }
        
        .css-1d391kg::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: 
                radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.05) 0%, transparent 50%);
            pointer-events: none;
        }
        
        /* Sidebar section headers */
        .css-1d391kg .streamlit-expanderHeader {
            background: rgba(255, 255, 255, 0.12) !important;
            border-radius: 1rem !important;
            padding: 1.25rem 1.5rem !important;
            margin-bottom: 1rem !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            font-weight: 700 !important;
            color: white !important;
            font-size: 1rem !important;
            letter-spacing: 0.03em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
            position: relative;
            overflow: hidden;
        }
        
        .css-1d391kg .streamlit-expanderHeader::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: linear-gradient(180deg, #FFD700 0%, #FFA500 100%);
            border-radius: 2px;
        }
        
        .css-1d391kg .streamlit-expanderHeader:hover {
            background: rgba(255, 255, 255, 0.18) !important;
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            border-color: rgba(255, 255, 255, 0.25) !important;
        }
        
        .css-1d391kg .streamlit-expanderContent {
            background: rgba(255, 255, 255, 0.08) !important;
            border-radius: 1rem !important;
            padding: 1.5rem !important;
            margin-top: 0.75rem !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            backdrop-filter: blur(15px) !important;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
        }
        
        /* Enhanced selectbox styling in sidebar */
        .css-1d391kg .stSelectbox > div > div > div {
            background: rgba(255, 255, 255, 0.12) !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 1rem !important;
            color: white !important;
            font-weight: 600 !important;
            padding: 1rem 1.25rem !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.025em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .css-1d391kg .stSelectbox > div > div > div:hover {
            background: rgba(255, 255, 255, 0.18) !important;
            border-color: rgba(255, 255, 255, 0.35) !important;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }
        
        .css-1d391kg .stSelectbox > div > div > div:focus {
            background: rgba(255, 255, 255, 0.22) !important;
            border-color: #FFD700 !important;
            box-shadow: 0 0 0 4px rgba(255, 215, 0, 0.2) !important;
            transform: scale(1.02);
        }
        
        /* Enhanced label styling in sidebar */
        .css-1d391kg label {
            color: rgba(255, 255, 255, 0.95) !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
            letter-spacing: 0.03em;
            margin-bottom: 1rem !important;
            text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
        }
        
        /* Enhanced button styling in sidebar */
        .css-1d391kg .stButton > button {
            background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%) !important;
            border: none !important;
            border-radius: 1rem !important;
            color: #1B365D !important;
            font-weight: 700 !important;
            padding: 1rem 2rem !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.03em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 16px rgba(255, 215, 0, 0.3);
            text-transform: uppercase;
            font-family: 'Inter', sans-serif !important;
        }
        
        .css-1d391kg .stButton > button:hover {
            background: linear-gradient(135deg, #FFA500 0%, #FFD700 100%) !important;
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(255, 215, 0, 0.4);
            color: #1B365D !important;
        }
        
        .css-1d391kg .stButton > button:active {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(255, 215, 0, 0.3);
        }
        
        /* Enhanced number input styling in sidebar */
        .css-1d391kg .stNumberInput > div > div > input {
            background: rgba(255, 255, 255, 0.12) !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 1rem !important;
            color: white !important;
            font-weight: 600 !important;
            padding: 1rem 1.25rem !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.025em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .css-1d391kg .stNumberInput > div > div > input:hover {
            background: rgba(255, 255, 255, 0.18) !important;
            border-color: rgba(255, 255, 255, 0.35) !important;
            transform: translateY(-1px);
        }
        
        .css-1d391kg .stNumberInput > div > div > input:focus {
            background: rgba(255, 255, 255, 0.22) !important;
            border-color: #FFD700 !important;
            box-shadow: 0 0 0 4px rgba(255, 215, 0, 0.2) !important;
            transform: scale(1.02);
        }
        
        /* Enhanced text input styling in sidebar */
        .css-1d391kg .stTextInput > div > div > input {
            background: rgba(255, 255, 255, 0.12) !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 1rem !important;
            color: white !important;
            font-weight: 600 !important;
            padding: 1rem 1.25rem !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.025em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .css-1d391kg .stTextInput > div > div > input:hover {
            background: rgba(255, 255, 255, 0.18) !important;
            border-color: rgba(255, 255, 255, 0.35) !important;
            transform: translateY(-1px);
        }
        
        .css-1d391kg .stTextInput > div > div > input:focus {
            background: rgba(255, 255, 255, 0.22) !important;
            border-color: #FFD700 !important;
            box-shadow: 0 0 0 4px rgba(255, 215, 0, 0.2) !important;
            transform: scale(1.02);
        }
        
        /* Enhanced checkbox styling in sidebar */
        .css-1d391kg .stCheckbox > div > div {
            background: rgba(255, 255, 255, 0.12) !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 0.75rem !important;
            color: white !important;
            font-weight: 600 !important;
            padding: 0.75rem 1rem !important;
            font-size: 0.9rem !important;
            letter-spacing: 0.025em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .css-1d391kg .stCheckbox > div > div:hover {
            background: rgba(255, 255, 255, 0.18) !important;
            border-color: rgba(255, 255, 255, 0.35) !important;
            transform: translateY(-1px);
        }
        
        /* Enhanced divider styling in sidebar */
        .css-1d391kg hr {
            border: none !important;
            height: 2px !important;
            background: linear-gradient(90deg, rgba(255, 255, 255, 0.0) 0%, rgba(255, 255, 255, 0.3) 50%, rgba(255, 255, 255, 0.0) 100%) !important;
            border-radius: 1px !important;
            margin: 2rem 0 !important;
            opacity: 0.8;
            transition: all 0.3s ease;
        }
        
        .css-1d391kg hr:hover {
            opacity: 1;
            height: 3px !important;
        }
        
        /* Enhanced sidebar spacing improvements */
        .css-1d391kg > div {
            margin-bottom: 3rem !important;
        }
        
        .css-1d391kg .streamlit-expanderHeader + div {
            margin-top: 1.5rem !important;
        }
        
        /* Enhanced main content area styling */
        .main .block-container {
            padding-top: 3rem !important;
            padding-bottom: 3rem !important;
            max-width: 1400px !important;
        }
        
        /* Enhanced input field styling for main content */
        .stTextInput > div,
        .stNumberInput > div,
        .stSelectbox > div {
            width: 100% !important;
        }

        .stTextInput > div > div,
        .stNumberInput > div > div,
        .stSelectbox > div > div {
            width: 100% !important;
            background: #f8fafc !important;
            border-radius: 0.75rem !important;
            padding: 0.25rem !important;
            transition: all 0.2s ease !important;
        }

        .stTextInput > div > div > input,
        .stNumberInput > div > div > input,
        .stSelectbox > div > div > div {
            border-radius: 0.5rem !important;
            border: 1px solid rgba(203, 213, 225, 0.8) !important;
            padding: 0.75rem !important;
            font-family: 'Inter', sans-serif !important;
            transition: all 0.2s ease !important;
            background: white !important;
            font-weight: 500 !important;
            letter-spacing: 0.01em;
            font-size: 0.9rem !important;
            height: auto !important;
            min-height: 42px !important;
            line-height: 1.2 !important;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
            width: 100% !important;
            min-width: 150px !important;
            position: static !important;
            overflow: visible !important;
            text-overflow: clip !important;
            white-space: nowrap !important;
            cursor: text !important;
            -webkit-user-select: text !important;
            -moz-user-select: text !important;
            -ms-user-select: text !important;
            user-select: text !important;
        }
        
        /* Fix number input container width and behavior */
        .stNumberInput > div {
            width: 100% !important;
            max-width: none !important;
            position: static !important;
            overflow: visible !important;
        }
        
        .stNumberInput > div > div {
            width: 100% !important;
            max-width: none !important;
            position: static !important;
            overflow: visible !important;
        }
        
        /* Ensure proper text selection */
        .stNumberInput > div > div > input::selection {
            background-color: rgba(74, 144, 226, 0.2) !important;
        }
        
        .stNumberInput > div > div > input::-moz-selection {
            background-color: rgba(74, 144, 226, 0.2) !important;
        }
        
        .stTextInput > div > div > input:focus,
        .stNumberInput > div > div > input:focus,
        .stSelectbox > div > div > div:focus {
            border-color: var(--accent-blue) !important;
            box-shadow: 0 0 0 2px rgba(74, 144, 226, 0.2) !important;
            background: white !important;
        }
        
        .stTextInput > div > div,
        .stNumberInput > div > div,
        .stSelectbox > div > div {
            height: auto !important;
        }
        
        /* Enhanced label styling for main content */
        label {
            font-weight: 600 !important;
            color: var(--text-primary) !important;
            font-family: 'Inter', sans-serif !important;
            letter-spacing: 0.025em;
            margin-bottom: 0.75rem !important;
            display: block;
            transition: all 0.3s ease;
        }
        
        label:hover {
            color: var(--secondary-blue) !important;
        }
        
        /* Enhanced paragraph styling for main content */
        p {
            color: var(--text-secondary) !important;
            font-size: 0.9rem !important;
            font-weight: 500 !important;
            font-family: 'Inter', sans-serif !important;
            line-height: 1.6;
            margin: 0.75rem 0 !important;
            transition: all 0.3s ease;
        }
        
        /* Enhanced success/error message styling for main content */
        .stSuccess,
        .stError,
        .stWarning,
        .stInfo {
            border-radius: 1rem !important;
            padding: 1.25rem !important;
            font-size: 0.9rem !important;
            font-weight: 600 !important;
            margin: 1rem 0 !important;
            backdrop-filter: blur(20px) !important;
            font-family: 'Inter', sans-serif !important;
            letter-spacing: 0.025em;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            transition: all 0.3s ease;
        }
        
        /* Enhanced divider styling for main content */
        hr {
            border: none !important;
            height: 3px !important;
            background: var(--gradient-primary) !important;
            border-radius: 2px !important;
            margin: 2rem 0 !important;
            opacity: 0.7;
            transition: all 0.3s ease;
        }
        
        hr:hover {
            opacity: 1;
            height: 4px !important;
        }
        
        /* Loading animation */
        .loading-spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(27, 54, 93, 0.1);
            border-radius: 50%;
            border-top-color: var(--primary-blue);
            animation: spin 1s ease-in-out infinite;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        /* Smooth page transitions */
        .stApp > div {
            transition: all 0.3s ease;
        }
        
        /* Enhanced focus states */
        *:focus {
            outline: 2px solid var(--accent-blue) !important;
            outline-offset: 2px !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Enhanced header with modern geometric style
    st.markdown("""
        <style>
        .main-header {
            position: relative;
            margin: -2rem -2rem 2.5rem -2rem;
            padding: 2.5rem 0 2rem 0;
            border-radius: 1.5rem;
            box-shadow: 0 8px 32px rgba(27,54,93,0.10), 0 1.5px 0 rgba(74,144,226,0.10);
            background: 
                linear-gradient(120deg, #1B365D 70%, #4A90E2 100%),
                repeating-linear-gradient(135deg, rgba(255,255,255,0.07) 0 16px, transparent 16px 32px);
            overflow: hidden;
        }
        .main-header::before {
            content: '';
            position: absolute;
            top: 0; left: 0; bottom: 0; width: 80px;
            background: linear-gradient(135deg, #FFD700 0%, #F7FAFC 100%);
            clip-path: polygon(0 0, 100% 0, 60% 100%, 0% 100%);
            opacity: 0.85;
            z-index: 0;
        }
        .main-header::after {
            content: '';
            position: absolute;
            top: 0; right: 0; width: 120px; height: 100%;
            background: linear-gradient(120deg, #2C5AA0 0%, #E8F2FF 100%);
            clip-path: polygon(40% 0, 100% 0, 100% 100%, 0% 100%);
            opacity: 0.10;
            z-index: 0;
        }
        .main-header > div {
            position: relative;
            z-index: 1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }
        .main-header h1 {
            font-family: 'Playfair Display', serif !important;
            font-size: 3.5rem !important;
            font-weight: 700 !important;
            margin: 0 0 0.5rem 0 !important;
            color: white !important;
            letter-spacing: -0.02em;
            line-height: 1.1;
            text-shadow: 0 2px 8px rgba(27,54,93,0.18);
        }
        .main-header p {
            font-family: 'Inter', sans-serif !important;
            font-size: 1.25rem !important;
            font-weight: 400 !important;
            margin: 0 0 1.2rem 0 !important;
            color: rgba(255,255,255,0.92) !important;
            letter-spacing: 0.02em;
            text-shadow: 0 1px 2px rgba(27,54,93,0.10);
        }
        .main-header .author-line {
            width: 50%;
            border: none;
            height: 2px;
            background: linear-gradient(90deg, rgba(255,255,255,0.0) 0%, rgba(255,255,255,0.7) 50%, rgba(255,255,255,0.0) 100%);
            margin: 0.5rem auto 0.5rem auto;
        }
        .main-header .author {
            font-size: 1rem;
            color: #F7FAFC;
            opacity: 0.85;
            font-family: 'Inter', sans-serif !important;
            font-weight: 500;
            margin-top: 0;
            letter-spacing: 0.03em;
            text-align: center;
        }
        @media (max-width: 700px) {
            .main-header {
                padding: 1.5rem 0 1.2rem 0;
                border-radius: 1rem;
            }
            .main-header h1 {
                font-size: 2.1rem !important;
            }
            .main-header p {
                font-size: 1rem !important;
            }
            .main-header .author {
                font-size: 0.95rem;
            }
        }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("""
        <div class="main-header">
            <div>
                <h1>Property Analyzer</h1>
                <p>Professional Real Estate Analysis & Investment Tools</p>
                <hr class="author-line">
                <div class="author">Created by Peyton Dowd</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Load and display logo with enhanced styling (commented out for now)
    # try:
    #     logo = Image.open("savills_logo.png")
    #     col1, col2, col3 = st.columns([1, 2, 1])
    #     with col2:
    #         st.image(logo, width=180)
    # except:
    #     st.caption("Created by Peyton Dowd")
    
    # Analysis mode title
    st.sidebar.markdown("### 📊 Analysis Mode")
    
    # Use radio buttons for mode selection
    analysis_mode = st.sidebar.radio(
        "Select Analysis Type:",
        ("Lease Analyzer", "Purchase Analyzer", "Lease vs Purchase"),
        key="analysis_mode"
    )
    
    # Save/Load interface in sidebar
    render_save_load_interface()
    render_saved_scenarios_list()
    
    # Apply tab styling
    from lease_analysis.utils.ui_helpers import create_tab_container
    create_tab_container()
    
    if analysis_mode == "Lease Analyzer":
        # Lease Analysis Tabs
        tab_inputs, tab_analysis, tab_comparison = st.tabs([
            "📝 Inputs",
            "📊 Analysis",
            "⚖️ Comparison"
        ])
        # Render each tab
        with tab_inputs:
            render_inputs_tab()
        with tab_analysis:
            render_analysis_tab()
        with tab_comparison:
            render_comparison_tab()
    elif analysis_mode == "Purchase Analyzer":
        # Purchase Analysis Tabs
        tab_inputs, tab_analysis, tab_comparison = st.tabs([
            "📝 Inputs",
            "📊 Analysis",
            "⚖️ Comparison"
        ])
        # Render each tab
        with tab_inputs:
            render_purchase_inputs_tab()
        with tab_analysis:
            render_purchase_analysis_tab()
        with tab_comparison:
            render_purchase_comparison_tab()
    else:
        # Lease vs Purchase page
        render_lease_vs_purchase_page()

if __name__ == "__main__":
    main() 
import streamlit as st
import pandas as pd
from lease_analysis.utils.ui_helpers import create_metric_section
from lease_analysis.visualization.charts import create_rent_breakdown_chart

def render_analysis_tab():
    """Render the analysis tab with results and visualizations."""
    results = st.session_state.get("results", [])
    if not results:
        st.warning("⚠️ Run analysis first in Inputs tab.")
        return
    
    for idx, (p, s, wf) in enumerate(results):
        st.subheader(f"📊 Scenario {idx+1}: {s.get('Option', f'Scenario {idx+1}')}")
        
        # Display metrics
        st.markdown("### 📊 Lease Summary")
        try:
            create_metric_section(s, "lease")
        except Exception as e:
            st.error(f"Error displaying metrics: {str(e)}")
            st.write("Raw summary data:", s)
        
        # Create and display charts
        st.markdown("### 📈 Annual Rent Breakdown")
        try:
            rent_fig = create_rent_breakdown_chart(wf)
            st.plotly_chart(rent_fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating chart: {str(e)}")
        
        # Display cash flow table
        with st.expander("📋 Show Cash-Flow Table"):
            try:
                disp = wf.copy()
                for c in disp.columns:
                    if c != "Period":
                        disp[c] = disp[c].map(lambda x: f"${int(x):,}" if pd.notna(x) else "N/A")
                st.dataframe(disp, use_container_width=True)
            except Exception as e:
                st.error(f"Error displaying cash flow table: {str(e)}")
                st.write("Raw cash flow data:", wf) 
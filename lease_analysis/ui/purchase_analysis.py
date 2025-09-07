import streamlit as st
import pandas as pd
from lease_analysis.utils.ui_helpers import create_metric_section
from lease_analysis.visualization.purchase_charts import create_purchase_breakdown_chart

def render_purchase_analysis_tab():
    """Render the purchase analysis tab with results and visualizations."""
    results = st.session_state.get("purchase_results", [])
    if not results:
        st.warning("⚠️ Run purchase analysis first in Inputs tab.")
        return
    
    for idx, (p, s, wf) in enumerate(results):
        st.subheader(f"🏠 Purchase Scenario {idx+1}: {s.get('Option', f'Purchase {idx+1}')}")
        
        # Display metrics
        st.markdown("### 📊 Purchase Summary")
        try:
            create_metric_section(s, "purchase")
        except Exception as e:
            st.error(f"Error displaying metrics: {str(e)}")
            st.write("Raw summary data:", s)
        
        # Create and display charts
        st.markdown("### 📈 Annual Cash Flow Breakdown")
        try:
            purchase_fig = create_purchase_breakdown_chart(wf)
            st.plotly_chart(purchase_fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating chart: {str(e)}")
        
        # Display cash flow table
        with st.expander("📋 Show Detailed Cash Flow Table"):
            try:
                disp = wf.copy()
                for c in disp.columns:
                    if c not in ["Year", "Period"]:
                        disp[c] = disp[c].map(lambda x: f"${int(x):,}" if pd.notna(x) else "N/A")
                st.dataframe(disp, use_container_width=True)
            except Exception as e:
                st.error(f"Error displaying cash flow table: {str(e)}")
                st.write("Raw cash flow data:", wf)
        
        # Display equity/proceeds context if available
        st.markdown("### 🧾 Key Annual Figures")
        try:
            display_cols = [c for c in ["Year", "Property Value", "NOI", "Principal", "Interest", "Net Cash Flow"] if c in wf.columns]
            if display_cols:
                disp = wf[display_cols].copy()
                for c in disp.columns:
                    if c != "Year":
                        disp[c] = disp[c].map(lambda x: f"${int(x):,}" if pd.notna(x) else "N/A")
                st.dataframe(disp, use_container_width=True)
        except Exception as e:
            st.error(f"Error displaying key figures: {str(e)}")
            st.write("Raw data:", wf)
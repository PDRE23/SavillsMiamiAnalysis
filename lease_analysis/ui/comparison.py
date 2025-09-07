import streamlit as st
import pandas as pd
from lease_analysis.visualization.charts import create_comparison_chart

def render_comparison_tab():
    """Render the comparison tab with scenario comparisons."""
    results = st.session_state.get("results", [])
    if len(results) < 2:
        st.warning("Need at least 2 scenarios to compare. Run analysis first in Inputs.")
        return
    
    st.subheader("📊 Scenario Comparison")
    
    # Create comparison metrics (robust to label variants and formats)
    metrics = []
    for idx, (p, s, wf) in enumerate(results):
        # Parse total cost
        total_cost_raw = s.get("Total Cost", 0)
        try:
            total_cost = float(str(total_cost_raw).replace("$", "").replace(",", "").strip())
        except Exception:
            total_cost = 0.0

        # Find NPV label key
        npv_key = next((k for k in s.keys() if str(k).startswith("NPV")), None)
        npv_val_raw = s.get(npv_key) if npv_key else 0
        try:
            npv_val = float(str(npv_val_raw).replace("$", "").replace(",", "").strip())
        except Exception:
            npv_val = 0.0

        metrics.append({
            "Scenario": s.get("Option", f"Scenario {idx+1}"),
            "Total Cost": total_cost,
            "NPV": npv_val,
            "Avg Eff. Rent": s.get("Avg Eff. Rent", "N/A"),
            "Payback": s.get("Payback", "N/A"),
        })
    
    # Display comparison table
    df = pd.DataFrame(metrics)
    st.dataframe(df, use_container_width=True)
    
    # Create and display comparison chart
    st.markdown("### 📈 Cost Comparison")
    fig = create_comparison_chart(results)
    st.plotly_chart(fig, use_container_width=True) 
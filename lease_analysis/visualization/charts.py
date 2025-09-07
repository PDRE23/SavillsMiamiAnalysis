import plotly.graph_objects as go
import pandas as pd
import numpy as np
from lease_analysis.utils.lease_calculator import calculate_lease_metrics

def create_rent_breakdown_chart(cash_flow_df):
    """
    Create a stacked bar chart showing the annual rent breakdown.
    
    Args:
        cash_flow_df (pd.DataFrame): DataFrame containing annual cash flow data
        
    Returns:
        plotly.graph_objects.Figure: The rent breakdown chart
    """
    fig = go.Figure()
    
    # Map possible column name variants from calculator to chart series
    column_variants = {
        "Base": ["Base Cost", "Base Rent"],
        "Opex": ["Opex Cost", "Opex"],
        "Parking Exp": ["Parking Exp"],
    }

    for series_name, variants in column_variants.items():
        selected_col = next((v for v in variants if v in cash_flow_df.columns), None)
        if selected_col is not None:
            fig.add_trace(
                go.Bar(
                    name=series_name,
                    x=cash_flow_df["Period"],
                    y=cash_flow_df[selected_col],
                    text=[f"${x:,.0f}" for x in cash_flow_df[selected_col]],
                    textposition="auto",
                )
            )
    
    # Update layout
    fig.update_layout(
        title="Annual Rent Breakdown",
        xaxis_title="Period",
        yaxis_title="Cost ($)",
        barmode="stack",
        showlegend=True,
        legend_title="Components",
        template="plotly_white",
    )
    
    return fig

def create_comparison_chart(results):
    """Create a bar chart comparing key metrics across scenarios."""
    # Extract metrics for comparison with robust parsing
    metrics = []
    for idx, (p, s, wf) in enumerate(results):
        scenario_name = s.get("Option", f"Scenario {idx+1}")
        total_cost_raw = s.get("Total Cost", 0)
        try:
            total_cost = float(str(total_cost_raw).replace("$", "").replace(",", "").strip())
        except Exception:
            total_cost = 0.0

        npv_key = next((k for k in s.keys() if str(k).startswith("NPV")), None)
        npv_raw = s.get(npv_key) if npv_key else 0
        try:
            npv_val = float(str(npv_raw).replace("$", "").replace(",", "").strip())
        except Exception:
            npv_val = 0.0

        metrics.append({
            "Scenario": scenario_name,
            "Total Cost": total_cost,
            "NPV": npv_val,
        })
    
    # Create DataFrame
    df = pd.DataFrame(metrics)
    
    # Create figure
    fig = go.Figure()
    
    # Add bars for each metric
    for metric in ["Total Cost", "NPV"]:
        fig.add_trace(go.Bar(
            name=metric,
            x=df["Scenario"],
            y=df[metric],
            text=[f"${x:,.0f}" for x in df[metric]],
            textposition="auto",
        ))
    
    # Update layout
    fig.update_layout(
        title="Scenario Comparison",
        xaxis_title="Scenario",
        yaxis_title="Value",
        barmode="group",
        showlegend=True,
        legend_title="Metrics",
        template="plotly_white"
    )
    
    return fig 
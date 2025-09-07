import streamlit as st
import pandas as pd
import numpy as np
import numpy_financial as npf
from lease_analysis.visualization.purchase_charts import create_lease_vs_purchase_chart


def _parse_currency(value):
    try:
        return float(str(value).replace("$", "").replace(",", "").strip())
    except Exception:
        return None


def _lease_cashflows(df: pd.DataFrame) -> list:
    # Expect Year 1..N, column "Net CF"
    if "Net CF" in df.columns:
        return df.sort_values(by=["Year"]) ["Net CF"].astype(float).tolist()
    # Fallback: negative of Base+Opex+Parking etc
    numeric_cols = [c for c in ["Base Cost", "Opex Cost", "Parking Exp"] if c in df.columns]
    if numeric_cols:
        flows = -df[numeric_cols].sum(axis=1).astype(float).tolist()
        return flows
    return []


def _purchase_cashflows(df: pd.DataFrame) -> list:
    # Expect Year 0..N with "Net Cash Flow"
    if "Net Cash Flow" in df.columns:
        return df.sort_values(by=["Year"]) ["Net Cash Flow"].astype(float).tolist()
    return []


def render_lease_vs_purchase_page():
    st.header("Lease vs Purchase Comparison")
    st.markdown("<p style='font-size: 0.8em; color: gray;'>© 2025 Savills. All rights reserved.</p>", unsafe_allow_html=True)

    lease_results = st.session_state.get("results", [])
    purchase_results = st.session_state.get("purchase_results", [])

    if not lease_results:
        st.info("Run at least one Lease analysis in the Lease Analyzer → Inputs tab.")
    if not purchase_results:
        st.info("Run at least one Purchase analysis in the Purchase Analyzer → Inputs tab.")
    if not lease_results or not purchase_results:
        return

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        compare_rate = st.number_input("Comparison Discount Rate (%)", 0.0, 100.0, 8.0, 0.1, key="lvsp_disc")
    with col2:
        st.caption("NPVs below are recomputed at this rate for an apples-to-apples view.")

    # Recompute NPV for each selected scenario at a common discount rate
    # Use first lease and first purchase by default; future: selection widgets
    lease_params, lease_summary, lease_df = lease_results[0]
    purchase_params, purchase_summary, purchase_df = purchase_results[0]

    lease_flows = _lease_cashflows(lease_df)
    purchase_flows = _purchase_cashflows(purchase_df)

    lease_npv = float(npf.npv(compare_rate / 100.0, lease_flows)) if lease_flows else 0.0
    purchase_npv = float(npf.npv(compare_rate / 100.0, purchase_flows)) if purchase_flows else 0.0

    # Metrics table
    st.subheader("Key Metrics (Unified Discount Rate)")
    metrics_df = pd.DataFrame([
        {
            "Scenario": f"Lease: {lease_summary.get('Option', 'Lease')}",
            "NPV": lease_npv,
            "Total Cost/Investment": _parse_currency(lease_summary.get("Total Cost")),
            "Payback": lease_summary.get("Payback", "N/A"),
        },
        {
            "Scenario": f"Purchase: {purchase_summary.get('Option', 'Purchase')}",
            "NPV": purchase_npv,
            "Total Cost/Investment": _parse_currency(purchase_summary.get("Total Investment")),
            "Payback": purchase_summary.get("Payback (years)", "N/A"),
        },
    ])
    disp = metrics_df.copy()
    disp["NPV"] = disp["NPV"].map(lambda v: f"${v:,.0f}")
    disp["Total Cost/Investment"] = disp["Total Cost/Investment"].map(lambda v: f"${v:,.0f}" if v is not None else "N/A")
    st.dataframe(disp, use_container_width=True)

    st.markdown("### 📈 Cost/Investment Overview")
    fig = create_lease_vs_purchase_chart(lease_results, purchase_results)
    st.plotly_chart(fig, use_container_width=True)

    # Notes and selection (future enhancements)
    with st.expander("Scenario Selection (first scenarios are used by default)"):
        st.write("Currently comparing the first Lease and Purchase scenarios. We can add selection controls next.")









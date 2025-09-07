import streamlit as st
import pandas as pd
from datetime import date
from lease_analysis.utils.purchase_calculator import analyze_purchase

def create_purchase_input_form(i):
    """
    Create a form for purchase analysis input parameters.
    
    Args:
        i (int): Form index for unique keys
        
    Returns:
        dict: Dictionary containing the input parameters
    """
    with st.expander(f"Purchase Scenario {i+1}", expanded=(i==0)):
        # Make the scenario title larger and bold
        st.markdown(f'<span style="font-size:1.5em;font-weight:bold;">Purchase Scenario {i+1}</span>', unsafe_allow_html=True)
        
        # Property details
        st.markdown("#### Property Details")
        name = st.text_input("Scenario Name", f"Purchase Option {i+1}", key=f"p_name{i}")
        
        col1, col2 = st.columns(2)
        with col1:
            property_value = st.number_input("Property Value ($)", 0, 1000000000, 0, 1000, key=f"p_value{i}")
            down_payment_pct = st.number_input("Down Payment (%)", 0.0, 100.0, 20.0, 0.1, key=f"p_down_pct{i}")
        with col2:
            purchase_date = st.date_input("Purchase Date", date.today(), key=f"p_date{i}")
            holding_period = st.number_input("Holding Period (years)", 1, 50, 10, 1, key=f"p_hold{i}")
        
        # Calculate down payment amount
        down_payment = property_value * (down_payment_pct / 100)
        loan_amount = property_value - down_payment
        
        st.info(f"Down Payment: ${down_payment:,.0f} | Loan Amount: ${loan_amount:,.0f}")
        
        st.markdown("---")
        
        # Financing details
        st.markdown("#### Financing")
        col1, col2 = st.columns(2)
        with col1:
            interest_rate = st.number_input("Interest Rate (%)", 0.0, 20.0, 5.0, 0.01, key=f"p_rate{i}")
            loan_term = st.number_input("Loan Term (years)", 1, 50, 30, 1, key=f"p_term{i}")
        with col2:
            closing_costs_pct = st.number_input("Closing Costs (%)", 0.0, 20.0, 3.0, 0.1, key=f"p_closing{i}")
            points = st.number_input("Points (%)", 0.0, 10.0, 0.0, 0.01, key=f"p_points{i}")
        
        # Calculate closing costs amount
        closing_costs = property_value * (closing_costs_pct / 100)
        st.info(f"Closing Costs: ${closing_costs:,.0f} ({closing_costs_pct}% of property value)")
        
        st.markdown("---")
        
        # Income and expenses
        st.markdown("#### Income & Expenses")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### Rental Income")
            monthly_rent = st.number_input(
                "Monthly Rent ($)", 
                min_value=0.0,
                max_value=1000000000.0,
                value=0.0,
                step=1.0,
                format="%.2f",  # Show 2 decimal places
                key=f"p_rent{i}"
            )
            rent_growth = st.number_input("Annual Rent Growth (%)", 0.0, 50.0, 3.0, 0.1, key=f"p_rent_growth{i}")
        with col2:
            st.markdown("##### Operating Expenses")
            monthly_expenses = st.number_input(
                "Monthly Expenses ($)", 
                min_value=0.0,
                max_value=1000000000.0,
                value=0.0,
                step=1.0,
                format="%.2f",  # Show 2 decimal places
                key=f"p_expenses{i}"
            )
            expense_growth = st.number_input("Annual Expense Growth (%)", 0.0, 50.0, 2.0, 0.1, key=f"p_expense_growth{i}")
        
        st.markdown("---")
        
        # Property appreciation and exit
        st.markdown("#### Rent Roll & Vacancy")
        use_rent_roll = st.checkbox("Use Multi-Tenant Rent Roll", key=f"p_use_rr{i}")
        rent_roll = []
        market_vacancy = 0.0
        downtime_months = 0
        if use_rent_roll:
            col1, col2 = st.columns(2)
            with col1:
                market_vacancy = st.number_input("Market Vacancy (%)", 0.0, 100.0, 5.0, 0.1, key=f"p_vac{i}")
            with col2:
                downtime_months = st.number_input("Downtime Between Leases (months)", 0, 36, 3, 1, key=f"p_down{i}")

            num_tenants = st.number_input("Number of Tenants", 1, 50, 1, 1, key=f"p_num_t{i}")
            for j in range(int(num_tenants)):
                with st.expander(f"Tenant {j+1}", expanded=(j == 0)):
                    t_name = st.text_input("Name", f"Tenant {j+1}", key=f"p_t_name_{i}_{j}")
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        t_rsf = st.number_input("RSF", 0, 10000000, 0, 1, key=f"p_t_rsf_{i}_{j}")
                    with c2:
                        t_rent_psf = st.number_input("Base Rent ($/SF/yr)", 0.0, 10000.0, 0.0, 0.01, key=f"p_t_rent_{i}_{j}")
                    with c3:
                        t_growth = st.number_input("Annual Rent Growth (%)", 0.0, 100.0, 3.0, 0.1, key=f"p_t_growth_{i}_{j}")
                    c4, c5, c6 = st.columns(3)
                    with c4:
                        t_start_offset = st.number_input("Start Offset (months)", 0, 600, 0, 1, key=f"p_t_start_{i}_{j}")
                    with c5:
                        t_term_years = st.number_input("Lease Term (years)", 1, 50, 5, 1, key=f"p_t_term_{i}_{j}")
                    with c6:
                        st.caption("Renewals are simplified; downtime applied on rollover")
                    rent_roll.append({
                        "name": t_name,
                        "rsf": t_rsf,
                        "base_rent_psf": t_rent_psf,
                        "growth_pct": t_growth,
                        "start_offset_months": t_start_offset,
                        "term_years": t_term_years,
                    })

        st.markdown("---")

        # Property appreciation and exit
        st.markdown("#### Property Appreciation & Exit")
        col1, col2 = st.columns(2)
        with col1:
            appreciation_rate = st.number_input("Annual Appreciation (%)", -20.0, 50.0, 3.0, 0.1, key=f"p_appreciation{i}")
            selling_costs = st.number_input("Selling Costs (%)", 0.0, 20.0, 6.0, 0.1, key=f"p_selling_costs{i}")
        with col2:
            tax_rate = st.number_input("Tax Rate (%)", 0.0, 50.0, 25.0, 0.1, key=f"p_tax_rate{i}")
            discount_rate = st.number_input("Discount Rate (%)", 0.0, 50.0, 10.0, 0.1, key=f"p_discount{i}")

        # Exit method toggle
        exit_method = st.selectbox(
            "Exit Method",
            ["Appreciation", "Terminal Cap"],
            index=0,
            key=f"p_exit_method{i}"
        )
        terminal_cap_rate = None
        stabilized_noi_pct = None
        if exit_method == "Terminal Cap":
            terminal_cap_rate = st.number_input("Terminal Cap Rate (%)", 1.0, 20.0, 6.0, 0.1, key=f"p_term_cap{i}")
            stabilized_noi_pct = st.number_input("Stabilized NOI as % of Value (%)", 0.0, 20.0, 6.0, 0.1, key=f"p_noi_pct{i}")

        st.markdown("---")
        st.markdown("#### Debt Structure Options")
        col1, col2 = st.columns(2)
        with col1:
            interest_only = st.checkbox("Interest-Only Period", key=f"p_io{i}")
            io_months = st.number_input("IO Months", 0, 120, 0, 1, key=f"p_io_mos{i}") if interest_only else 0
        with col2:
            refinance = st.checkbox("Enable Mid-Hold Refinance", key=f"p_refi{i}")
            refi_year = st.number_input("Refi Year", 1, 50, 5, 1, key=f"p_refi_year{i}") if refinance else 0
            refi_rate = st.number_input("Refi Interest Rate (%)", 0.0, 20.0, 5.5, 0.1, key=f"p_refi_rate{i}") if refinance else 0.0
            refi_term = st.number_input("Refi Term (years)", 1, 50, 30, 1, key=f"p_refi_term{i}") if refinance else 0

        st.markdown("---")
        st.markdown("#### Tax Method")
        tax_method = st.selectbox(
            "Tax Calculation Method",
            ["Simple (blended rate)", "Detailed (depreciation & recapture)"],
            index=0,
            key=f"p_tax_method{i}"
        )
        land_allocation_pct = None
        if tax_method == "Detailed (depreciation & recapture)":
            col1, col2 = st.columns(2)
            with col1:
                land_allocation_pct = st.number_input("Land Allocation (%)", 0.0, 100.0, 20.0, 0.1, key=f"p_land{i}")
            with col2:
                st.caption("Using 39-year depreciation for commercial improvements")
        
        return {
            "name": name,
            "property_value": property_value,
            "down_payment_pct": down_payment_pct,
            "down_payment": down_payment,
            "loan_amount": loan_amount,
            "purchase_date": purchase_date,
            "holding_period": holding_period,
            "interest_rate": interest_rate,
            "loan_term": loan_term,
            "closing_costs_pct": closing_costs_pct,
            "closing_costs": closing_costs,
            "points": points,
            "monthly_rent": monthly_rent,
            "rent_growth": rent_growth,
            "monthly_expenses": monthly_expenses,
            "expense_growth": expense_growth,
            "appreciation_rate": appreciation_rate,
            "selling_costs": selling_costs,
            "tax_rate": tax_rate,
            "discount_rate": discount_rate,
            "use_rent_roll": use_rent_roll,
            "market_vacancy_pct": market_vacancy,
            "downtime_months": downtime_months,
            "rent_roll": rent_roll if use_rent_roll else None,
            "exit_method": exit_method,
            "terminal_cap_rate": terminal_cap_rate,
            "stabilized_noi_pct": stabilized_noi_pct,
            "interest_only": interest_only,
            "io_months": io_months,
            "refinance": refinance,
            "refi_year": refi_year,
            "refi_rate": refi_rate,
            "refi_term": refi_term,
            "tax_method": tax_method,
            "land_allocation_pct": land_allocation_pct,
        }

def render_purchase_inputs_tab():
    """Render the purchase inputs tab with property investment parameters."""
    st.header("Configure Purchase Analysis")
    st.markdown("<p style='font-size: 0.8em; color: gray;'>© 2025 Savills. All rights reserved.</p>", unsafe_allow_html=True)
    
    compare = st.checkbox("🔁 Compare Multiple Purchase Scenarios")
    count = st.number_input("Number of Scenarios", 1, 10, 1) if compare else 1
    
    inputs = []
    for i in range(int(count)):
        inputs.append(create_purchase_input_form(i))
    
    if st.button("Run Purchase Analysis"):
        # Calculate results for each scenario
        results = []
        for params in inputs:
            try:
                summary, cash_flow = analyze_purchase(params)
                results.append((params, summary, cash_flow))
            except Exception as e:
                st.error(f"Error analyzing purchase scenario: {str(e)}")
                return

        # Store inputs and computed results
        st.session_state["purchase_inputs"] = inputs
        st.session_state["purchase_results"] = results
        st.success("Purchase analysis completed! Check the Analysis tab for results.")
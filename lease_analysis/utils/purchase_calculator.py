import pandas as pd
import numpy as np
import numpy_financial as npf
from datetime import timedelta
from dateutil.relativedelta import relativedelta

def analyze_purchase(params: dict):
    """Analyze purchase using the current UI input schema and return (summary, cashflow_df)."""
    # Inputs from UI
    name = params["name"]
    property_value = float(params["property_value"]) or 0.0
    down_payment_pct = float(params["down_payment_pct"]) or 0.0
    purchase_date = params["purchase_date"]
    holding_period = int(params["holding_period"]) or 0
    interest_rate = float(params["interest_rate"]) or 0.0
    loan_term = int(params["loan_term"]) or 0
    closing_costs_pct = float(params.get("closing_costs_pct", 0.0)) or 0.0
    points_pct = float(params.get("points", 0.0)) or 0.0
    monthly_rent = float(params.get("monthly_rent", 0.0)) or 0.0
    rent_growth = float(params.get("rent_growth", 0.0)) or 0.0
    monthly_expenses = float(params.get("monthly_expenses", 0.0)) or 0.0
    expense_growth = float(params.get("expense_growth", 0.0)) or 0.0
    use_rent_roll = bool(params.get("use_rent_roll", False))
    market_vacancy_pct = float(params.get("market_vacancy_pct", 0.0) or 0.0)
    downtime_months = int(params.get("downtime_months", 0) or 0)
    rent_roll = params.get("rent_roll") if use_rent_roll else None
    appreciation_rate = float(params.get("appreciation_rate", 0.0)) or 0.0
    selling_costs_pct = float(params.get("selling_costs", 0.0)) or 0.0
    tax_rate_pct = float(params.get("tax_rate", 0.0)) or 0.0
    discount_rate = float(params.get("discount_rate", 0.0)) or 0.0
    exit_method = params.get("exit_method", "Appreciation")
    terminal_cap_rate = float(params.get("terminal_cap_rate") or 0.0)
    stabilized_noi_pct = float(params.get("stabilized_noi_pct") or 0.0)
    interest_only = bool(params.get("interest_only", False))
    io_months = int(params.get("io_months", 0) or 0)
    refinance = bool(params.get("refinance", False))
    refi_year = int(params.get("refi_year", 0) or 0)
    refi_rate = float(params.get("refi_rate", 0.0) or 0.0)
    refi_term = int(params.get("refi_term", 0) or 0)
    tax_method = params.get("tax_method", "Simple (blended rate)")
    land_allocation_pct = float(params.get("land_allocation_pct") or 0.0) if params.get("land_allocation_pct") is not None else None

    # Loan and upfront costs
    down_payment = property_value * (down_payment_pct / 100.0)
    loan_amount = property_value - down_payment
    points_cost = loan_amount * (points_pct / 100.0)
    closing_costs = property_value * (closing_costs_pct / 100.0)
    total_investment = down_payment + closing_costs + points_cost

    monthly_rate = (interest_rate / 100.0) / 12.0
    total_payments = loan_term * 12
    # Interest-only handling for the first io_months
    amortizing_monthly_payment = npf.pmt(monthly_rate, total_payments, -loan_amount) if loan_amount > 0 and monthly_rate > 0 and total_payments > 0 else 0.0
    monthly_payment = amortizing_monthly_payment

    rows = []
    cfs = []  # annual cash flows including year 0
    remaining_balance = loan_amount

    for year in range(0, holding_period + 1):
        current_value = property_value * (1 + appreciation_rate / 100.0) ** year
        # Revenue:
        if use_rent_roll and isinstance(rent_roll, list):
            # Build annual rent from tenants; apply growth, start offsets, rollover downtime
            annual_rent = 0.0
            for tenant in rent_roll:
                rsf = float(tenant.get("rsf", 0.0) or 0.0)
                base_psf = float(tenant.get("base_rent_psf", 0.0) or 0.0)
                growth = float(tenant.get("growth_pct", 0.0) or 0.0)
                start_offset_m = int(tenant.get("start_offset_months", 0) or 0)
                term_years = int(tenant.get("term_years", 0) or 0)

                # Is tenant active this year?
                start_year = start_offset_m // 12
                end_year_exclusive = start_year + term_years
                if year < start_year or year >= end_year_exclusive:
                    continue

                # Apply downtime only in rollover years (handled by skipping months → approximate by vacancy)
                tenant_annual = rsf * base_psf * ((1 + growth / 100.0) ** max(0, year - start_year))
                annual_rent += tenant_annual

            # Apply market vacancy
            annual_rent *= (1 - market_vacancy_pct / 100.0)
        else:
            annual_rent = (monthly_rent * 12.0) * ((1 + rent_growth / 100.0) ** year)
        annual_expenses = (monthly_expenses * 12.0) * ((1 + expense_growth / 100.0) ** year)

        # Mortgage schedule for the year
        annual_interest = 0.0
        annual_principal = 0.0
        annual_mortgage_payment = 0.0
        if year < loan_term and monthly_rate >= 0 and loan_amount > 0:
            for m in range(12):
                month_index = year * 12 + m
                interest_payment = remaining_balance * monthly_rate
                if interest_only and month_index < io_months:
                    principal_payment = 0.0
                    payment = interest_payment
                else:
                    # Switch to amortizing payment
                    payment = monthly_payment
                    principal_payment = payment - interest_payment
                    principal_payment = min(principal_payment, remaining_balance)
                    remaining_balance -= principal_payment
                annual_interest += interest_payment
                annual_principal += principal_payment
                annual_mortgage_payment += payment

        # Mid-hold refinance: pay off remaining balance at refi_year, replace with new loan
        if refinance and year == refi_year:
            # Cash-out/in flows are captured via change in debt; assume no additional costs for simplicity now
            # New loan sized to remaining balance; reamortize at refi_rate/refi_term
            new_rate = refi_rate / 100.0 / 12.0
            new_total_payments = refi_term * 12
            # Replace payment schedule from next month
            amortizing_monthly_payment = npf.pmt(new_rate, new_total_payments, -remaining_balance) if remaining_balance > 0 and new_rate > 0 else 0.0
            monthly_rate = new_rate
            monthly_payment = amortizing_monthly_payment

        # Net operating cash before financing
        noi = annual_rent - annual_expenses
        # Net cash flow after debt service
        net_cash_flow = noi - annual_mortgage_payment

        # Year 0 includes initial cash outlay
        if year == 0:
            net_cash_flow -= total_investment

        # At exit year, add sale proceeds net of selling costs and taxes, and subtract any remaining loan payoff
        sale_proceeds_net = 0.0
        if year == holding_period:
            if exit_method == "Terminal Cap" and terminal_cap_rate > 0:
                # Use terminal cap on stabilized NOI (either from NOI or a user %)
                stabilized_noi = noi if stabilized_noi_pct == 0 else current_value * (stabilized_noi_pct / 100.0)
                gross_sale_price = stabilized_noi / (terminal_cap_rate / 100.0)
            else:
                gross_sale_price = current_value
            selling_costs_amt = gross_sale_price * (selling_costs_pct / 100.0)
            pre_tax_sale_proceeds = gross_sale_price - selling_costs_amt - remaining_balance
            # Taxes: simple or detailed
            if tax_method.startswith("Detailed") and land_allocation_pct is not None:
                improvements_basis = property_value * (1 - land_allocation_pct / 100.0) + closing_costs + points_cost
                depreciation_years = 39
                years_held = max(1, holding_period)
                accumulated_depr = (improvements_basis / depreciation_years) * years_held
                adjusted_basis = property_value + closing_costs + points_cost - accumulated_depr
                taxable_gain = max(0.0, gross_sale_price - selling_costs_amt - adjusted_basis)
                # Approximate tax: blended for now using tax_rate_pct; recapture included in blended
                taxes_due = taxable_gain * (tax_rate_pct / 100.0)
            else:
                taxable_gain = max(0.0, gross_sale_price - selling_costs_amt - (property_value + closing_costs + points_cost))
                taxes_due = taxable_gain * (tax_rate_pct / 100.0)
            sale_proceeds_net = pre_tax_sale_proceeds - taxes_due
            net_cash_flow += sale_proceeds_net

        cfs.append(net_cash_flow)

        period_start = params["purchase_date"] + relativedelta(years=year)
        period_end = period_start + relativedelta(years=1) - timedelta(days=1)

        rows.append(
            {
                "Year": year,
                "Period": f"{period_start:%m/%d/%Y} – {period_end:%m/%d/%Y}",
                "Property Value": round(current_value),
                "Rental Income": round(annual_rent),
                "Operating Expenses": -round(annual_expenses),
                "Mortgage Payment": -round(annual_mortgage_payment),
                "Principal": round(annual_principal),
                "Interest": -round(annual_interest),
                "NOI": round(noi),
                "Net Cash Flow": round(net_cash_flow),
            }
        )

    # Metrics
    npv = float(npf.npv(discount_rate / 100.0, cfs)) if len(cfs) > 0 else 0.0
    try:
        irr = float(npf.irr(cfs)) * 100.0 if len(cfs) > 1 else 0.0
    except Exception:
        irr = 0.0
    total_return = sum(cfs[1:])  # excludes initial investment which is in cfs[0]
    roi = (total_return / total_investment * 100.0) if total_investment > 0 else 0.0
    cap_rate = ((monthly_rent * 12.0 - monthly_expenses * 12.0) / property_value * 100.0) if property_value > 0 else 0.0

    cumulative_cf = np.cumsum(cfs)
    payback_idx = np.where(cumulative_cf >= 0)[0]
    payback_years = int(payback_idx[0]) if len(payback_idx) > 0 else holding_period

    summary = {
        "Option": name,
        "Purchase Date": purchase_date.strftime("%m/%d/%Y"),
        "Property Value": f"${property_value:,.0f}",
        "Down Payment": f"${down_payment:,.0f}",
        "Loan Amount": f"${loan_amount:,.0f}",
        "Monthly Payment": f"${monthly_payment:,.0f}",
        "Closing Costs": f"${closing_costs:,.0f}",
        "Points": f"${points_cost:,.0f}",
        "Total Investment": f"${total_investment:,.0f}",
        "Final Property Value": f"${property_value * (1 + appreciation_rate / 100.0) ** holding_period:,.0f}",
        "Total Return": f"${total_return:,.0f}",
        f"NPV ({discount_rate:.2f}%)": f"${npv:,.0f}",
        "IRR": f"{irr:.2f}%",
        "ROI": f"{roi:.2f}%",
        "Payback (years)": payback_years,
        "Cap Rate": f"{cap_rate:.2f}%",
        "Cash-on-Cash": f"{((monthly_rent * 12.0 - monthly_expenses * 12.0) / total_investment * 100.0) if total_investment > 0 else 0.0:.2f}%",
    }

    return summary, pd.DataFrame(rows)

def calculate_purchase_metrics(params):
    """Calculate purchase metrics based on input parameters."""
    return analyze_purchase(params)
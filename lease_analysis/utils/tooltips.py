"""
Tooltips and help text for UI components.
"""

TOOLTIPS = {
    # Basic Information
    "term_mos": "Total duration of the lease in months. For example, a 5-year lease would be 60 months.",
    "start_date": "The date when the lease begins. All calculations start from this date.",
    "sqft": "Rentable square footage (RSF) of the space. This is the area used for rent calculations.",
    
    # Lease Type
    "lease_type": """
    Full Service (Gross): Landlord pays operating expenses up to a base year amount.
    Triple Net (NNN): Tenant pays all operating expenses in addition to base rent.
    """,
    "base_year": "In Full Service leases, the baseline year for operating expenses. Tenant only pays increases above this amount.",
    "expense_stop": "Maximum operating expenses the landlord will cover in a Full Service lease.",
    
    # Rent and OPEX
    "base_rent": "Base rent per square foot per year, not including operating expenses or other costs.",
    "rent_increase": "Annual percentage increase in base rent. Applied on each lease anniversary.",
    "custom_increases": "Specify different rent increases for each year instead of a single rate.",
    "opex": "Operating expenses per square foot per year (e.g., utilities, maintenance, taxes, insurance).",
    "opex_increase": "Annual percentage increase in operating expenses.",
    
    # Free Rent and Credits
    "free_rent": "Number of months where base rent is abated (free). Only this reduces Net Cash Flow.",
    "ti_allowance": """
    Tenant Improvement (TI) allowance per square foot.
    This is a one-time credit for space improvements.
    Shows in summary only, does not affect cash flow.
    """,
    "moving_expense": """
    Moving expense allowance per square foot.
    This is a one-time credit for relocation costs.
    Shows in summary only, does not affect cash flow.
    """,
    "additional_credit": """
    Other one-time credits per square foot (e.g., early occupancy credit).
    Shows in summary only, does not affect cash flow.
    """,
    
    # Parking
    "parking_ratio": "Number of parking spaces per 1,000 square feet of leased space.",
    "parking_cost": "Monthly cost per parking space.",
    "reserved_parking": "Number of reserved (dedicated) parking spaces.",
    "unreserved_parking": "Number of unreserved (first come, first served) parking spaces.",
    
    # Financial Metrics
    "npv": """
    Net Present Value: The current value of all future cash flows,
    discounted at the specified rate. A lower (more negative) NPV
    means a more expensive lease in today's dollars.
    """,
    "discount_rate": """
    Rate used to discount future cash flows to present value.
    Higher rates give less weight to payments further in the future.
    Often set to the company's cost of capital.
    """,
    "total_cost": "Total undiscounted cost over the lease term, including rent, operating expenses, and parking.",
    "effective_rent": """
    Average annual rent per square foot after considering all costs and credits.
    Calculated by converting total NPV to an average annual cost.
    """,
    "payback": """
    Number of months until landlord incentives (TI, free rent, credits)
    are recouped through monthly rent payments.
    """,
    
    # Comparison
    "comparison": """
    Compare up to 5 different lease scenarios side by side.
    Each scenario can have different terms, rates, and incentives.
    """,
    
    # Analysis Results
    "base_cost": "Annual base rent cost (rent per SF × square footage).",
    "opex_cost": """
    Annual operating expense cost:
    - NNN: Full OPEX amount
    - Full Service: Only increases above base year
    """,
    "parking_exp": "Annual parking cost (monthly rate × number of spaces × 12).",
    "net_cf": """
    Net Cash Flow: Total annual cost including:
    - Base rent
    - Operating expenses
    - Parking costs
    - Rent abatement (free rent) credits
    Does NOT include TI, moving, or other one-time credits.
    """
}

def get_tooltip(key: str) -> str:
    """Get tooltip text for a given key."""
    return TOOLTIPS.get(key, "")

def explain_with_tooltip(label: str, key: str) -> str:
    """Create a label with tooltip icon."""
    tooltip = get_tooltip(key)
    if not tooltip:
        return label
    return f'{label} <span title="{tooltip}">ℹ️</span>'

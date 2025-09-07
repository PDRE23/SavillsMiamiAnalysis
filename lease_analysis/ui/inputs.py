import streamlit as st
import pandas as pd
from datetime import date
from lease_analysis.utils.lease_calculator import calculate_lease_metrics, analyze_lease
from lease_analysis.utils.ui_helpers import (
    create_metric_section,
    create_section_card,
    create_input_group,
    create_info_box,
    create_divider,
    create_validation_message,
    validate_date_input,
    create_validated_number_input,
    create_tab_container,
    create_scenario_tabs
)

def style_inputs():
    """Apply custom styling to input fields."""
    st.markdown("""
        <style>
        /* Reset all input containers to full width */
        .stTextInput, .stNumberInput, .stSelectbox {
            width: 100% !important;
        }

        /* Ensure all direct div children are full width */
        .stTextInput > div,
        .stNumberInput > div,
        .stSelectbox > div {
            width: 100% !important;
            max-width: none !important;
            margin-bottom: 1rem !important;
        }

        /* Style the input container */
        .stTextInput > div > div,
        .stNumberInput > div > div,
        .stSelectbox > div > div {
            width: 100% !important;
            background: #f8fafc !important;
            border-radius: 0.75rem !important;
            padding: 0.25rem !important;
            min-height: 42px !important;
            display: flex !important;
            align-items: center !important;
            position: relative !important;
        }

        /* Style the input field */
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input,
        .stSelectbox > div > div > div {
            width: 100% !important;
            background: white !important;
            border-radius: 0.5rem !important;
            border: 1px solid rgba(203, 213, 225, 0.8) !important;
            padding: 0.75rem !important;
            font-family: 'Inter', sans-serif !important;
            font-size: 0.9rem !important;
            line-height: 1.2 !important;
            min-height: 42px !important;
        }

        /* Number input specific styles */
        .stNumberInput > div > div {
            padding-right: 70px !important; /* Make room for buttons */
        }

        /* Style the increment/decrement button container */
        .stNumberInput > div > div > div:last-child {
            position: absolute !important;
            right: 0.5rem !important;
            top: 50% !important;
            transform: translateY(-50%) !important;
            display: flex !important;
            gap: 0.25rem !important;
            background: transparent !important;
            padding: 0.25rem !important;
            z-index: 2 !important;
        }

        /* Style the increment/decrement buttons */
        .stNumberInput > div > div > div:last-child > button {
            width: 28px !important;
            height: 28px !important;
            padding: 0 !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            border-radius: 0.375rem !important;
            background: white !important;
            border: 1px solid rgba(203, 213, 225, 0.8) !important;
            cursor: pointer !important;
            transition: all 0.2s ease !important;
        }

        /* Button hover state */
        .stNumberInput > div > div > div:last-child > button:hover {
            background: #f8fafc !important;
            border-color: var(--accent-blue) !important;
        }
        </style>
    """, unsafe_allow_html=True)

style_inputs()

def create_basic_info_section(i, name, start_dt, term_mos, sqft):
    """Create the basic information section."""
    create_section_card(
        "Basic Information",
        icon="📋",
        help_text="Enter the fundamental lease parameters"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input(
            "Scenario Name",
            name,
            key=f"name{i}",
            help="A descriptive name for this scenario"
        )
        if not name.strip():
            create_validation_message("Scenario Name is required", "error")
        
        term_mos = create_validated_number_input(
            "Lease Term (months)",
            key=f"tm{i}",
            min_value=1,
            max_value=600,
            value=term_mos,
            step=1,
            required=True,
            help="Total duration of the lease in months"
        )
        
    with col2:
        start_dt = st.date_input(
            "Lease Commencement",
            start_dt,
            key=f"sd{i}",
            help="The start date of the lease"
        )
        date_messages = validate_date_input(
            start_dt,
            min_date=date.today(),
            label="Lease Commencement"
        )
        for message, type in date_messages:
            create_validation_message(message, type)
        
        sqft = create_validated_number_input(
            "Rentable Square Footage",
            key=f"sq{i}",
            min_value=1,
            max_value=10000000,  # 10 million sq ft
            value=sqft,
            step=1,
            required=True,
            help="Total rentable area in square feet"
        )
    
    # Show calculated values
    if sqft > 0 and term_mos > 0:
        st.markdown(f"""
            <div style="
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 1rem;
                margin: 1rem 0;">
                <p style="
                    margin: 0;
                    color: #1B365D;
                    font-size: 0.9rem;">
                    📊 Term Summary: {term_mos:,} months ({term_mos/12:.1f} years) | {sqft:,} SF
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    return name, start_dt, term_mos, sqft

def create_rent_opex_section(i, lease_type, term_mos):
    """Create the rent and operating expenses section."""
    # Get values from session state if they exist
    state_key = f"rent_opex_state_{i}"
    if state_key not in st.session_state:
        st.session_state[state_key] = {
            'opex': 0.0,
            'opexinc': 3.0,
            'opex_base': None,
            'base': 0.0,
            'inc': 3.0,
            'rent_incs': None,
            'custom_inc': False,
            'mg': False,
            'cam': 0.0,
            'taxes': 0.0,
            'insurance': 0.0,
            'utilities': 0.0
        }
    
    state = st.session_state[state_key]

    with st.container():
        create_section_card(
            "Rent & Operating Expenses",
            icon="💰",
            help_text="Configure base rent, operating expenses, and escalations"
        )
        
        # Create two columns for rent and operating expenses
        col1, col2 = st.columns(2)
        
        with col1:
            if lease_type == "Triple Net (NNN)":
                st.markdown("##### Operating Expenses (NNN / Modified Gross)")
                state['mg'] = st.checkbox(
                    "Configure Modified Gross (e.g., Net of Electric)", 
                    key=f"mg{i}",
                    value=state['mg']
                )
                if state['mg']:
                    create_info_box(
                        "Select tenant-paid components to build OPEX for Modified Gross lease",
                        type="info"
                    )
                    
                    state['cam'] = create_validated_number_input(
                        "CAM ($/SF/yr)",
                        key=f"mg_cam{i}",
                        min_value=0.0,
                        max_value=1000.0,  # $1000/SF/yr max
                        value=state['cam'],
                        step=0.01,
                        required=False,
                        help="Common Area Maintenance costs per square foot per year"
                    )
                    
                    state['taxes'] = create_validated_number_input(
                        "Taxes ($/SF/yr)",
                        min_value=0.0,
                        max_value=1000.0,
                        value=state['taxes'],
                        step=0.01,
                        key=f"mg_tax{i}",
                        required=False,
                        help="Property taxes per square foot per year"
                    )

                    state['insurance'] = create_validated_number_input(
                        "Insurance ($/SF/yr)",
                        min_value=0.0,
                        max_value=100.0,
                        value=state['insurance'],
                        step=0.01,
                        key=f"mg_ins{i}",
                        required=False,
                        help="Insurance costs per square foot per year"
                    )

                    state['utilities'] = create_validated_number_input(
                        "Utilities/Electric ($/SF/yr)",
                        min_value=0.0,
                        max_value=100.0,
                        value=state['utilities'],
                        step=0.01,
                        key=f"mg_util{i}",
                        required=False,
                        help="Utility costs per square foot per year"
                    )
                    
                    opex = create_validated_number_input(
                        "OPEX Base Year ($/SF/yr)",
                        min_value=0.0,
                        max_value=1000.0,  # $1000/SF/yr max
                        value=0.0,
                        step=0.1,  # Allow finer control
                        format="%.2f",  # Show 2 decimal places
                        key=f"ox{i}",
                        required=False,
                        help="Base year operating expenses per square foot per year"
                    )

                    opexinc = create_validated_number_input(
                        "OPEX Annual Increase (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=3.0,
                        step=0.1,
                        key=f"oi{i}",
                        required=False,
                        help="Expected annual increase in operating expenses"
                    )
                    opex_base = None
            else:
                st.markdown("##### Base-Year Operating Expenses (Full Service)")
                opex = create_validated_number_input(
                    "OPEX Base Year ($/SF/yr)",
                    min_value=0.0,
                    max_value=1000.0,  # $1000/SF/yr max
                    value=0.0,
                    step=0.01,
                    key=f"fsg_ox{i}",
                    required=False,
                    help="Base year operating expenses per square foot per year"
                )
                opexinc = create_validated_number_input(
                    "OPEX Annual Increase (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=3.0,
                    step=0.1,
                    key=f"fsg_oi{i}",
                    required=False,
                    help="Expected annual increase in operating expenses"
                )
                opex_base = opex
        
        with col2:
            st.markdown("##### Base Rent")
            state['base'] = create_validated_number_input(
                "Base Rent ($/SF/yr)",
                min_value=0.0,
                max_value=1000.0,  # $1000/SF/yr max
                value=state['base'],
                step=0.01,
                key=f"b{i}",
                required=False,
                help="Base rent per square foot per year"
            )
            
            state['custom_inc'] = st.checkbox(
                "Custom Annual Increases",
                value=state['custom_inc'],
                key=f"ci{i}"
            )
            
            st.markdown("##### Base Rent Increases")
            if state['custom_inc']:
                yrs = term_mos//12 + (1 if term_mos%12 else 0)
                state['rent_incs'] = [0.0] * yrs if not state['rent_incs'] else state['rent_incs']
                
                num_increases = st.number_input(
                    "Number of Years with Increases",
                    min_value=0,
                    max_value=yrs,
                    value=len([x for x in state['rent_incs'] if x > 0]),
                    step=1,
                    key=f"num_inc{i}"
                )
                
                if num_increases > 0:
                    st.markdown("Specify the year and increase percentage for each increase:")
                    for j in range(num_increases):
                        col1, col2 = st.columns(2)
                        with col1:
                            year = create_validated_number_input(
                                f"Increase {j+1} Year",
                                min_value=1,
                                max_value=yrs,
                                value=1,
                                step=1,
                                key=f"inc_yr_{i}_{j}",
                                required=False,
                                help=f"Year when increase {j+1} takes effect"
                            )
                        with col2:
                            pct = create_validated_number_input(
                                f"Increase {j+1} (%)",
                                min_value=0.0,
                                max_value=100.0,
                                value=state['rent_incs'][year-1] if year <= len(state['rent_incs']) else 0.0,
                                step=0.1,
                                key=f"inc_pct_{i}_{j}",
                                required=False,
                                help=f"Percentage increase for year {year}"
                            )
                            if year <= len(state['rent_incs']):
                                state['rent_incs'][year-1] = pct
            else:
                state['rent_incs'] = None
                state['inc'] = create_validated_number_input(
                    "Annual Rent Increase (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=state['inc'],
                    step=0.1,
                    key=f"r{i}",
                    required=False,
                    help="Annual percentage increase in base rent"
                )
        
        # Show summary of rent and OPEX
        total_initial = state['base'] + (state['opex'] if lease_type == "Triple Net (NNN)" else 0)
        st.markdown(f"""
            <div style="
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 1rem;
                margin: 1rem 0;">
                <p style="
                    margin: 0;
                    color: #1B365D;
                    font-size: 0.9rem;">
                    📊 Cost Summary:<br>
                    Base Rent: ${state['base']:.2f}/SF/yr<br>
                    OPEX: ${state['opex']:.2f}/SF/yr<br>
                    Total Initial Cost: ${total_initial:.2f}/SF/yr
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        return (state['opex'], state['opexinc'], state['opex_base'],
                state['base'], state['inc'], state['rent_incs'],
                state['custom_inc'])

def create_parking_section(i, sqft):
    """Create the parking section."""
    with st.container():
        create_section_card(
            "Parking",
            icon="🅿️",
            help_text="Configure parking spaces and costs"
        )
        
        # Initialize parking variables
        park_spaces = 0
        reserved_spaces = 0
        unreserved_spaces = 0
        reserved_cost = 0.0
        unreserved_cost = 0.0
        park_cost = 0.0
        
        # Fixed vs Ratio-based parking
        fxp = st.checkbox("Fixed Parking Spaces", key=f"fxp{i}")
        if fxp:
            park_spaces = st.number_input("Total Spaces", 0, 10000, 0, 1, key=f"ps{i}")
            reserved_spaces = st.number_input("Reserved Spaces", 0, park_spaces, 0, 1, key=f"rps{i}")
            unreserved_spaces = park_spaces - reserved_spaces
            st.caption(f"→ {unreserved_spaces} unreserved spaces")
        else:
            ratio = st.number_input("Ratio (spaces/1k SF)", 0.0, 10.0, 0.0, 0.1, key=f"rt{i}")
            park_spaces = int(round(ratio*(sqft or 0)/1000))
            st.caption(f"→ {park_spaces} total spaces")
            reserved_spaces = st.number_input("Number of Reserved Spaces", 0, park_spaces, 0, 1, key=f"rps{i}")
            unreserved_spaces = park_spaces - reserved_spaces
            st.caption(f"→ {unreserved_spaces} unreserved spaces")
        
        # Parking costs
        col1, col2 = st.columns(2)
        with col1:
            unreserved_cost = create_validated_number_input(
                "Unreserved Parking ($/space/mo)",
                key=f"upc{i}",
                min_value=0.0,
                max_value=2000.0,  # $2000/space/mo max
                value=0.0,
                step=0.01,
                required=False,
                help="Cost per unreserved parking space per month"
            )
        with col2:
            reserved_cost = create_validated_number_input(
                "Reserved Parking ($/space/mo)",
                key=f"rpc{i}",
                min_value=0.0,
                max_value=3000.0,  # $3000/space/mo max
                value=0.0,
                step=0.01,
                required=False,
                help="Cost per reserved parking space per month"
            )
        
        # Calculate total parking cost
        park_cost = (unreserved_spaces * unreserved_cost + reserved_spaces * reserved_cost) / park_spaces if park_spaces > 0 else 0
        
        # Show summary if there are parking spaces
        if park_spaces > 0:
            st.markdown(f"""
                <div style="
                    background-color: #f8f9fa;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 1rem 0;">
                    <p style="
                        margin: 0;
                        color: #1B365D;
                        font-size: 0.9rem;">
                        📊 Parking Summary: {park_spaces:,} total spaces ({reserved_spaces:,} reserved, {unreserved_spaces:,} unreserved)
                        <br>Average cost per space: ${park_cost:.2f}/space/mo
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        return park_cost, park_spaces, reserved_spaces, unreserved_spaces, reserved_cost, unreserved_cost

def create_construction_section(i, sqft):
    """Create the construction and TI section."""
    with st.container():
        create_section_card(
            "Construction & TI",
            icon="🏗️",
            help_text="Configure construction costs and tenant improvements"
        )
        
        # Initialize variables
        const_sf = 0.0
        ti_sf = 0.0
        
        st.markdown("The tenant will be responsible for any construction costs that exceed the TI allowance.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### Construction Costs")
            const_sf = create_validated_number_input(
                "Construction Cost ($/SF)",
                min_value=0.0,
                max_value=1000.0,  # $1000/SF max
                value=0.0,
                step=0.01,
                key=f"cc{i}",
                required=False,
                help="Construction cost per square foot"
            )
        
        with col2:
            st.markdown("##### TI Allowance")
            ti_sf = create_validated_number_input(
                "TI Allowance ($/SF)",
                min_value=0.0,
                max_value=500.0,  # $500/SF max
                value=0.0,
                step=1.0,
                key=f"ti{i}",
                required=False,
                help="Tenant improvement allowance per square foot"
            )
            ti_fx = st.checkbox("Fixed TI Allowance (total $)", key=f"tifx{i}")
            if ti_fx:
                tot = create_validated_number_input(
                    "TI Allowance (total $)",
                    min_value=0.0,
                    max_value=50000000.0,  # $50M max
                    value=0.0,
                    step=1.0,
                    key=f"titot{i}",
                    required=False,
                    help="Fixed tenant improvement allowance amount"
                )
                ti_sf = tot/(sqft or 1)
        
        # Calculate and display the tenant's responsibility
        if const_sf > ti_sf:
            tenant_responsibility = const_sf - ti_sf
            st.info(f"Tenant will be responsible for ${tenant_responsibility:.2f}/SF in excess of the TI allowance")
        
        return const_sf, ti_sf

def create_additional_section(i, term_mos, sqft):
    """Create the additional costs section."""
    with st.container():
        create_section_card(
            "Additional Costs & Credits",
            icon="💳",
            help_text="Configure moving expenses, abatement, and other credits"
        )
        
        # Initialize variables
        mv_sf = 0.0
        free_mo = 0
        add_cred = 0.0
        cust_ab = False
        abates = None
        disc_pct = 0.0
        
        # Moving expenses
        st.markdown("#### Additional Costs")
        mv_sf = create_validated_number_input(
            "Moving Exp ($/SF)",
            min_value=0.0,
            max_value=100.0,  # $100/SF max
            value=0.0,
            step=0.01,
            key=f"mv{i}",
            required=False,
            help="Moving expenses per square foot"
        )
        
        # Abatement and credits
        st.markdown("#### Abatement & Credits")
        cust_ab = st.checkbox("Custom Abatement per Year", key=f"cab{i}")
        if cust_ab:
            yrs = term_mos//12 + (1 if term_mos%12 else 0)
            abates = [st.number_input(
                f"Year {y} Abate (mo)",
                min_value=0,
                max_value=term_mos,
                value=0,
                step=1,
                key=f"abate_{i}_{y}",
                help=f"Number of months of rent abatement in year {y}"
            ) for y in range(1,yrs+1)]
            free_mo = 0
        else:
            abates = None
            free_mo = create_validated_number_input(
                "Rent Abatement (mo)",
                min_value=0,
                max_value=24,
                value=0,
                step=1,
                key=f"fr{i}",
                required=False,
                help="Total months of rent abatement"
            )
        
        # Additional credits
        ac_fx = st.checkbox("Fixed Additional Credits (total $)", key=f"acfx{i}")
        if ac_fx:
            ac_tot = create_validated_number_input(
                "Additional Credits (total $)",
                min_value=0.0,
                max_value=10000000.0,  # $10M max
                value=0.0,
                step=1.0,
                key=f"ac_tot{i}",
                required=False,
                help="Total additional credits amount"
            )
            add_cred = ac_tot/(sqft or 1)  # Note: sqft needs to be passed as parameter
        else:
            add_cred = create_validated_number_input(
                "Additional Credits ($/SF)",
                min_value=0.0,
                max_value=1000.0,  # $1000/SF max
                value=0.0,
                step=0.01,
                key=f"ac{i}",
                required=False,
                help="Additional credits per square foot"
            )
        
        # Analysis parameters
        st.markdown("#### Analysis Parameters")
        disc_pct = create_validated_number_input(
            "Discount Rate (%)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=0.01,
            key=f"dr{i}",
            required=False,
            help="Annual discount rate for present value calculations"
        )
        
        # Show summary if there are any costs or credits
        if mv_sf > 0 or free_mo > 0 or add_cred > 0:
            st.markdown(f"""
                <div style="
                    background-color: #f8f9fa;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 1rem 0;">
                    <p style="
                        margin: 0;
                        color: #1B365D;
                        font-size: 0.9rem;">
                        📊 Additional Costs Summary:<br>
                        Moving Expenses: ${mv_sf:.2f}/SF<br>
                        Rent Abatement: {free_mo if not cust_ab else sum(abates)} months<br>
                        Additional Credits: ${add_cred:.2f}/SF
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        return mv_sf, free_mo, add_cred, cust_ab, abates, disc_pct

def create_input_form(i):
    """
    Create a form for lease input parameters.
    
    Args:
        i (int): Form index for unique keys
        
    Returns:
        dict: Dictionary containing the input parameters
    """
    # Initialize variables
    lease_type = "Full Service (Gross)"  # Default lease type
    
    with st.expander(f"Scenario {i+1}", expanded=(i==0)):
        # Apply scenario tab styling
        create_scenario_tabs()
        
        # Create tabs for different sections
        basic_tab, rent_tab, parking_tab, construction_tab, additional_tab = st.tabs([
            "📋 Basic Info",
            "💰 Rent & OPEX",
            "🅿️ Parking",
            "🏗️ Construction",
            "💳 Additional"
        ])
        
        # Initialize default values
        name = f"Option {i+1}"
        start_dt = date.today()
        term_mos = 1
        sqft = 1
        
        # Basic Information Tab
        with basic_tab:
            name, start_dt, term_mos, sqft = create_basic_info_section(
                i, name, start_dt, term_mos, sqft
            )
        
        # Rent & OPEX Tab
        with rent_tab:
            # Lease Type Selection
            lease_type = st.selectbox(
                "Lease Type",
                ["Full Service (Gross)", "Triple Net (NNN) or Modified Gross"],
                key=f"lt{i}",
                help="Choose between Full Service (landlord pays expenses) or Triple Net/Modified Gross (tenant pays some/all expenses)"
            )
            
            opex, opexinc, opex_base, base, inc, rent_incs, custom_inc = create_rent_opex_section(
                i, lease_type, term_mos
            )
        
        # Parking Tab
        with parking_tab:
            park_cost, park_spaces, reserved_spaces, unreserved_spaces, reserved_cost, unreserved_cost = create_parking_section(
                i, sqft
            )
        
        # Construction Tab
        with construction_tab:
            const_sf, ti_sf = create_construction_section(
                i, sqft
            )
        
        # Additional Tab
        with additional_tab:
            mv_sf, free_mo, add_cred, cust_ab, abates, disc_pct = create_additional_section(
                i, term_mos, sqft
            )
        # Scenario Header
        st.markdown(f"""
            <div style="
                background: linear-gradient(90deg, #1B365D, #4A90E2);
                color: white;
                padding: 1rem;
                border-radius: 10px;
                margin-bottom: 1.5rem;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="
                    margin: 0;
                    font-family: 'Inter', sans-serif;
                    font-size: 1.5em;
                    font-weight: bold;">
                    ✨ Scenario {i+1}
                </h2>
            </div>
        """, unsafe_allow_html=True)
        
        # Initialize default values
        name = f"Option {i+1}"
        start_dt = date.today()
        term_mos = 1
        sqft = 1
        
        return {
            "name": name,
            "start_date": start_dt,
            "term_mos": term_mos,
            "sqft": sqft,
            "base": base,
            "inc": inc if not custom_inc else None,
            "rent_incs": rent_incs,
            "lease_type": lease_type,
            "opex_base": opex_base,
            "opex": opex,
            "opexinc": opexinc,
            "park_cost": park_cost,
            "park_spaces": park_spaces,
            "reserved_spaces": reserved_spaces,
            "unreserved_spaces": unreserved_spaces,
            "reserved_cost": reserved_cost,
            "unreserved_cost": unreserved_cost,
            "move_exp": mv_sf,
            "construction": const_sf,
            "free": free_mo,
            "ti": ti_sf,
            "add_cred": add_cred,
            "disc": disc_pct,
            "custom_abate": cust_ab,
            "abates": abates,
        }

def render_inputs_tab():
    """Render the inputs tab with lease parameters and analysis controls."""
    st.header("Configure & Compare Scenarios")
    # Create a more prominent comparison section

    
    col1, col2 = st.columns([3, 2])
    with col1:
        compare = st.checkbox(
            "Enable Multiple Scenarios",
            help="Compare different lease scenarios side by side"
        )
    with col2:
        if compare:
            count = st.number_input(
                "Number of Scenarios",
                min_value=1,
                max_value=10,
                value=2,
                help="How many scenarios would you like to compare?"
            )
        else:
            count = 1
    inputs = []
    for i in range(int(count)):
        inputs.append(create_input_form(i))
    if st.button("Run Analysis"):
        results = []
        for params in inputs:
            try:
                summary, cash_flow = analyze_lease(params)
                results.append((params, summary, cash_flow))
            except Exception as e:
                st.error(f"Error analyzing lease scenario: {str(e)}")
                return
        
        st.session_state["results"] = results
        st.success("Analysis completed! Check the Analysis tab for results.")
    
    # Add copyright at the bottom with extra spacing and lighter color
    st.markdown("<br><br><br>", unsafe_allow_html=True)  # Extra space
    st.markdown("<p style='font-size: 0.7em; color: #cccccc; text-align: center;'>© 2025 DBREC. All rights reserved.</p>", unsafe_allow_html=True) 
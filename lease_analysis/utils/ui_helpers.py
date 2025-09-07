import streamlit as st

def create_tab_container():
    """Creates a container for tabs with consistent styling."""
    st.markdown("""
        <style>
            .stTabs {
                padding: 0.5rem;
                margin-top: 1rem;
            }
            .stTabs [data-baseweb="tab-list"] {
                gap: 1rem;
                padding: 0.5rem;
                background: transparent;
                border-bottom: 2px solid #edf2f7;
            }
            .stTabs [data-baseweb="tab"] {
                height: 50px;
                padding: 0 1.5rem;
                white-space: pre;
                color: #718096;
                font-weight: 500;
                background: transparent;
                border: none;
                position: relative;
                transition: all 0.2s ease;
            }
            .stTabs [data-baseweb="tab"]::after {
                content: '';
                position: absolute;
                bottom: -2px;
                left: 0;
                right: 0;
                height: 2px;
                background: transparent;
                transition: all 0.2s ease;
            }
            .stTabs [data-baseweb="tab"]:hover {
                color: #1B365D;
            }
            .stTabs [data-baseweb="tab"]:hover::after {
                background: rgba(27, 54, 93, 0.2);
            }
            .stTabs [aria-selected="true"] {
                color: #1B365D !important;
                font-weight: 600;
            }
            .stTabs [aria-selected="true"]::after {
                background: #1B365D !important;
            }
            .stTabs [data-baseweb="tab-panel"] {
                padding: 2rem 0.5rem;
            }
            .stTabs [data-baseweb="tab"] span {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                font-size: 1rem;
            }
            .stTabs [data-baseweb="tab-highlight"] {
                display: none;
            }
        </style>
    """, unsafe_allow_html=True)

def create_scenario_tabs():
    """Creates a container for scenario tabs with consistent styling."""
    st.markdown("""
        <style>
            .scenario-tabs {
                margin-top: 1rem;
            }
            .scenario-tabs [data-baseweb="tab-list"] {
                gap: 0.5rem;
                padding: 0.25rem;
                background: #f8f9fa;
                border-radius: 8px;
                border: 1px solid #e0e0e0;
            }
            .scenario-tabs [data-baseweb="tab"] {
                padding: 0.75rem 1.25rem;
                color: #666;
                font-size: 0.9rem;
                font-weight: 500;
                background: white;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                transition: all 0.2s ease;
            }
            .scenario-tabs [data-baseweb="tab"]:hover {
                background: #f8f9fa;
                border-color: #1B365D;
                color: #1B365D;
            }
            .scenario-tabs [aria-selected="true"] {
                background: #1B365D !important;
                color: white !important;
                border-color: #1B365D !important;
            }
            .scenario-tabs [data-baseweb="tab-panel"] {
                padding: 1.5rem 0.5rem;
            }
        </style>
    """, unsafe_allow_html=True)


def create_section_card(title, icon="📋", help_text=None):
    """
    Creates a styled section card with title and optional help text.
    
    Args:
        title (str): Section title
        icon (str): Emoji icon for the section
        help_text (str): Optional help text to display
    """
    st.markdown(f"""
        <div style="
            background-color: white;
            border-radius: 10px;
            padding: 1rem;
            margin: 1rem 0;
            border: 1px solid #e0e0e0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
            <h3 style="
                margin: 0;
                color: #1B365D;
                font-family: 'Inter', sans-serif;
                font-size: 1.2rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;">
                {icon} {title}
            </h3>
            {f'<p style="margin: 0.5rem 0 0 0; color: #666; font-size: 0.9rem;">{help_text}</p>' if help_text else ''}
        </div>
    """, unsafe_allow_html=True)

def create_input_group(title, fields, columns=1):
    """
    Creates a styled input group with title and fields.
    
    Args:
        title (str): Group title
        fields (list): List of field labels
        columns (int): Number of columns (1 or 2)
    """
    st.markdown(f"""
        <div style="
            margin: 0.5rem 0;
            padding: 0.5rem 0;">
            <p style="
                color: #1B365D;
                font-weight: 600;
                font-size: 1rem;
                margin-bottom: 0.5rem;">
                {title}
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    if columns == 2:
        col1, col2 = st.columns(2)
        for i, field in enumerate(fields):
            with col1 if i % 2 == 0 else col2:
                st.text_input(field, key=f"{field.lower().replace(' ', '_')}")
    else:
        for field in fields:
            st.text_input(field, key=f"{field.lower().replace(' ', '_')}")

def create_info_box(message, type="info"):
    """
    Creates a styled info box.
    
    Args:
        message (str): Message to display
        type (str): Type of box ('info', 'success', 'warning', 'error')
    """
    colors = {
        "info": "#E8F2FF",
        "success": "#E6F4EA",
        "warning": "#FEF7E6",
        "error": "#FCE8E8"
    }
    icons = {
        "info": "ℹ️",
        "success": "✅",
        "warning": "⚠️",
        "error": "❌"
    }
    st.markdown(f"""
        <div style="
            background-color: {colors[type]};
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
            display: flex;
            align-items: center;
            gap: 0.5rem;">
            <span>{icons[type]}</span>
            <span style="color: #1B365D;">{message}</span>
        </div>
    """, unsafe_allow_html=True)

def create_divider(margin="2rem"):
    """Creates a styled divider."""
    st.markdown(f"""
        <div style="
            height: 1px;
            background: linear-gradient(90deg, rgba(27,54,93,0.1) 0%, rgba(27,54,93,0.2) 50%, rgba(27,54,93,0.1) 100%);
            margin: {margin} 0;">
        </div>
    """, unsafe_allow_html=True)

def create_validation_message(message, type="error", show_icon=True):
    """
    Creates a styled validation message.
    
    Args:
        message (str): Validation message to display
        type (str): Type of validation ('error', 'warning', 'success')
        show_icon (bool): Whether to show the validation icon
    """
    colors = {
        "error": "#DC2626",
        "warning": "#F59E0B",
        "success": "#10B981"
    }
    icons = {
        "error": "❌",
        "warning": "⚠️",
        "success": "✅"
    }
    
    st.markdown(f"""
        <div style="
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin: 0.25rem 0;
            padding: 0.5rem;
            border-radius: 4px;
            background-color: {colors[type]}10;
            border: 1px solid {colors[type]}25;">
            {f'<span>{icons[type]}</span>' if show_icon else ''}
            <span style="
                color: {colors[type]};
                font-size: 0.875rem;
                font-weight: 500;">
                {message}
            </span>
        </div>
    """, unsafe_allow_html=True)

def validate_numeric_input(value, min_val=None, max_val=None, required=True, label=None):
    """
    Validates a numeric input and returns validation messages.
    
    Args:
        value: The numeric value to validate
        min_val (float): Minimum allowed value
        max_val (float): Maximum allowed value
        required (bool): Whether the field is required
        label (str): Label for the field in validation messages
    
    Returns:
        list: List of validation messages
    """
    messages = []
    field_name = label or "Value"
    
    try:
        if value is None or (isinstance(value, (int, float)) and value == 0):
            if required:
                messages.append((f"{field_name} is required", "error"))
        else:
            num_value = float(value)
            if min_val is not None and num_value < min_val:
                messages.append((f"{field_name} must be at least {min_val:,}", "error"))
            if max_val is not None and num_value > max_val:
                messages.append((f"{field_name} must be no more than {max_val:,}", "error"))
    except (ValueError, TypeError):
        messages.append((f"{field_name} must be a valid number", "error"))
    
    return messages

def validate_date_input(value, min_date=None, max_date=None, required=True, label=None):
    """
    Validates a date input and returns validation messages.
    
    Args:
        value: The date value to validate
        min_date: Minimum allowed date
        max_date: Maximum allowed date
        required (bool): Whether the field is required
        label (str): Label for the field in validation messages
    
    Returns:
        list: List of validation messages
    """
    messages = []
    field_name = label or "Date"
    
    if value is None:
        if required:
            messages.append((f"{field_name} is required", "error"))
    else:
        if min_date and value < min_date:
            messages.append((f"{field_name} must be on or after {min_date.strftime('%m/%d/%Y')}", "error"))
        if max_date and value > max_date:
            messages.append((f"{field_name} must be on or before {max_date.strftime('%m/%d/%Y')}", "error"))
    
    return messages

def create_validated_number_input(label, key, min_value=None, max_value=None, value=None, step=None, required=True, help=None):
    """
    Creates a number input with validation.
    
    Args:
        label (str): Input label
        key (str): Unique key for the input
        min_value (float): Minimum allowed value
        max_value (float): Maximum allowed value
        value (float): Default value
        step (float): Step size for the input
        required (bool): Whether the field is required
        help (str): Help text for the input
    
    Returns:
        float: The input value
    """
    # Use more reasonable limits for number inputs
    DEFAULT_MAX = 1e9  # 1 billion
    DEFAULT_MIN = -1e9  # -1 billion
    
    # Set default value based on min_value if provided
    if value is None:
        value = min_value if min_value is not None else 0
    
    # Ensure value is within bounds
    if min_value is not None and value < min_value:
        value = min_value
    if max_value is not None and value > max_value:
        value = max_value
        
    # Use reasonable defaults for min/max if not provided
    if min_value is None:
        min_value = DEFAULT_MIN
    if max_value is None:
        max_value = DEFAULT_MAX
    
    # Create a container for the number input to ensure proper width
    container = st.container()
    with container:
        # Convert step to float to match other numeric types
        step_value = float(step) if step is not None else 1.0
        
        input_value = st.number_input(
            label,
            min_value=float(min_value),
            max_value=float(max_value),
            value=float(value),
            step=step_value,
            key=key,
            help=help,
            format="%g"  # Use general format to avoid scientific notation
        )
    
    messages = validate_numeric_input(
        input_value,
        min_val=min_value,
        max_val=max_value,
        required=required,
        label=label
    )
    
    for message, type in messages:
        create_validation_message(message, type)
    
    return input_value

def explain(label, tooltip):
    """
    Create a label with a tooltip icon.
    
    Args:
        label (str): The label text
        tooltip (str): The tooltip text
        
    Returns:
        str: HTML string with label and tooltip
    """
    return f'{label} <span title="{tooltip}">ℹ️</span>'

def create_metric_section(summary_dict, analysis_type="lease"):
    """
    Create a section of metrics in the UI.
    
    Args:
        summary_dict (dict): Dictionary containing summary metrics
        analysis_type (str): Type of analysis ('lease' or 'purchase')
    """
    if analysis_type == "lease":
        create_lease_metrics(summary_dict)
    else:
        create_purchase_metrics(summary_dict)

def create_lease_metrics(summary_dict):
    """Create lease-specific metrics."""
    left, right = st.columns([1, 1])
    
    with left:
        st.markdown(explain("**Total Cost**", "Total cost over the lease term."), unsafe_allow_html=True)
        total_cost_val = summary_dict.get('Total Cost', '$0')
        if isinstance(total_cost_val, str):
            st.metric("", total_cost_val)
        else:
            st.metric("", f"${total_cost_val:,.0f}")
        
        st.markdown(explain("**Avg Eff. Rent**", "Effective gross rent per SF per year, averaged across full years."), unsafe_allow_html=True)
        avg_eff_val = summary_dict.get('Avg Eff. Rent', '$0.00 /SF/yr')
        st.metric("", avg_eff_val if isinstance(avg_eff_val, str) else f"${avg_eff_val:,.2f} /SF/yr")
        
        st.markdown(explain("**Payback**", "Months to recoup total credits (TI, additional, abatement) via rent."), unsafe_allow_html=True)
        st.metric("", summary_dict.get('Payback', 'N/A'))
        
        st.markdown(explain("**Construction Cost**", "Total construction cost based on $/SF input."), unsafe_allow_html=True)
        const_val = summary_dict.get('Construction Cost', '$0')
        st.metric("", const_val if isinstance(const_val, str) else f"${const_val:,.0f}")
        
        st.markdown(explain("**Lease Type**", "Gross (Full Service) or NNN (Triple Net)"), unsafe_allow_html=True)
        st.metric("", summary_dict.get('Lease Type', 'N/A'))
    
    with right:
        npv_label = next((k for k in summary_dict if str(k).startswith("NPV")), "NPV")
        st.markdown(explain(f"**{npv_label}**", "Net present value of net cash flows using the given discount rate."), unsafe_allow_html=True)
        npv_val = summary_dict.get(npv_label, '$0')
        st.metric("", npv_val if isinstance(npv_val, str) else f"${npv_val:,.0f}")
        
        st.markdown(explain("**TI Allowance**", "Total tenant improvement allowance (TI $/SF × SF)."), unsafe_allow_html=True)
        ti_val = summary_dict.get('TI Allowance', '$0')
        st.metric("", ti_val if isinstance(ti_val, str) else f"${ti_val:,.0f}")
        
        st.markdown(explain("**Moving Exp**", "Moving cost calculated as $/SF × SF."), unsafe_allow_html=True)
        mv_val = summary_dict.get('Moving Exp', '$0')
        st.metric("", mv_val if isinstance(mv_val, str) else f"${mv_val:,.0f}")
        
        st.markdown(explain("**Additional Credit**", "Other landlord incentives such as cash allowances or early occupancy."), unsafe_allow_html=True)
        ac_val = summary_dict.get('Additional Credit', '$0')
        st.metric("", ac_val if isinstance(ac_val, str) else f"${ac_val:,.0f}")

def create_purchase_metrics(summary_dict):
    """Create purchase-specific metrics."""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Property Value", f"${summary_dict.get('Property Value', 0):,.0f}")
        st.metric("Down Payment", f"${summary_dict.get('Down Payment', 0):,.0f}")
        st.metric("Loan Amount", f"${summary_dict.get('Loan Amount', 0):,.0f}")
        st.metric("Monthly Payment", f"${summary_dict.get('Monthly Payment', 0):,.0f}")
    
    with col2:
        st.metric("Total Investment", f"${summary_dict.get('Total Investment', 0):,.0f}")
        st.metric("Final Property Value", f"${summary_dict.get('Final Property Value', 0):,.0f}")
        st.metric("Total Return", f"${summary_dict.get('Total Return', 0):,.0f}")
        st.metric("Cap Rate", f"{summary_dict.get('Cap Rate', 0):.2f}%")
    
    with col3:
        npv_label = next((k for k in summary_dict if k.startswith("NPV")), "NPV")
        st.metric("NPV", f"${summary_dict.get(npv_label, 0):,.0f}")
        st.metric("IRR", f"{summary_dict.get('IRR', 0):.2f}%")
        st.metric("ROI", f"{summary_dict.get('ROI', 0):.2f}%")
        st.metric("Cash-on-Cash", f"{summary_dict.get('Cash-on-Cash', 0):.2f}%") 
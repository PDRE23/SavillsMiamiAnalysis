"""
Responsive layout utilities for Streamlit UI.
"""
import streamlit as st
from typing import List, Optional, Union, Dict, Any

def create_header():
    """Create the application header with logo and creator credit."""
    st.markdown("""
        <div style="
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 1rem 0;
            margin-bottom: 2rem;
            border-bottom: 1px solid rgba(49, 51, 63, 0.2);
        ">
            <img src="savills_logo.png" style="height: 40px; width: auto;" alt="Savills Logo">
            <span style="
                color: #1B365D;
                font-family: 'Inter', sans-serif;
                font-size: 0.9rem;
                opacity: 0.8;
            ">Created by Peyton Dowd</span>
        </div>
    """, unsafe_allow_html=True)

def responsive_grid(
    items: List[Dict[str, Any]],
    columns: Dict[str, int] = {"mobile": 1, "tablet": 2, "desktop": 3}
):
    """
    Create a responsive grid layout.
    
    Args:
        items: List of items to display in grid
        columns: Dict specifying number of columns at each breakpoint
    """
    st.markdown(f"""
        <style>
        .responsive-grid {{
            display: grid;
            gap: 1rem;
            grid-template-columns: repeat({columns["mobile"]}, 1fr);
        }}
        @media (min-width: 640px) {{
            .responsive-grid {{
                grid-template-columns: repeat({columns["tablet"]}, 1fr);
            }}
        }}
        @media (min-width: 1024px) {{
            .responsive-grid {{
                grid-template-columns: repeat({columns["desktop"]}, 1fr);
            }}
        }}
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="responsive-grid">', unsafe_allow_html=True)
    for item in items:
        st.markdown(f"""
            <div style="
                background: white;
                border-radius: 0.5rem;
                padding: 1rem;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            ">
                <h3>{item.get('title', '')}</h3>
                <p>{item.get('content', '')}</p>
            </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

def responsive_columns(
    ratios: Optional[List[int]] = None,
    gap: str = "1rem",
    mobile_stack: bool = True
):
    """
    Create responsive columns that stack on mobile.
    
    Args:
        ratios: List of column width ratios (e.g., [2, 1] for 2/3 and 1/3)
        gap: Gap between columns
        mobile_stack: Whether to stack columns on mobile
    
    Returns:
        List of column containers
    """
    if not ratios:
        ratios = [1] * 2  # Default to two equal columns
    
    total = sum(ratios)
    widths = [f"{(r/total * 100):.1f}%" for r in ratios]
    
    st.markdown(f"""
        <style>
        .responsive-columns {{
            display: {f"grid; gap: {gap}" if mobile_stack else "flex"};
            {'grid-template-columns: 1fr;' if mobile_stack else ''}
        }}
        @media (min-width: 640px) {{
            .responsive-columns {{
                display: flex;
                gap: {gap};
            }}
        }}
        </style>
    """, unsafe_allow_html=True)
    
    cols = st.columns(ratios)
    return cols

def create_card(
    title: str,
    content: Union[str, Dict[str, Any]],
    icon: Optional[str] = None,
    footer: Optional[str] = None
):
    """
    Create a styled card component.
    
    Args:
        title: Card title
        content: Card content (string or dict of values)
        icon: Optional emoji icon
        footer: Optional footer text
    """
    st.markdown(f"""
        <div style="
            background: white;
            border-radius: 0.75rem;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            margin: 1rem 0;
        ">
            <div style="
                display: flex;
                align-items: center;
                gap: 0.5rem;
                margin-bottom: 1rem;
            ">
                {f'<span style="font-size: 1.5rem;">{icon}</span>' if icon else ''}
                <h3 style="
                    margin: 0;
                    color: #1B365D;
                    font-size: 1.2rem;
                    font-weight: 600;
                ">{title}</h3>
            </div>
            
            {'<p>' + content + '</p>' if isinstance(content, str) else ''.join(
                f'<div style="margin: 0.5rem 0;"><strong>{k}:</strong> {v}</div>'
                for k, v in content.items()
            )}
            
            {f'<div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #edf2f7; color: #718096; font-size: 0.9rem;">{footer}</div>' if footer else ''}
        </div>
    """, unsafe_allow_html=True)

def mobile_friendly_table(
    data: Dict[str, Any],
    key_col: str = "Metric",
    value_col: str = "Value"
):
    """
    Create a mobile-friendly table that stacks on small screens.
    
    Args:
        data: Dictionary of data to display
        key_col: Label for the key column
        value_col: Label for the value column
    """
    st.markdown(f"""
        <style>
        .mobile-table {{
            width: 100%;
            border-collapse: collapse;
        }}
        .mobile-table th {{
            background: #f8fafc;
            padding: 0.75rem;
            text-align: left;
            color: #1B365D;
            font-weight: 600;
        }}
        .mobile-table td {{
            padding: 0.75rem;
            border-bottom: 1px solid #edf2f7;
        }}
        @media (max-width: 640px) {{
            .mobile-table thead {{
                display: none;
            }}
            .mobile-table tr {{
                display: block;
                margin-bottom: 1rem;
                border: 1px solid #edf2f7;
                border-radius: 0.5rem;
                overflow: hidden;
            }}
            .mobile-table td {{
                display: block;
                text-align: right;
                padding-left: 50%;
                position: relative;
                border-bottom: 1px solid #edf2f7;
            }}
            .mobile-table td:before {{
                content: attr(data-label);
                position: absolute;
                left: 0.75rem;
                width: 45%;
                text-align: left;
                color: #1B365D;
                font-weight: 600;
            }}
        }}
        </style>
        
        <table class="mobile-table">
            <thead>
                <tr>
                    <th>{key_col}</th>
                    <th>{value_col}</th>
                </tr>
            </thead>
            <tbody>
                {''.join(
                    f'<tr><td data-label="{key_col}">{k}</td><td data-label="{value_col}">{v}</td></tr>'
                    for k, v in data.items()
                )}
            </tbody>
        </table>
    """, unsafe_allow_html=True)

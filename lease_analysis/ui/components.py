import streamlit as st
from typing import Any, Dict, Optional
from ..utils.performance import measure_time
from ..utils.error_handling import handle_errors

class UIComponent:
    """Base class for reusable UI components"""
    
    @staticmethod
    @measure_time
    @handle_errors(show_error_ui=True)
    def metric_card(
        title: str,
        value: Any,
        delta: Optional[float] = None,
        help_text: Optional[str] = None
    ):
        """Display a metric with optional delta and help text"""
        col1, col2 = st.columns([3, 1])
        with col1:
            st.metric(
                label=title,
                value=value,
                delta=delta if delta is not None else None
            )
        if help_text:
            with col2:
                st.info(help_text)

    @staticmethod
    @measure_time
    @handle_errors(show_error_ui=True)
    def info_card(
        title: str,
        content: str,
        icon: str = "ℹ️"
    ):
        """Display an information card"""
        st.markdown(f"""
        <div style="
            padding: 1rem;
            border-radius: 0.5rem;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
        ">
            <h4>{icon} {title}</h4>
            <p>{content}</p>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    @measure_time
    @handle_errors(show_error_ui=True)
    def data_table(
        data: Dict[str, Any],
        key: Optional[str] = None
    ):
        """Display a formatted data table"""
        if not data:
            st.warning("No data available")
            return
        
        st.dataframe(
            data,
            key=key,
            use_container_width=True
        )

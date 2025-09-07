import logging
from functools import wraps
import traceback
import streamlit as st
from typing import Optional, Callable, Any

class AppError(Exception):
    """Base exception class for application errors"""
    def __init__(self, message: str, details: Optional[str] = None):
        self.message = message
        self.details = details
        super().__init__(message)

def handle_errors(show_error_ui: bool = True):
    """Decorator for error handling
    
    Args:
        show_error_ui: Whether to show error in Streamlit UI
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except AppError as e:
                error_msg = f"Error in {func.__name__}: {e.message}"
                logging.error(error_msg)
                if e.details:
                    logging.error(f"Details: {e.details}")
                if show_error_ui:
                    st.error(error_msg)
                return None
            except Exception as e:
                error_msg = f"Unexpected error in {func.__name__}: {str(e)}"
                logging.error(error_msg)
                logging.error(f"Traceback: {traceback.format_exc()}")
                if show_error_ui:
                    st.error(error_msg)
                return None
        return wrapper
    return decorator

def validate_input(value: Any, validator: Callable[[Any], bool], error_message: str):
    """Validate input values
    
    Args:
        value: Value to validate
        validator: Function that returns True if value is valid
        error_message: Message to show if validation fails
    """
    if not validator(value):
        raise AppError(error_message)

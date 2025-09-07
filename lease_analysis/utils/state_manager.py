from dataclasses import dataclass
from typing import Dict, Any
import streamlit as st

@dataclass
class AppState:
    """Centralized state management for the application"""
    def __init__(self):
        if 'app_state' not in st.session_state:
            st.session_state.app_state = {
                'current_analysis': None,
                'cached_calculations': {},
                'user_preferences': {},
                'performance_metrics': {}
            }
        self.state = st.session_state.app_state

    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from the state"""
        return self.state.get(key, default)

    def set(self, key: str, value: Any):
        """Set a value in the state"""
        self.state[key] = value

    def update(self, data: Dict[str, Any]):
        """Update multiple values in the state"""
        self.state.update(data)

    def clear(self, key: str = None):
        """Clear specific key or entire state"""
        if key:
            self.state.pop(key, None)
        else:
            st.session_state.app_state = {}

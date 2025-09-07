"""Tests for UI components and layout."""
import pytest
from datetime import date
import streamlit as st
from lease_analysis.utils.tooltips import get_tooltip, explain_with_tooltip
from lease_analysis.utils.layout import (
    create_header,
    responsive_grid,
    responsive_columns,
    create_card,
    mobile_friendly_table
)

def test_tooltips():
    """Test tooltip functionality."""
    # Test existing tooltip
    assert "Net Present Value" in get_tooltip("npv")
    assert "reduces Net Cash Flow" in get_tooltip("free_rent")
    
    # Test missing tooltip
    assert get_tooltip("nonexistent") == ""
    
    # Test tooltip in label
    label = explain_with_tooltip("NPV", "npv")
    assert "NPV" in label
    assert "title=" in label
    assert "ℹ️" in label
    
    # Test label without tooltip
    label = explain_with_tooltip("Test", "nonexistent")
    assert label == "Test"

def test_responsive_grid():
    """Test responsive grid layout."""
    items = [
        {"title": "Test 1", "content": "Content 1"},
        {"title": "Test 2", "content": "Content 2"}
    ]
    
    # Test default columns
    responsive_grid(items)
    
    # Test custom columns
    columns = {"mobile": 1, "tablet": 3, "desktop": 4}
    responsive_grid(items, columns)

def test_responsive_columns():
    """Test responsive columns layout."""
    # Test default equal columns
    cols = responsive_columns()
    assert len(cols) == 2
    
    # Test custom ratios
    cols = responsive_columns([2, 1])
    assert len(cols) == 2
    
    # Test mobile stacking
    cols = responsive_columns(mobile_stack=True)
    assert len(cols) == 2

def test_create_card():
    """Test card component."""
    # Test basic card
    create_card("Test Card", "Test content")
    
    # Test card with icon
    create_card("Test Card", "Content", icon="📊")
    
    # Test card with footer
    create_card("Test Card", "Content", footer="Footer text")
    
    # Test card with dict content
    content = {"Key 1": "Value 1", "Key 2": "Value 2"}
    create_card("Test Card", content)

def test_mobile_friendly_table():
    """Test mobile-friendly table component."""
    data = {
        "Metric 1": "Value 1",
        "Metric 2": "Value 2"
    }
    
    # Test default columns
    mobile_friendly_table(data)
    
    # Test custom columns
    mobile_friendly_table(data, "Custom Key", "Custom Value")

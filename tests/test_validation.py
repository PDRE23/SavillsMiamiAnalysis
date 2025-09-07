"""Tests for input validation module."""
import pytest
from datetime import date, timedelta
from pathlib import Path
from lease_analysis.utils.validation import (
    validate_required_fields,
    validate_numeric_range,
    validate_date_range,
    validate_lease_inputs,
    validate_export_path
)

def test_required_fields():
    """Test validation of required fields."""
    data = {
        "name": "Test",
        "value": 100,
        "empty_str": "",
        "empty_list": []
    }
    
    # Test missing fields
    errors = validate_required_fields(data, ["name", "missing"])
    assert len(errors) == 1
    assert "missing is required" in errors[0]
    
    # Test empty string
    errors = validate_required_fields(data, ["empty_str"])
    assert len(errors) == 1
    assert "empty_str cannot be empty" in errors[0]
    
    # Test empty list
    errors = validate_required_fields(data, ["empty_list"])
    assert len(errors) == 1
    assert "empty_list cannot be empty" in errors[0]
    
    # Test valid fields
    errors = validate_required_fields(data, ["name", "value"])
    assert len(errors) == 0

def test_numeric_range():
    """Test numeric range validation."""
    # Test required field
    errors = validate_numeric_range(None, "Field", required=True)
    assert len(errors) == 1
    assert "Field is required" in errors[0]
    
    # Test non-zero requirement
    errors = validate_numeric_range(0, "Field", required=True, allow_zero=False)
    assert len(errors) == 1
    assert "must be non-zero" in errors[0]
    
    # Test min value
    errors = validate_numeric_range(5, "Field", min_value=10)
    assert len(errors) == 1
    assert "must be at least 10" in errors[0]
    
    # Test max value
    errors = validate_numeric_range(15, "Field", max_value=10)
    assert len(errors) == 1
    assert "must be no more than 10" in errors[0]
    
    # Test invalid number
    errors = validate_numeric_range("not a number", "Field")
    assert len(errors) == 1
    assert "must be a valid number" in errors[0]
    
    # Test valid number
    errors = validate_numeric_range(5, "Field", min_value=0, max_value=10)
    assert len(errors) == 0

def test_date_range():
    """Test date range validation."""
    today = date.today()
    yesterday = today - timedelta(days=1)
    tomorrow = today + timedelta(days=1)
    
    # Test required field
    errors = validate_date_range(None, "Date", required=True)
    assert len(errors) == 1
    assert "Date is required" in errors[0]
    
    # Test min date
    errors = validate_date_range(yesterday, "Date", min_date=today)
    assert len(errors) == 1
    assert "must be on or after" in errors[0]
    
    # Test max date
    errors = validate_date_range(tomorrow, "Date", max_date=today)
    assert len(errors) == 1
    assert "must be on or before" in errors[0]
    
    # Test valid date
    errors = validate_date_range(today, "Date", min_date=yesterday, max_date=tomorrow)
    assert len(errors) == 0

def test_lease_inputs():
    """Test validation of lease inputs."""
    valid_data = {
        "name": "Test Lease",
        "term_mos": 60,
        "start_date": date.today(),
        "sqft": 10000,
        "base": 45.00,
        "lease_type": "Full Service (Gross)",
        "opex": 15.00,
        "opexinc": 3.0,
        "park_cost": 150.00,
        "park_spaces": 40,
        "ti": 50.00,
        "move_exp": 2.00,
        "disc": 6.0
    }
    
    # Test valid data
    errors = validate_lease_inputs(valid_data)
    assert len(errors) == 0
    
    # Test missing required field
    invalid_data = valid_data.copy()
    del invalid_data["name"]
    errors = validate_lease_inputs(invalid_data)
    assert len(errors) == 1
    assert "name is required" in errors[0]
    
    # Test invalid lease type
    invalid_data = valid_data.copy()
    invalid_data["lease_type"] = "Invalid"
    errors = validate_lease_inputs(invalid_data)
    assert len(errors) == 1
    assert "Lease type must be one of" in errors[0]
    
    # Test invalid numeric ranges
    invalid_data = valid_data.copy()
    invalid_data["term_mos"] = 0
    invalid_data["sqft"] = -1
    invalid_data["base"] = 2000
    errors = validate_lease_inputs(invalid_data)
    assert len(errors) == 4  # Two errors for term_mos (non-zero and min value), one each for sqft and base

def test_export_path():
    """Test export path validation."""
    # Test invalid file type
    path, errors = validate_export_path("test.doc", "excel")
    assert len(errors) == 1
    assert ".xlsx or .xls" in errors[0]
    
    # Test valid Excel path
    path, errors = validate_export_path("test.xlsx", "excel")
    assert len(errors) == 0
    assert isinstance(path, Path)
    assert path.suffix == ".xlsx"
    
    # Test valid PDF path
    path, errors = validate_export_path("test.pdf", "pdf")
    assert len(errors) == 0
    assert isinstance(path, Path)
    assert path.suffix == ".pdf"
    
    # Test path sanitization
    path, errors = validate_export_path("test:file*.pdf", "pdf")
    assert len(errors) == 0
    assert ":" not in str(path)
    assert "*" not in str(path)

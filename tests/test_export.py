"""Tests for export functionality."""
import pytest
from datetime import date
import pandas as pd
import numpy as np
import os
from pathlib import Path
import tempfile
from lease_analysis.utils.export import (
    format_currency,
    format_percent,
    create_excel_report,
    create_pdf_report
)

def test_format_currency():
    """Test currency formatting."""
    assert format_currency(1234.5678) == "$1,234.57"
    assert format_currency(0) == "$0.00"
    assert format_currency(-1234.56) == "$-1,234.56"

def test_format_percent():
    """Test percentage formatting."""
    assert format_percent(12.3456) == "12.35%"
    assert format_percent(0) == "0.00%"
    assert format_percent(-12.34) == "-12.34%"

@pytest.fixture
def sample_scenario():
    """Create a sample scenario for testing."""
    params = {
        "name": "Test Scenario",
        "term_mos": 60,
        "start_date": date(2025, 1, 1),
        "sqft": 10000,
        "lease_type": "Full Service (Gross)",
        "base": 45.00
    }
    
    summary = {
        "Option": "Test Scenario",
        "Term (mos)": 60,
        "RSF": "10,000",
        "Total Cost": "$2,700,000",
        "NPV (6.00%)": "$2,500,000"
    }
    
    cash_flow = pd.DataFrame({
        "Year": range(1, 6),
        "Base Cost": [450000] * 5,
        "Opex Cost": [50000] * 5,
        "Net CF": [-500000] * 5
    })
    
    return params, summary, cash_flow

def test_excel_report_single(sample_scenario, tmp_path):
    """Test Excel report generation for a single scenario."""
    output_path = tmp_path / "test.xlsx"
    result = create_excel_report([sample_scenario], str(output_path))
    
    assert result == str(output_path)
    assert output_path.exists()
    
    # Verify Excel contents
    df = pd.read_excel(output_path, sheet_name=None)
    assert "Scenario 1" in df
    assert not "Comparison" in df  # No comparison sheet for single scenario

def test_excel_report_multiple(sample_scenario, tmp_path):
    """Test Excel report generation for multiple scenarios."""
    # Create a second scenario by modifying the first
    scenario2 = list(sample_scenario)
    scenario2[0] = dict(scenario2[0], name="Test Scenario 2")
    scenario2[1] = dict(scenario2[1], Option="Test Scenario 2")
    
    output_path = tmp_path / "test.xlsx"
    result = create_excel_report([sample_scenario, scenario2], str(output_path))
    
    assert result == str(output_path)
    assert output_path.exists()
    
    # Verify Excel contents
    df = pd.read_excel(output_path, sheet_name=None)
    assert "Comparison" in df
    assert "Scenario 1" in df
    assert "Scenario 2" in df

def test_excel_report_formatting(sample_scenario, tmp_path):
    """Test Excel report number formatting."""
    output_path = tmp_path / "test.xlsx"
    result = create_excel_report([sample_scenario], str(output_path))
    
    # Verify the file was created
    assert os.path.exists(result)
    assert os.path.getsize(result) > 0
    
    # Basic content verification
    df = pd.read_excel(result, sheet_name="Scenario 1", skiprows=12)  # Skip header rows and column names
    assert not df.empty
    assert "Base Cost" in df.columns
    
    # Verify numeric columns contain numbers
    numeric_cols = ["Base Cost", "Opex Cost", "Net CF"]
    for col in numeric_cols:
        assert df[col].dtype in [np.int64, np.float64], f"Column {col} should be numeric"
        assert df[col].notnull().any(), f"Column {col} should not be empty"
        # Verify values match expected
        assert (df[col] != 0).any(), f"Column {col} should have non-zero values"

def test_pdf_report_single(sample_scenario, tmp_path):
    """Test PDF report generation for a single scenario."""
    output_path = tmp_path / "test.pdf"
    result = create_pdf_report([sample_scenario], str(output_path))
    
    assert result == str(output_path)
    assert output_path.exists()
    assert output_path.stat().st_size > 0

def test_pdf_report_multiple(sample_scenario, tmp_path):
    """Test PDF report generation for multiple scenarios."""
    # Create a second scenario
    scenario2 = list(sample_scenario)
    scenario2[0] = dict(scenario2[0], name="Test Scenario 2")
    scenario2[1] = dict(scenario2[1], Option="Test Scenario 2")
    
    output_path = tmp_path / "test.pdf"
    result = create_pdf_report([sample_scenario, scenario2], str(output_path))
    
    assert result == str(output_path)
    assert output_path.exists()
    assert output_path.stat().st_size > 0

def test_invalid_paths():
    """Test handling of invalid export paths."""
    with pytest.raises(ValueError) as exc:
        create_excel_report([], "invalid/path/test.doc")
    assert "File must have extension: .xlsx or .xls" in str(exc.value)
    
    with pytest.raises(ValueError) as exc:
        create_pdf_report([], "invalid/path/test.txt")
    assert "File must have extension: .pdf" in str(exc.value)

import pytest
from datetime import date
from lease_analysis.utils.lease_calculator import analyze_lease
import os
import pandas as pd

# Test fixtures representing different lease scenarios
@pytest.fixture
def fs_base_year_fixture():
    """Full Service lease with Base Year OPEX"""
    return {
        "name": "FS Base Year Test",
        "term_mos": 60,
        "start_date": date(2025, 7, 1),  # Mid-year start
        "sqft": 10000,
        "base": 45.00,  # Base rent per SF/year
        "lease_type": "Full Service (Gross)",
        "opex_base": 15.00,  # Base year OPEX
        "opex": 15.00,
        "opexinc": 3.0,  # 3% annual OPEX increase
        "park_cost": 150.00,  # Per space per month
        "park_spaces": 40,
        "free": 2,  # 2 months free rent
        "ti": 50.00,  # TI allowance per SF
        "add_cred": 0.00,
        "move_exp": 2.00,  # Moving expense per SF
        "construction": 0.00,
        "disc": 6.0,  # 6% discount rate
        "inc": 3.0,  # 3% annual rent increase
        "rent_incs": None,
        "custom_abate": False,
        "abates": None
    }

@pytest.fixture
def nnn_step_rent_fixture():
    """Triple Net lease with custom step rents"""
    return {
        "name": "NNN Step Rent Test",
        "term_mos": 48,
        "start_date": date(2025, 1, 1),
        "sqft": 15000,
        "base": 30.00,
        "lease_type": "Triple Net (NNN)",
        "opex_base": None,
        "opex": 12.00,
        "opexinc": 3.0,
        "park_cost": 175.00,
        "park_spaces": 60,
        "free": 0,
        "ti": 40.00,
        "add_cred": 0.00,
        "move_exp": 2.00,
        "construction": 0.00,
        "disc": 6.0,
        "inc": None,  # Using custom increases instead
        "rent_incs": [0.0, 5.0, 3.0, 4.0],  # Custom annual increases
        "custom_abate": False,
        "abates": None
    }

@pytest.fixture
def heavy_free_rent_fixture():
    """Lease with significant free rent and TI to verify NCF excludes TI"""
    return {
        "name": "Heavy Incentives Test",
        "term_mos": 120,
        "start_date": date(2025, 1, 1),
        "sqft": 20000,
        "base": 50.00,
        "lease_type": "Full Service (Gross)",
        "opex_base": 16.00,
        "opex": 16.00,
        "opexinc": 3.0,
        "park_cost": 200.00,
        "park_spaces": 80,
        "free": 6,  # 6 months free rent
        "ti": 75.00,  # Heavy TI
        "add_cred": 5.00,  # Additional credit
        "move_exp": 3.00,
        "construction": 25.00,
        "disc": 5.0,
        "inc": 2.5,
        "rent_incs": None,
        "custom_abate": False,
        "abates": None
    }

def save_analysis_outputs(fixture_name, summary, cash_flow):
    """Save analysis outputs to baseline directory"""
    os.makedirs("baseline", exist_ok=True)
    
    # Save cash flow to Excel
    excel_path = f"baseline/{fixture_name}_cashflow.xlsx"
    with pd.ExcelWriter(excel_path) as writer:
        cash_flow.to_excel(writer, sheet_name="Cash Flow", index=False)
        pd.DataFrame([summary]).to_excel(writer, sheet_name="Summary", index=False)
    
    # Save summary metrics to CSV
    summary_path = f"baseline/{fixture_name}_summary.csv"
    pd.DataFrame([summary]).to_csv(summary_path, index=False)
    
    return excel_path, summary_path

def test_fs_base_year(fs_base_year_fixture, monkeypatch):
    """Test Full Service lease with Base Year OPEX"""
    # Mock date.today() to return a fixed date
    class MockDate:
        @classmethod
        def today(cls):
            return date(2025, 1, 1)
    monkeypatch.setattr("lease_analysis.utils.validation.date", MockDate)
    summary, cash_flow = analyze_lease(fs_base_year_fixture)
    save_analysis_outputs("fs_base_year", summary, cash_flow)
    
    # Verify business rules
    assert "TI Allowance" not in cash_flow.columns, "TI should not appear in cash flow"
    assert "Moving Exp" not in cash_flow.columns, "Moving expense should not appear in cash flow"
    assert summary["TI Allowance"].startswith("$"), "TI should appear in summary"
    assert summary["Moving Exp"].startswith("$"), "Moving expense should appear in summary"
    
    # Verify Base Year OPEX calculation
    first_year = cash_flow.iloc[0]
    assert first_year["Opex Cost"] == 0, "First year OPEX cost should be zero in FS lease"

def test_nnn_step_rent(nnn_step_rent_fixture, monkeypatch):
    """Test Triple Net lease with custom step rents"""
    # Mock date.today() to return a fixed date
    class MockDate:
        @classmethod
        def today(cls):
            return date(2025, 1, 1)
    monkeypatch.setattr("lease_analysis.utils.validation.date", MockDate)
    summary, cash_flow = analyze_lease(nnn_step_rent_fixture)
    save_analysis_outputs("nnn_step_rent", summary, cash_flow)
    
    # Verify business rules
    assert all(cash_flow["Opex Cost"] > 0), "NNN lease should have OPEX costs"
    
    # Verify step rent schedule
    base_costs = cash_flow["Base Cost"].values
    for i in range(1, len(base_costs)):
            expected_increase = nnn_step_rent_fixture["rent_incs"][i]
            actual_increase = (base_costs[i] / base_costs[i-1] - 1) * 100
            assert abs(actual_increase - expected_increase) < 0.1, f"Step rent increase mismatch in year {i} (expected {expected_increase}%, got {actual_increase}%)"

def test_heavy_free_rent(heavy_free_rent_fixture, monkeypatch):
    """Test lease with significant free rent and TI"""
    # Mock date.today() to return a fixed date
    class MockDate:
        @classmethod
        def today(cls):
            return date(2025, 1, 1)
    monkeypatch.setattr("lease_analysis.utils.validation.date", MockDate)
    summary, cash_flow = analyze_lease(heavy_free_rent_fixture)
    save_analysis_outputs("heavy_free_rent", summary, cash_flow)
    
    # Verify business rules
    assert "Rent Abatement" in cash_flow.columns, "Free rent should appear in cash flow"
    first_year = cash_flow.iloc[0]
    expected_abatement = -(heavy_free_rent_fixture["base"] * heavy_free_rent_fixture["sqft"] * 
                          (heavy_free_rent_fixture["free"] / 12))
    assert abs(first_year["Rent Abatement"] - expected_abatement) < 1, "Free rent calculation mismatch"
    
    # Verify TI and other incentives don't affect cash flow
    assert "TI Allowance" not in cash_flow.columns, "TI should not appear in cash flow"
    assert "Additional Credit" not in cash_flow.columns, "Additional credit should not appear in cash flow"

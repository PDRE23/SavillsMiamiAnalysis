# tests/test_analyze.py
from datetime import date
import pandas as pd
from lease_analysis.utils.lease_calculator import analyze_lease

def test_simple_lease(monkeypatch):
    """Test basic lease analysis calculations."""
    # Mock date.today() to return a fixed date
    class MockDate:
        @classmethod
        def today(cls):
            return date(2024, 1, 1)
    monkeypatch.setattr("lease_analysis.utils.validation.date", MockDate)
    
    params = {
        "name": "Test",
        "term_mos": 60,  # 5 years
        "start_date": date(2025, 1, 1),
        "sqft": 1000,
        "base": 10.0,
        "lease_type": "Triple Net (NNN)",
        "opex": 2.0,
        "opexinc": 0.0,
        "park_cost": 0.0,
        "park_spaces": 0,
        "free": 0,
        "ti": 0.0,
        "add_cred": 0.0,
        "move_exp": 0.0,
        "construction": 0.0,
        "disc": 0.0,
        "inc": 0.0,
        "rent_incs": None,
        "custom_abate": False,
        "abates": None
    }
    summary, cash_flow = analyze_lease(params)

    # Total cost = (base+opex)*sqft*term
    expected = (10 + 2) * 1000 * 5
    assert float(summary["Total Cost"].replace("$", "").replace(",", "")) == expected

    # Avg effective rent = total cost / (term*sqft)
    avg = expected / (5 * 1000)
    expected_rent = f"${avg:.2f} /SF/yr"
    assert summary["Avg Eff. Rent"] == expected_rent

    # Cash flow has correct number of rows (5 years)
    assert len(cash_flow) == 5

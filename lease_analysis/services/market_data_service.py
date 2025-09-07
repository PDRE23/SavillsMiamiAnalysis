import requests
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import json
import os

class MarketDataService:
    """Service for fetching and managing real estate market data"""
    
    def __init__(self):
        self.base_url = "https://api.example.com"  # Placeholder for real API
        self.cache_file = "market_data_cache.json"
        self.cache_duration = timedelta(hours=24)
        self.load_cache()
    
    def load_cache(self):
        """Load cached market data"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    self.cache = json.load(f)
            else:
                self.cache = {}
        except:
            self.cache = {}
    
    def save_cache(self):
        """Save market data to cache"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except:
            pass
    
    def get_cap_rates(self, market="Miami", property_type="office"):
        """Get capitalization rates for a market and property type"""
        cache_key = f"cap_rates_{market}_{property_type}"
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Simulated market data - in real implementation, this would fetch from API
        cap_rates = {
            "Miami": {
                "office": {
                    "class_a": 5.2,
                    "class_b": 6.1,
                    "class_c": 7.3
                },
                "retail": {
                    "neighborhood": 6.8,
                    "power_center": 6.2,
                    "mall": 5.5
                },
                "industrial": {
                    "warehouse": 6.5,
                    "flex": 6.8,
                    "manufacturing": 7.1
                },
                "multifamily": {
                    "luxury": 4.8,
                    "mid_market": 5.2,
                    "affordable": 5.8
                }
            }
        }
        
        rate = cap_rates.get(market, {}).get(property_type, {}).get("class_a", 6.0)
        self.cache[cache_key] = rate
        self.save_cache()
        
        return rate
    
    def get_vacancy_rates(self, market="Miami", property_type="office"):
        """Get vacancy rates for a market and property type"""
        cache_key = f"vacancy_{market}_{property_type}"
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Simulated vacancy data
        vacancy_rates = {
            "Miami": {
                "office": 12.5,
                "retail": 8.2,
                "industrial": 4.1,
                "multifamily": 5.8
            }
        }
        
        rate = vacancy_rates.get(market, {}).get(property_type, 8.0)
        self.cache[cache_key] = rate
        self.save_cache()
        
        return rate
    
    def get_interest_rates(self):
        """Get current interest rates"""
        try:
            # Fetch 10-year Treasury rate from Yahoo Finance
            treasury = yf.Ticker("^TNX")
            current_rate = treasury.info.get('regularMarketPrice', 4.2)
            return {
                "treasury_10yr": current_rate,
                "prime_rate": current_rate + 2.5,
                "commercial_real_estate": current_rate + 2.0
            }
        except:
            return {
                "treasury_10yr": 4.2,
                "prime_rate": 6.7,
                "commercial_real_estate": 6.2
            }
    
    def get_inflation_rate(self):
        """Get current inflation rate"""
        try:
            # Fetch CPI data
            cpi = yf.Ticker("CPIAUCSL")
            # This is a simplified calculation
            return 2.5  # Placeholder
        except:
            return 2.5
    
    def get_market_indicators(self, market="Miami"):
        """Get comprehensive market indicators"""
        return {
            "cap_rate": self.get_cap_rates(market, "office"),
            "vacancy_rate": self.get_vacancy_rates(market, "office"),
            "interest_rates": self.get_interest_rates(),
            "inflation_rate": self.get_inflation_rate(),
            "market_trend": "Stable",  # Placeholder
            "last_updated": datetime.now().strftime("%Y-%m-%d")
        }
    
    def get_comparable_sales(self, property_type="office", market="Miami", min_sqft=5000, max_sqft=50000):
        """Get comparable sales data"""
        # Simulated comparable sales data
        comps = [
            {
                "address": "123 Main St, Miami, FL",
                "sale_price": 2500000,
                "sqft": 15000,
                "price_per_sqft": 167,
                "cap_rate": 5.8,
                "sale_date": "2024-01-15",
                "property_type": "office"
            },
            {
                "address": "456 Business Ave, Miami, FL",
                "sale_price": 1800000,
                "sqft": 12000,
                "price_per_sqft": 150,
                "cap_rate": 6.2,
                "sale_date": "2024-02-20",
                "property_type": "office"
            },
            {
                "address": "789 Corporate Blvd, Miami, FL",
                "sale_price": 3200000,
                "sqft": 20000,
                "price_per_sqft": 160,
                "cap_rate": 5.5,
                "sale_date": "2024-03-10",
                "property_type": "office"
            }
        ]
        
        return pd.DataFrame(comps)
    
    def get_rent_comparables(self, property_type="office", market="Miami", min_sqft=5000, max_sqft=50000):
        """Get comparable rental data"""
        # Simulated rental data
        rentals = [
            {
                "address": "123 Main St, Miami, FL",
                "rent_per_sqft": 28.50,
                "sqft": 15000,
                "lease_type": "NNN",
                "lease_date": "2024-01-15",
                "property_type": "office"
            },
            {
                "address": "456 Business Ave, Miami, FL",
                "rent_per_sqft": 26.75,
                "sqft": 12000,
                "lease_type": "NNN",
                "lease_date": "2024-02-20",
                "property_type": "office"
            },
            {
                "address": "789 Corporate Blvd, Miami, FL",
                "rent_per_sqft": 30.25,
                "sqft": 20000,
                "lease_type": "NNN",
                "lease_date": "2024-03-10",
                "property_type": "office"
            }
        ]
        
        return pd.DataFrame(rentals) 
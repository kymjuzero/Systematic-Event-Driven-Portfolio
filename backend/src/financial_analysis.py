"""
Financial Analysis Module
Ported from the original Python codebase to provide API endpoints for the dashboard
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime
from dataclasses import dataclass
from analytical_utils import compound, load_factors
from data_utils import read_BBG, read_factor_data, read_factor_data_CAD

@dataclass
class AnalysisConfig:
    """Configuration for financial analysis"""
    base_currency: str = 'CAD'
    start_date: str = '2007-12-31'
    end_date: str = '2025-03-31'
    
class FinancialAnalyzer:
    """Main class for financial analysis operations"""
    
    def __init__(self, config: AnalysisConfig = None):
        self.config = config or AnalysisConfig()
        self.start_date = pd.to_datetime(self.config.start_date)
        self.end_date = pd.to_datetime(self.config.end_date)
        
        # Asset mapping dictionary
        self.asset_mapping_dict = {
            "SP500": "US Equity - Large Cap",
            "Russell2000": "US Equity - Small/Mid Cap",
            "EAFE Equity": "Non-US Equity - Developed",
            "Emerging Market Equity": "Non-US Equity - Emerging",
            "US Credit - Core": "US Corporate Bonds - Core",
            "US Credit - Long Duration": "US Corporate Bonds - Long Duration",
            "US Credit - High Yield": "US Corporate Bonds - High Yield",
            "non-US Debt - Developed": "Non-US Debt - Developed",
            "non-US Debt - EM": "Non-US Debt - Emerging",
            "US Cash": "US Treasuries (Cash Equivalents)",
            "US TIPS": "TIPS (Inflation-Protected)",
            "Commodities": "Commodities",
            "SP 15+ US TIPS": "TIPS (Inflation-Protected)",
            "iBoxx USD Treasuries": "US Corporate Bonds - Long Duration",
            "Bloomberg US TIPS": "TIPS (Inflation-Protected)",
            "Real Estate": "Real Estate",
            "Private Equity": "Private Equity",
            "Private Debt": "Private Debt",
            "Infrastructure": "Infrastructure",
            "Hedge Funds": "Hedge Funds",
            "US Treasuries 10Y": "US Treasuries - Long Duration",
            "Long Federal Bonds": "Long-term Liability"
        }
        
        # BAI Funds allocation weights
        self.bai_funds_allocation = {
            'US Equity - Large Cap': 0.28 * 0.6307,
            'Non-US Equity - Developed': 0.28 * 0.2680,
            'Non-US Equity - Emerging': 0.28 * 0.1013,
            'US Corporate Bonds - Core': 0,
            'US Treasuries - Long Duration': 0.26,
            'US Corporate Bonds - Long Duration': 0.10,
            'US Corporate Bonds - High Yield': 0,
            'Non-US Debt - Developed': 0,
            'Non-US Debt - Emerging': 0,
            'TIPS (Inflation-Protected)': 0.08,
            'Real Estate': 0.08,
            'Hedge Funds': 0.12,
            'Commodities': 0,
            'Infrastructure': 0.1,
            'Private Equity': 0.07,
            'Private Debt': 0.06,
            'Long-term Liability': -1
        }
        
        # Mock data for demonstration (in production, this would load from files)
        self.mock_data = self._generate_mock_data()
        
    def _generate_mock_data(self) -> Dict:
        """Generate mock data for demonstration purposes"""
        
        # Mock factor data
        factor_data = [
            {'name': 'Growth', 'value': 0.35, 'allocation': 35},
            {'name': 'Real Rates', 'value': 0.25, 'allocation': 25},
            {'name': 'Inflation', 'value': 0.20, 'allocation': 20},
            {'name': 'Credit', 'value': 0.20, 'allocation': 20}
        ]
        
        # Mock asset allocation
        asset_allocation = [
            {'name': 'US Equity - Large Cap', 'weight': 0.28, 'beta': 0.045, 'alpha': 0.015, 'total': 0.060},
            {'name': 'Non-US Equity - Developed', 'weight': 0.15, 'beta': 0.042, 'alpha': 0.018, 'total': 0.060},
            {'name': 'Non-US Equity - Emerging', 'weight': 0.08, 'beta': 0.048, 'alpha': 0.012, 'total': 0.060},
            {'name': 'US Treasuries - Long Duration', 'weight': 0.26, 'beta': 0.032, 'alpha': 0.004, 'total': 0.036},
            {'name': 'US Corporate Bonds - Long Duration', 'weight': 0.10, 'beta': 0.035, 'alpha': 0.006, 'total': 0.041},
            {'name': 'TIPS (Inflation-Protected)', 'weight': 0.08, 'beta': 0.030, 'alpha': 0.006, 'total': 0.036},
            {'name': 'Real Estate', 'weight': 0.08, 'beta': 0.040, 'alpha': 0.017, 'total': 0.057},
            {'name': 'Hedge Funds', 'weight': 0.12, 'beta': 0.025, 'alpha': 0.031, 'total': 0.056},
            {'name': 'Infrastructure', 'weight': 0.10, 'beta': 0.038, 'alpha': 0.019, 'total': 0.057},
            {'name': 'Private Equity', 'weight': 0.07, 'beta': 0.055, 'alpha': 0.017, 'total': 0.072},
            {'name': 'Private Debt', 'weight': 0.06, 'beta': 0.035, 'alpha': 0.015, 'total': 0.050}
        ]
        
        # Mock risk metrics
        risk_metrics = [
            {'metric': 'Portfolio Volatility', 'value': '12.5%', 'change': '+0.2%'},
            {'metric': 'Sharpe Ratio', 'value': '0.85', 'change': '+0.05'},
            {'metric': 'Max Drawdown', 'value': '-8.2%', 'change': '-0.3%'},
            {'metric': 'Beta to Market', 'value': '0.72', 'change': '+0.01'}
        ]
        
        # Mock performance data
        performance_data = [
            {'period': '2020', 'systematic': 0.045, 'idiosyncratic': 0.015, 'total': 0.060},
            {'period': '2021', 'systematic': 0.052, 'idiosyncratic': 0.018, 'total': 0.070},
            {'period': '2022', 'systematic': 0.038, 'idiosyncratic': 0.012, 'total': 0.050},
            {'period': '2023', 'systematic': 0.048, 'idiosyncratic': 0.017, 'total': 0.065},
            {'period': '2024', 'systematic': 0.045, 'idiosyncratic': 0.015, 'total': 0.060}
        ]
        
        return {
            'factor_data': factor_data,
            'asset_allocation': asset_allocation,
            'risk_metrics': risk_metrics,
            'performance_data': performance_data
        }
    
    def get_portfolio_overview(self) -> Dict:
        """Get portfolio overview data"""
        return {
            'total_value': '$247.2B',
            'expected_return': '6.2%',
            'risk_level': '12.5%',
            'sharpe_ratio': '0.85',
            'factor_allocation': self.mock_data['factor_data'],
            'asset_performance': self.mock_data['asset_allocation'][:6]
        }
    
    def get_factor_analysis(self, sensitivity_multiplier: float = 1.0) -> Dict:
        """Get factor analysis data with sensitivity adjustment"""
        factor_data = self.mock_data['factor_data'].copy()
        
        # Apply sensitivity multiplier
        for factor in factor_data:
            factor['adjusted_allocation'] = factor['allocation'] * sensitivity_multiplier
        
        return {
            'factor_loadings': self.mock_data['asset_allocation'][:8],
            'factor_sensitivity': factor_data,
            'factor_returns': self.mock_data['performance_data']
        }
    
    def get_asset_allocation(self) -> Dict:
        """Get asset allocation data"""
        return {
            'allocation_table': self.mock_data['asset_allocation'],
            'allocation_breakdown': self.mock_data['asset_allocation'][:8],
            'return_components': self.mock_data['asset_allocation'][:6]
        }
    
    def get_risk_metrics(self) -> Dict:
        """Get risk metrics data"""
        return {
            'risk_summary': self.mock_data['risk_metrics'],
            'risk_decomposition': self.mock_data['asset_allocation'][:8]
        }
    
    def get_performance_attribution(self) -> Dict:
        """Get performance attribution data"""
        return {
            'performance_breakdown': self.mock_data['performance_data'],
            'rolling_performance': self.mock_data['performance_data'],
            'performance_summary': {
                '5_year_average': '6.2%',
                'systematic_component': '4.6%',
                'alpha_component': '1.6%',
                'information_ratio': '0.42'
            }
        }
    
    def validate_uploaded_data(self, file_data: Dict) -> Dict:
        """Validate uploaded data files"""
        validation_results = {
            'date_range_validation': 'Pending',
            'column_structure': 'Pending',
            'data_completeness': 'Pending'
        }
        
        # In a real implementation, this would validate the actual uploaded files
        # For now, return mock validation results
        if file_data:
            validation_results = {
                'date_range_validation': 'Valid',
                'column_structure': 'Valid',
                'data_completeness': 'Valid'
            }
        
        return validation_results
    
    def process_uploaded_files(self, files: List[Dict]) -> Dict:
        """Process uploaded financial data files"""
        # In a real implementation, this would:
        # 1. Parse Excel/CSV files
        # 2. Validate data structure
        # 3. Run the financial analysis
        # 4. Return processed results
        
        processed_files = []
        for file_info in files:
            processed_files.append({
                'name': file_info['name'],
                'status': 'Processed',
                'records': 1000,  # Mock number of records
                'date_range': '2020-2024'
            })
        
        return {
            'processed_files': processed_files,
            'analysis_ready': True,
            'message': 'Files processed successfully'
        }
    
    def calculate_factor_loadings(self, asset_returns: pd.DataFrame = None) -> Dict:
        """Calculate factor loadings for assets"""
        # In a real implementation, this would use the actual factor loading calculation
        # from the original codebase
        
        # Mock factor loadings matrix
        assets = ['US Equity - Large Cap', 'Non-US Equity - Developed', 'Real Estate', 'Infrastructure']
        factors = ['Growth', 'Real Rates', 'Inflation', 'Credit']
        
        loadings = []
        for asset in assets:
            asset_loadings = {'asset': asset}
            for factor in factors:
                # Mock loading values
                asset_loadings[factor] = np.random.uniform(0.1, 0.8)
            loadings.append(asset_loadings)
        
        return {
            'factor_loadings_matrix': loadings,
            'factors': factors,
            'assets': assets
        }
    
    def apply_geltner_unsmoothing(self, returns: pd.Series) -> pd.Series:
        """Apply Geltner method for unsmoothing private asset returns"""
        rho = returns.autocorr(lag=1)
        unsmoothed = (returns - rho * returns.shift(1)) / (1 - rho)
        unsmoothed.iloc[0] = returns.iloc[0]
        return unsmoothed
    
    def calculate_portfolio_metrics(self) -> Dict:
        """Calculate comprehensive portfolio metrics"""
        return {
            'expected_returns': {
                'total_portfolio': 0.062,
                'systematic_component': 0.046,
                'idiosyncratic_component': 0.016
            },
            'risk_metrics': {
                'portfolio_volatility': 0.125,
                'sharpe_ratio': 0.85,
                'max_drawdown': -0.082,
                'beta_to_market': 0.72
            },
            'factor_exposures': {
                'growth': 0.35,
                'real_rates': 0.25,
                'inflation': 0.20,
                'credit': 0.20
            }
        }

# Global analyzer instance
analyzer = FinancialAnalyzer()


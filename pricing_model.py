import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple

class GasStoragePricingModel:
    """Optimized pricing model for natural gas storage contracts."""
    
    def __init__(self, price_data: pd.DataFrame):
        """Initialize with market price data."""
        self.price_data = self._prepare_price_data(price_data)
    
    def _prepare_price_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare and clean price data."""
        data = data.copy()
        data['Dates'] = pd.to_datetime(data['Dates'])
        data['Prices'] = pd.to_numeric(data['Prices'], errors='coerce')
        return data.set_index('Dates').sort_index()
    
    def get_price_for_date(self, target_date: datetime) -> float:
        """Get gas price for date, using nearest if exact match not found."""
        if target_date in self.price_data.index:
            return float(self.price_data.loc[target_date, 'Prices']) # type: ignore
        
        # Use pandas get_loc with nearest method for efficiency
        idx = self.price_data.index.get_indexer([target_date], method='nearest')[0]
        return float(self.price_data.iloc[idx]['Prices'])
    
    def calculate_storage_months(self, start_date: datetime, end_date: datetime) -> int:
        """Calculate storage months needed."""
        return max(1, (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month) + 1)
    
    def price_contract(self, 
                      injection_dates: List[datetime],
                      withdrawal_dates: List[datetime], 
                      injection_volumes: List[float],
                      withdrawal_volumes: List[float],
                      max_storage_volume: float,
                      storage_cost_per_month: float,
                      injection_cost_per_mmbtu: float = 0,
                      withdrawal_cost_per_mmbtu: float = 0,
                      transport_cost_per_transaction: float = 0) -> Tuple[float, Dict]:
        """Price the gas storage contract."""
        
        # Validate inputs
        total_injection = sum(injection_volumes)
        total_withdrawal = sum(withdrawal_volumes)
        
        if (len(injection_dates) != len(injection_volumes) or 
            len(withdrawal_dates) != len(withdrawal_volumes)):
            return 0, {"error": "Date/volume length mismatch"}
        
        if total_injection != total_withdrawal:
            return 0, {"error": "Volume imbalance"}
        
        if total_injection > max_storage_volume:
            return 0, {"error": "Exceeds storage capacity"}
        
        # Calculate costs using vectorized operations
        injection_prices = [self.get_price_for_date(date) for date in injection_dates]
        withdrawal_prices = [self.get_price_for_date(date) for date in withdrawal_dates]
        
        injection_costs = sum(v * p for v, p in zip(injection_volumes, injection_prices))
        withdrawal_revenues = sum(v * p for v, p in zip(withdrawal_volumes, withdrawal_prices))
        
        injection_fees = total_injection * injection_cost_per_mmbtu
        withdrawal_fees = total_withdrawal * withdrawal_cost_per_mmbtu
        transport_costs = (len(injection_dates) + len(withdrawal_dates)) * transport_cost_per_transaction
        
        storage_months = 0
        storage_costs = 0
        if injection_dates and withdrawal_dates:
            all_dates = injection_dates + withdrawal_dates
            storage_months = self.calculate_storage_months(min(all_dates), max(all_dates))
            storage_costs = storage_months * storage_cost_per_month
        
        contract_value = (withdrawal_revenues - injection_costs - storage_costs - 
                         injection_fees - withdrawal_fees - transport_costs)
        
        return contract_value, {
            'injection_costs': injection_costs,
            'withdrawal_revenues': withdrawal_revenues,
            'storage_costs': storage_costs,
            'injection_fees': injection_fees,
            'withdrawal_fees': withdrawal_fees,
            'transport_costs': transport_costs,
            'net_contract_value': contract_value,
            'total_volume_injected': total_injection,
            'total_volume_withdrawn': total_withdrawal,
            'storage_months': storage_months,
            'profit_margin_per_mmbtu': contract_value / total_injection if total_injection > 0 else 0
        }

def test_pricing_model():
    """Test the pricing model with sample scenarios."""
    
    # Sample price data with seasonal pattern
    price_data = pd.DataFrame({
        'Dates': ['2024-01-01', '2024-02-01', '2024-03-01', '2024-04-01',
                  '2024-05-01', '2024-06-01', '2024-07-01', '2024-08-01',
                  '2024-09-01', '2024-10-01', '2024-11-01', '2024-12-01'],
        'Prices': [3.8, 3.5, 3.2, 2.9, 2.6, 2.3, 2.1, 2.2, 2.5, 2.8, 3.2, 3.7]
    })
    
    model = GasStoragePricingModel(price_data)
    
    scenarios = [
        {
            'name': 'Summer-to-Winter Arbitrage',
            'params': {
                'injection_dates': [datetime(2024, 6, 1), datetime(2024, 7, 1)],
                'withdrawal_dates': [datetime(2024, 12, 1)],
                'injection_volumes': [500000, 500000],
                'withdrawal_volumes': [1000000],
                'max_storage_volume': 1500000,
                'storage_cost_per_month': 100000,
                'injection_cost_per_mmbtu': 0.01,
                'withdrawal_cost_per_mmbtu': 0.01,
                'transport_cost_per_transaction': 50000
            }
        },
        {
            'name': 'Multiple Transactions',
            'params': {
                'injection_dates': [datetime(2024, 5, 1), datetime(2024, 6, 1), datetime(2024, 7, 1)],
                'withdrawal_dates': [datetime(2024, 11, 1), datetime(2024, 12, 1)],
                'injection_volumes': [300000, 350000, 350000],
                'withdrawal_volumes': [500000, 500000],
                'max_storage_volume': 1500000,
                'storage_cost_per_month': 100000,
                'injection_cost_per_mmbtu': 0.01,
                'withdrawal_cost_per_mmbtu': 0.01,
                'transport_cost_per_transaction': 50000
            }
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n=== SCENARIO {i}: {scenario['name']} ===")
        contract_value, breakdown = model.price_contract(**scenario['params'])
        print(f"Contract Value: ${contract_value:,.2f}")
        if i == 1:
            for key, value in breakdown.items():
                if isinstance(value, (int, float)):
                    print(f"  {key.replace('_', ' ').title()}: ${value:,.2f}")
        else:
            print(f"Profit per MMBtu: ${breakdown['profit_margin_per_mmbtu']:.3f}")

def simple_gas_storage_pricer(injection_price: float, withdrawal_price: float, 
                            volume: float, storage_months: int, monthly_storage_cost: float) -> Dict:
    """Simplified version for quick calculations."""
    revenue = volume * withdrawal_price
    cost = volume * injection_price
    storage_cost = storage_months * monthly_storage_cost
    net_value = revenue - cost - storage_cost
    
    return {
        'net_value': net_value,
        'revenue': revenue,
        'purchase_cost': cost,
        'storage_cost': storage_cost,
        'margin_per_mmbtu': net_value / volume if volume > 0 else 0
    }

if __name__ == "__main__":
    print("Testing Gas Storage Pricing Model")
    print("=" * 40)
    
    test_pricing_model()
    
    print("\n=== QUICK TEST (Simple Function) ===")
    injection_price = float(input("Enter injection price ($/MMBtu): "))
    withdrawal_price = float(input("Enter withdrawal price ($/MMBtu): "))
    volume = float(input("Enter volume (MMBtu): "))
    storage_months = int(input("Enter storage months: "))
    monthly_storage_cost = float(input("Enter monthly storage cost ($): "))
    
    result = simple_gas_storage_pricer(injection_price, withdrawal_price, volume, storage_months, monthly_storage_cost)
    
    for key, value in result.items():
        print(f"  {key.replace('_', ' ').title()}: ${value:,.2f}")

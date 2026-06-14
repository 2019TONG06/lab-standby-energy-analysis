import pandas as pd

def simulate_governance_modes(df: pd.DataFrame) -> dict:
    """
    Compare governance scenarios under different coverage ratios.

    Supports conservative, balanced, and full-coverage modes. Output includes
    saved energy, saved cost, carbon reduction, investment cost, and payback.
    """
    if df.empty or 'governance_priority_rank' not in df.columns:
        return {}

    total_devices = len(df)
    
    def execute_simulate(threshold_ratio: float):
        # Select target devices by priority rank.
        threshold_rank = max(1, int(total_devices * threshold_ratio))
        target_df = df[df['governance_priority_rank'] <= threshold_rank]
        
        saved_kwh = target_df['potential_saving_kwh'].sum() if not target_df.empty else 0
        saved_money = target_df['potential_saving_cost'].sum() if not target_df.empty else 0
        reduced_kg = target_df['potential_reduction_kg'].sum() if not target_df.empty else 0
        invest_cost = target_df['estimated_retrofit_cost'].sum() if not target_df.empty else 0
        
        # 回本周期（月）= 实施总成本 / 月均节省电费
        roi_months = (invest_cost / (saved_money / 12.0)) if saved_money > 0 else 0.0
        
        return {
            'cover_ratio': threshold_ratio,
            'devices_touched': len(target_df),
            'saved_kwh': saved_kwh,
            'saved_money': saved_money,
            'reduction_kg': reduced_kg,
            'invest_cost': invest_cost,
            'roi_months': roi_months
        }

    return {
        '保守模式 (治理Top20%)': execute_simulate(0.20),
        '平衡模式 (治理Top50%)': execute_simulate(0.50),
        '激进模式 (治理Top100%)': execute_simulate(1.00)
    }

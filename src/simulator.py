import pandas as pd

def simulate_governance_modes(df: pd.DataFrame) -> dict:
    """
    系统推演沙盘：映射决策执行的三重容光刻度。
    支持保守/平衡/激进三种治理模式
    输出字典涵盖：节电量、电费、碳减排、治理成本、回本周期 等核算级数值。
    """
    if df.empty or 'governance_priority_rank' not in df.columns:
        return {}

    total_devices = len(df)
    
    def execute_simulate(threshold_ratio: float):
        # 依照推演圈定的名次截面划定实际投身范围
        threshold_rank = max(1, int(total_devices * threshold_ratio))
        target_df = df[df['governance_priority_rank'] <= threshold_rank]
        
        saved_kwh = target_df['potential_saving_kwh'].sum() if not target_df.empty else 0
        saved_money = target_df['potential_saving_cost'].sum() if not target_df.empty else 0
        reduced_kg = target_df['potential_reduction_kg'].sum() if not target_df.empty else 0
        invest_cost = target_df['estimated_retrofit_cost'].sum() if not target_df.empty else 0
        
        # 回本周期 (月数) = 实施总成本 / 每个月省下来的真金白银电费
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

    # 返回名称需完全兼容量化结果表页与 Narrative 分析机模板
    return {
        '保守模式 (治理Top20%)': execute_simulate(0.20),
        '平衡模式 (治理Top50%)': execute_simulate(0.50),
        '激进模式 (治理Top100%)': execute_simulate(1.00)
    }

import pytest
import pandas as pd
from src.calculator import calculate_energy_metrics

def test_calculate_energy_metrics():
    # 构造测试数据
    data = {
        'device_name': ['Test PC'],
        'quantity': [10],
        'rated_power_w': [300],
        'standby_power_w': [10],
        'daily_use_hours': [8],
        'weekly_use_days': [5],
        'night_standby': ['Yes'],
        'age_years': [3]
    }
    df = pd.DataFrame(data)
    
    result_df = calculate_energy_metrics(df)
    
    assert 'annual_total_energy_kwh' in result_df.columns
    # 验证单日运行耗电计算 (300 * 10 * 8 / 1000 = 24.0)
    assert result_df['daily_active_energy_kwh'].iloc[0] == 24.0
    # 待机小时数 = 24 - 8 = 16
    assert result_df['daily_standby_hours'].iloc[0] == 16
    # 单日待机耗能 = 10 * 10 * 16 / 1000 = 1.6
    assert result_df['daily_standby_energy_kwh'].iloc[0] == 1.6

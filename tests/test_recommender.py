import pytest
import pandas as pd
from src.recommender import generate_recommendations

def test_generate_recommendations():
    data = {
        'device_name': ['Test PC', 'Test Device 2'],
        'night_standby': ['Yes', 'No'],
        'age_years': [6, 2],
        'standby_energy_ratio': [0.5, 0.1],
        'daily_use_hours': [8, 12],
        'auto_shutdown_supported': ['No', 'Yes'],
        'standby_power_w': [20, 2],
        'annual_standby_energy_kwh': [100, 10],
        'weekly_use_days': [5, 7]
    }
    df = pd.DataFrame(data)
    result_df = generate_recommendations(df)
    
    assert 'recommendation' in result_df.columns
    assert 'priority_level' in result_df.columns
    assert 'potential_saving_kwh' in result_df.columns
    
    # 第一个设备是老旧设备待机率高，推荐更换
    assert result_df['priority_level'].iloc[0] in ['高', '中', '低']
    assert "建议夜间强制断电" in result_df['recommendation'].iloc[0] or "报废更新" in result_df['recommendation'].iloc[0]

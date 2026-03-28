import pandas as pd
from src.config import ELECTRICITY_PRICE, CARBON_FACTOR, WEEKS_PER_YEAR

def calculate_energy_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    计算设备的各类能耗指标。增加空值检测与防崩溃处理。
    """
    if df.empty:
        return df

    # 复制数据以免修改原始数据
    df_calc = df.copy()

    # 安全地将空值转为0
    cols_to_fill = ['rated_power_w', 'quantity', 'daily_use_hours', 'standby_power_w', 'weekly_use_days']
    for col in cols_to_fill:
        if col in df_calc.columns:
            df_calc[col] = pd.to_numeric(df_calc[col], errors='coerce').fillna(0)

    # 1. 单日工作耗电量 (kWh)
    df_calc['daily_active_energy_kwh'] = (df_calc['rated_power_w'] * df_calc['quantity'] * df_calc['daily_use_hours']) / 1000.0

    # 2. 计算每日待机时长 (防止非字符串数据的 strip/lower 崩溃)
    def get_standby_hours(row):
        total_hours = 24
        night_standby = str(row.get('night_standby', 'No')).strip().lower()
        if night_standby == 'yes':
            return max(0, total_hours - row['daily_use_hours'])
        else:
            return 0  

    df_calc['daily_standby_hours'] = df_calc.apply(get_standby_hours, axis=1)

    # 3. 单日待机耗电量 (kWh)
    df_calc['daily_standby_energy_kwh'] = (df_calc['standby_power_w'] * df_calc['quantity'] * df_calc['daily_standby_hours']) / 1000.0

    # 4. 年度耗电测算
    annual_active_days = df_calc['weekly_use_days'] * WEEKS_PER_YEAR
    annual_inactive_days = 365 - annual_active_days

    df_calc['annual_active_energy_kwh'] = df_calc['daily_active_energy_kwh'] * annual_active_days
    
    # 休息日全天待机耗电
    df_calc['weekend_standby_energy_kwh'] = df_calc.apply(
        lambda r: (r['standby_power_w'] * r['quantity'] * 24 / 1000.0) if str(r.get('night_standby', 'No')).strip().lower() == 'yes' else 0,
        axis=1
    )
    
    df_calc['annual_standby_energy_kwh'] = (df_calc['daily_standby_energy_kwh'] * annual_active_days) + \
                                           (df_calc['weekend_standby_energy_kwh'] * annual_inactive_days)

    # 5. 年度总耗电量
    df_calc['annual_total_energy_kwh'] = df_calc['annual_active_energy_kwh'] + df_calc['annual_standby_energy_kwh']

    # 6. 待机浪费占比 (分母加上 1e-9 防止除 0 崩溃)
    df_calc['standby_energy_ratio'] = df_calc['annual_standby_energy_kwh'] / (df_calc['annual_total_energy_kwh'] + 1e-9)

    # 7. 电费成本与碳排放
    df_calc['annual_electricity_cost'] = df_calc['annual_total_energy_kwh'] * ELECTRICITY_PRICE
    df_calc['annual_carbon_emission_kg'] = df_calc['annual_total_energy_kwh'] * CARBON_FACTOR

    return df_calc

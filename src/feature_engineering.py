import pandas as pd
import numpy as np

def generate_base_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    第一阶段特征工程：生成用于聚类、异常检测的基础特征矩阵。
    """
    if df.empty: return df
    res = df.copy()

    # 1. 待机强度指数 (standby_intensity_index) = 待机功率 / 额定功率
    res['standby_intensity_index'] = (pd.to_numeric(res.get('standby_power_w', 0), errors='coerce').fillna(0) / 
                                      (pd.to_numeric(res.get('rated_power_w', 1), errors='coerce').fillna(1) + 1e-9)).clip(upper=1.0)
    
    # 2. 利用效率指数 (utilization_efficiency_index) = (日使用小时 * 周使用天数) / (24 * 7)
    res['utilization_efficiency_index'] = (pd.to_numeric(res.get('daily_use_hours', 0), errors='coerce').fillna(0) * 
                                           pd.to_numeric(res.get('weekly_use_days', 0), errors='coerce').fillna(0)) / (24.0 * 7.0)
    
    # 3. 待机浪费系数 (standby_waste_ratio) = 待机年耗电 / 年总耗电
    res['standby_waste_ratio'] = res.get('annual_standby_energy_kwh', 0) / (res.get('annual_total_energy_kwh', 1) + 1e-9)
    
    # 4. 治理难度指数 (governance_difficulty_index) (0-10, 越大越难动)
    def calc_difficulty(row):
        score = 3.0
        cat = str(row.get('category', '')).lower()
        if '服务器' in cat or '精密' in cat or '超算' in cat or '核心' in cat: score += 5.0
        if str(row.get('auto_shutdown_supported', 'no')).strip().lower() == 'yes': score -= 2.0
        if row.get('age_years', 0) >= 5: score += 1.0
        if row.get('age_years', 0) >= 8: score += 1.0
        return max(1.0, min(10.0, score))
    
    res['governance_difficulty_index'] = res.apply(calc_difficulty, axis=1)
    return res

def generate_advanced_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    第二阶段特征工程：依赖推介模块之后生成的高级维度特化标签。
    """
    if df.empty: return df
    res = df.copy()

    # 5. 综合异常得分 (composite_anomaly_score)
    rule_score = np.where((res.get('standby_waste_ratio', 0) > 0.5) & (res.get('utilization_efficiency_index', 1) < 0.2), 30, 0)
    res['composite_anomaly_score'] = (res.get('anomaly_score', 0).fillna(0) * 0.7 + rule_score).clip(upper=100)

    # 6. 治理收益指数 (governance_benefit_index)
    saving = pd.to_numeric(res.get('potential_saving_kwh', 0), errors='coerce').fillna(0)
    max_saving = saving.max() + 1e-9
    res['governance_benefit_index'] = (saving / max_saving) * 100.0

    # 7. 优先级基础分 (priority_base_score)
    res['priority_base_score'] = res['composite_anomaly_score'] * 0.4 + res['governance_benefit_index'] * 0.4 - res.get('governance_difficulty_index', 0) * 2
    res['priority_base_score'] = res['priority_base_score'].clip(lower=0, upper=100)

    return res

def generate_features(df: pd.DataFrame) -> pd.DataFrame:
    """为兼容性留存的空执行函数"""
    return df

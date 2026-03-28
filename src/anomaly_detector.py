import pandas as pd
from sklearn.ensemble import IsolationForest

def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    异常诊断模块：结合 IsolationForest 的非监督捕捉以及硬规则的推理增强。
    输出：anomaly_score, anomaly_reason, anomaly_level
    """
    if df.empty: return df
        
    res = df.copy()
    features = ['utilization_efficiency_index', 'annual_standby_energy_kwh', 'standby_waste_ratio', 'standby_intensity_index']
    
    # 填补特征
    for f in features:
        if f not in res.columns: res[f] = 0.0

    X = res[features].apply(pd.to_numeric, errors='coerce').fillna(0)
    
    # 样本量验证与平滑降级
    if len(X) < 5:
        res['anomaly_score'] = 0.0
        res['anomaly_level'] = '低'
        res['anomaly_reason'] = '样本量不足，未能形成有效的非监督隔离林区间'
        return res

    # 1. 核心算法层：IsolationForest 异常打分
    iso = IsolationForest(contamination=0.15, random_state=42)
    iso.fit(X)
    scores = -iso.decision_function(X) # 负的得分（越离群得分越大）
    
    # 将模型输出归一化到 0-100
    s_min, s_max = scores.min(), scores.max()
    res['anomaly_score'] = ((scores - s_min) / (s_max - s_min + 1e-9)) * 100

    # 2. 规则诊断层：构建直击评审答辩痛点的可解释性标签
    def interpret_anomaly(row):
        score = row['anomaly_score']
        reasons = []
        
        if row['utilization_efficiency_index'] < 0.1 and row['standby_waste_ratio'] > 0.5:
            reasons.append("低利用率高待机")
        if row['standby_waste_ratio'] > 0.7:
            reasons.append("待机占比异常偏高")
        if row.get('age_years', 0) > 8 and row['standby_intensity_index'] > 0.2:
            reasons.append("设备老旧且浪费严重")
        
        # 评级划分
        if score >= 75 or len(reasons) >= 2:
            level = "高"
        elif score >= 50 or len(reasons) == 1:
            level = "中"
        else:
            level = "低"
            reasons = ["表现平稳，符合该组类的基础用能轮廓，未见明显越限"]
            
        reason_str = "；".join(reasons[:2])  # 仅截取核心两条理由避免冗余
        return pd.Series([level, reason_str])

    res[['anomaly_level', 'anomaly_reason']] = res.apply(interpret_anomaly, axis=1)
    
    return res

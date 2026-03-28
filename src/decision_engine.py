import pandas as pd
import numpy as np

def calculate_priority_topsis(df: pd.DataFrame) -> pd.DataFrame:
    """
    多目标优先级决策模块：严格遵循 熵权法 + TOPSIS。
    综合环保收益度与工程执行代价，求取设备空间最优解向量距离，排定序列。
    输出：governance_priority_score, governance_priority_rank, governance_priority_level, priority_reason
    """
    if df.empty:
        return df

    res_df = df.copy()

    # 指标体系与极性：1为效益型(需大为好)，-1为成本型(需小为好)
    indicators = {
        'governance_benefit_index': 1,
        'standby_waste_ratio': 1,
        'composite_anomaly_score': 1,
        'governance_difficulty_index': -1,
        'estimated_retrofit_cost': -1
    }

    # 安全占位补齐
    for col in indicators.keys():
        if col not in res_df.columns: res_df[col] = 0.0

    X = res_df[list(indicators.keys())].apply(pd.to_numeric, errors='coerce').fillna(0.0).values.astype(float)
    X = np.nan_to_num(X, 0.0)
    
    # 数据环境不足触发的被动降级处理（防止奇异值抛错）
        # 样本不足触发的被动降级处理（防止奇异值抛错）
    if len(X) < 3 or np.all(X == 0):
        # 兜底逻辑
        res_df['governance_priority_score'] = res_df.get('priority_base_score', pd.Series([50.0]*len(res_df))).fillna(50.0)
        res_df['priority_reason'] = "特征列缺失或算力维度不足，自动折叠回落至线性加权评分网格。"
        res_df['governance_priority_rank'] = 1
        res_df['governance_priority_level'] = "🟢 观察维稳"
        return res_df
    else:
        polars = list(indicators.values())
        X_norm = np.zeros_like(X, dtype=float)
        for j in range(X.shape[1]):
            c_min, c_max = np.min(X[:, j]), np.max(X[:, j])
            if c_max == c_min:
                X_norm[:, j] = 0.5
            else:
                if polars[j] == 1:
                    X_norm[:, j] = (X[:, j] - c_min) / (c_max - c_min)
                else:
                    X_norm[:, j] = (c_max - X[:, j]) / (c_max - c_min)
        
        # 针对归一化矩阵代入熵权推导
        X_norm_shift = X_norm + 0.0001
        P = X_norm_shift / np.sum(X_norm_shift, axis=0) 
        E = -np.sum(P * np.log(P), axis=0) / np.log(X.shape[0])
        D = 1 - E
        W = D / np.sum(D) if np.sum(D) != 0 else np.ones(X.shape[1]) / X.shape[1]

        # 结合权重构建最终特征距离贴近度
        Z = X_norm * W
        Z_pos = np.max(Z, axis=0)
        Z_neg = np.min(Z, axis=0)
        
        D_pos = np.sqrt(np.sum((Z - Z_pos)**2, axis=1))
        D_neg = np.sqrt(np.sum((Z - Z_neg)**2, axis=1))
        
        score = D_neg / (D_pos + D_neg + 1e-9)
        res_df['governance_priority_score'] = (score * 100).clip(0, 100)
        
        def make_reason(s):
            if s > 75: return "熵权模型绝对优势散点；减碳边际极高且改造成本阻碍微弱。"
            if s > 50: return "综合环境收益与实施困难度，属于具备良好可行性的中间梯次。"
            return "执行阻力较大或预期结余受限，在全局分配中失去优先级。"
        res_df['priority_reason'] = res_df['governance_priority_score'].apply(make_reason)

    # 封装备展最终评价展示结果体
    res_df['governance_priority_score'] = res_df['governance_priority_score'].fillna(0.0)
    res_df['governance_priority_rank'] = (
        res_df['governance_priority_score']
        .rank(ascending=False, method='min')
        .fillna(1)
        .astype(int)
    )

    # 分级优先以得分区间为依据；当分数过于集中时，退化为按排名比例分级，
    # 避免演示数据全部落入“观察对象”。
    score_std = float(res_df['governance_priority_score'].std(ddof=0))
    if score_std < 8:
        total_count = max(len(res_df), 1)

        def map_level_by_rank(rank: int):
            ratio = rank / total_count
            if ratio <= 0.15:
                return "🔴 一级优先治理"
            if ratio <= 0.40:
                return "🟠 二级优先治理"
            if ratio <= 0.70:
                return "🟡 三级常规治理"
            return "🟢 观察对象"

        res_df['governance_priority_level'] = res_df['governance_priority_rank'].apply(map_level_by_rank)
    else:
        def map_level(s):
            if s > 75:
                return "🔴 一级优先治理"
            if s > 50:
                return "🟠 二级优先治理"
            if s > 25:
                return "🟡 三级常规治理"
            return "🟢 观察对象"

        res_df['governance_priority_level'] = res_df['governance_priority_score'].apply(map_level)

    def make_reason_with_level(row):
        level = row['governance_priority_level']
        score = row['governance_priority_score']
        if "一级" in level:
            return f"待机浪费和治理收益都较突出，综合得分为 {score:.1f}，建议纳入首批治理。"
        if "二级" in level:
            return f"具备较明确的节能收益，综合得分为 {score:.1f}，适合第二批推进。"
        if "三级" in level:
            return f"存在一定治理价值，综合得分为 {score:.1f}，可结合现场条件安排常规整改。"
        return f"当前综合得分为 {score:.1f}，建议先保持观察，结合现场复核后再决定。"

    res_df['priority_reason'] = res_df.apply(make_reason_with_level, axis=1)
    return res_df

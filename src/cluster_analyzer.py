import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

def run_clustering(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cluster devices by energy-use features.

    Output: cluster_label and cluster_description.
    """
    if df.empty:
        return df
    res = df.copy()

    features = ["standby_intensity_index", "utilization_efficiency_index", "standby_waste_ratio", "governance_difficulty_index"]
    for f in features:
        if f not in res.columns: res[f] = 0.0

    X = res[features].apply(pd.to_numeric, errors='coerce').fillna(0)
    
    # 样本不足降级保护
    if len(X) < 5:
        res['cluster_label'] = "混合样本群"
        res['cluster_description'] = "样本量过少，暂不进行聚类划分。"
        return res
        
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # 1. 在有限范围内选择轮廓系数较高的 k 值
    best_k = 3
    best_score = -1
    max_k = min(5, len(X) - 1)
    if max_k < 3:
        best_k = max_k
    else:
        for k in range(3, max_k + 1):
            kmeans_temp = KMeans(n_clusters=k, random_state=42, n_init='auto')
            labels = kmeans_temp.fit_predict(X_scaled)
            s = silhouette_score(X_scaled, labels)
            if s > best_score:
                best_score = s
                best_k = k
    
    kmeans = KMeans(n_clusters=best_k, random_state=42, n_init='auto')
    cluster_ids = kmeans.fit_predict(X_scaled)
    res['cluster_id'] = cluster_ids
    
    # 2. 根据各组特征中心生成中文标签和说明
    cluster_stats = res.groupby('cluster_id')[['standby_waste_ratio', 'utilization_efficiency_index', 'governance_difficulty_index']].mean()
    
    def annotate_cluster(c_id):
        ratio = cluster_stats.loc[c_id, 'standby_waste_ratio']
        eff = cluster_stats.loc[c_id, 'utilization_efficiency_index']
        diff = cluster_stats.loc[c_id, 'governance_difficulty_index']
        
        if ratio > 0.6 and eff < 0.2:
            return "高待机浪费型", "运行占比较低，待机耗电占比较高，建议优先核查夜间和周末待机状态。"
        elif eff > 0.5:
            return "高频常开型", "日常使用频率较高，治理前应确认是否存在连续运行需求。"
        elif diff > 6.0:
            return "低效老旧型", "设备年限或治理难度较高，适合结合更新计划进行评估。"
        elif diff < 4.0 and ratio > 0.4:
            return "可优先治理型", "治理难度较低且待机占比较高，可优先考虑时控插座或自动休眠策略。"
        else:
            return "刚需保留型", "能耗表现相对均衡或连续运行需求较强，建议保持观察并定期复核。"

    labels_map = {}
    desc_map = {}
    for c_id in cluster_stats.index:
        l, d = annotate_cluster(c_id)
        labels_map[c_id] = l
        desc_map[c_id] = d
        
    res['cluster_label'] = res['cluster_id'].map(labels_map)
    res['cluster_description'] = res['cluster_id'].map(desc_map)
    
    return res

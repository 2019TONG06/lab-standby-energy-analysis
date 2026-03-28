import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

def run_clustering(df: pd.DataFrame) -> pd.DataFrame:
    """
    群组画像模块：基于轮廓系数系自动决定 k 值并下发拟人化标签与组分析解释。
    输出：cluster_label (中文画像标签), cluster_description (类特征说明)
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
        res['cluster_description'] = "样本量过少无法有效切割多维流形，模型回退为平铺。"
        return res
        
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # 1. 自动试探并选择最佳 k 簇域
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
    
    # 2. 结合特征中心映射为极具价值的中文画像
    cluster_stats = res.groupby('cluster_id')[['standby_waste_ratio', 'utilization_efficiency_index', 'governance_difficulty_index']].mean()
    
    def annotate_cluster(c_id):
        ratio = cluster_stats.loc[c_id, 'standby_waste_ratio']
        eff = cluster_stats.loc[c_id, 'utilization_efficiency_index']
        diff = cluster_stats.loc[c_id, 'governance_difficulty_index']
        
        if ratio > 0.6 and eff < 0.2:
            return "高待机浪费型", "运行占比极低，长期保持高待机空载，是优先执行物理断电的绝佳目标。"
        elif eff > 0.5:
            return "高频常开型", "属于日常使用频繁的科研或办公节点，刚性需求强烈。"
        elif diff > 6.0:
            return "低效老旧型", "设备处于生命末期，技术历史包袱重，改造难度与受损风险极大。"
        elif diff < 4.0 and ratio > 0.4:
            return "可优先治理型", "门槛极低，只需简单挂载智能插座或进行规程修正即可斩获高节电率。"
        else:
            return "刚需保留型", "能耗表现相对均衡或改造意义微弱，保持原样稳健推演即可。"

    labels_map = {}
    desc_map = {}
    for c_id in cluster_stats.index:
        l, d = annotate_cluster(c_id)
        labels_map[c_id] = l
        desc_map[c_id] = d
        
    res['cluster_label'] = res['cluster_id'].map(labels_map)
    res['cluster_description'] = res['cluster_id'].map(desc_map)
    
    return res

import pandas as pd
from src.calculator import calculate_energy_metrics
from src.feature_engineering import generate_base_features, generate_advanced_features
from src.anomaly_detector import detect_anomalies
from src.cluster_analyzer import run_clustering
from src.recommender import generate_recommendations
from src.decision_engine import calculate_priority_topsis

def run_full_pipeline(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    竞赛级完整数据处理算力节点编排网：
    强制固化计算安全图灵次序，以保障高维复合标记不丢失。
    """
    # 0. 底层能耗物理基数测算展开
    df = calculate_energy_metrics(raw_df)
    
    # 1. 前置先手特征打标：为聚类和孤立森林输送必要特征
    df = generate_base_features(df)
    
    # 2. 异常预警与非监督隔离点映射
    df = detect_anomalies(df)
    
    # 3. K-Means 定量剪影自适应分群
    df = run_clustering(df)
    
    # 4. 融合画像输出执行规程下放与硬件造价估算
    df = generate_recommendations(df)
    
    # 5. 后置收益特化标签：将推荐输出的节能收益等重新收回用以推导更高维指数
    df = generate_advanced_features(df)
    
    # 6. TOPSIS 决战：纳什定调分算
    df = calculate_priority_topsis(df)
    
    return df

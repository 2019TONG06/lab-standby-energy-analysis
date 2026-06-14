import pandas as pd

def generate_insights(step: str, df: pd.DataFrame = None, sim_data: dict = None) -> str:
    """
    Generate short Chinese summaries for analysis pages.
    """
    if df is None or df.empty:
        return "等待数据加载后生成分析摘要。"

    if step == "overview":
        total_energy = df.get('annual_total_energy_kwh', pd.Series([0.0])).sum()
        total_standby = df.get('annual_standby_energy_kwh', pd.Series([0.0])).sum()
        ratio = total_standby / (total_energy + 1e-9)
        return f"**结果摘要**：本批次共覆盖 {len(df)} 台设备，年度总耗电量约为 {total_energy:,.0f} kWh。其中待机耗电量约为 {total_standby:,.0f} kWh，待机占比为 {ratio:.2%}。"

    elif step == "anomaly":
        if 'is_anomaly' in df.columns:
            anomalies = df[df['is_anomaly'] == True]
        else:
            anomalies = pd.DataFrame()
            
        if len(anomalies) > 0:
            top_scorer = anomalies.sort_values(by='anomaly_score', ascending=False).iloc[0] if 'anomaly_score' in anomalies.columns else anomalies.iloc[0]
            name = top_scorer.get('device_name', '未知设备')
            return f"**异常识别摘要**：IsolationForest 共识别出 {len(anomalies)} 台异常设备，占比 {len(anomalies)/len(df):.1%}。其中较有代表性的设备为 **{name}**，建议优先核查其使用时段和待机状态。"
        return "**异常识别摘要**：当前样本未识别出明显偏离整体规律的设备。"

    elif step == "decision":
        gov_level = df.get('governance_priority_level', pd.Series([''] * len(df)))
        lvl_1 = len(df[gov_level.astype(str).str.contains('一级优先', na=False)])
        lvl_3 = len(df[gov_level.astype(str).str.contains('观察维稳', na=False)])
        return f"**优先级摘要**：熵权法与 TOPSIS 共识别出 {lvl_1} 个一级优先治理对象，同时保留 {lvl_3} 个观察对象。排序结果可用于安排分批核查和治理顺序。"

    elif step == "simulator" and sim_data:
        bal = sim_data.get('平衡模式 (治理Top50%)', {})
        if not bal: bal = sim_data.get('均衡模式 (覆盖50%)', {}) # simple fallback for name changes
        if not bal and len(sim_data.values()) > 1: bal = list(sim_data.values())[1]
        
        return f"**方案比较摘要**：若采用均衡方案，预估治理投入约为 ￥{bal.get('invest_cost', 0):,.0f}，预计每年节省电费约 ￥{bal.get('saved_money', 0):,.0f}，静态回收期约为 {bal.get('roi_months', 0):.1f} 个月。"
    
    return "系统暂无足够维度生成评价。"

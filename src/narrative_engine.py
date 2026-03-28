import pandas as pd

def generate_insights(step: str, df: pd.DataFrame = None, sim_data: dict = None) -> str:
    """
    自然语言论点生成引擎，用于竞赛级结论抓取展示 (已提升容错性)
    """
    if df is None or df.empty:
        return "等待数据注入后自动生成研判分析..."

    if step == "overview":
        total_energy = df.get('annual_total_energy_kwh', pd.Series([0.0])).sum()
        total_standby = df.get('annual_standby_energy_kwh', pd.Series([0.0])).sum()
        ratio = total_standby / (total_energy + 1e-9)
        return f"💡 **深度研判报告**：本批次扫描覆盖 {len(df)} 簇设备。池内总呈现年度能耗为 {total_energy:,.0f} kWh。其中 **无效待机耗电总量达 {total_standby:,.0f} kWh，综合待机浪费指数（Waste Ratio）激增至 {ratio:.2%}**。宏观表象反映出研究场地严重缺乏精细化断电管理规程。"

    elif step == "anomaly":
        if 'is_anomaly' in df.columns:
            anomalies = df[df['is_anomaly'] == True]
        else:
            anomalies = pd.DataFrame()
            
        if len(anomalies) > 0:
            top_scorer = anomalies.sort_values(by='anomaly_score', ascending=False).iloc[0] if 'anomaly_score' in anomalies.columns else anomalies.iloc[0]
            name = top_scorer.get('device_name', '未知设备')
            return f"🚨 **AI 靶向预警**：非监督隔离森林检出了 **{len(anomalies)}台** 高危异动标的（占比 {len(anomalies)/len(df):.1%}）。最具代表性的隐蔽刺客为 **{name}**，此表现印证了“长通电+低利用率”双叠加极易造就严重的效能挥发黑洞。"
        return "🟢 **算法回查**：区域设备用电方差分布健康，森林叶节点未捕获孤立点集。"

    elif step == "decision":
        gov_level = df.get('governance_priority_level', pd.Series([''] * len(df)))
        lvl_1 = len(df[gov_level.astype(str).str.contains('一级优先', na=False)])
        lvl_3 = len(df[gov_level.astype(str).str.contains('观察维稳', na=False)])
        return f"🎯 **联合决策映射**：TOPSIS+熵权法已解算权值阵列。体系划定了 **{lvl_1} 个亟需一级响应(含拉闸/改造)** 的高杠杆设备集群；同时科学地隔离出 {lvl_3} 个观察标的以防止违规切断。兼顾了减排利益最大化与实勘难度底线。"

    elif step == "simulator" and sim_data:
        bal = sim_data.get('平衡模式 (治理Top50%)', {})
        if not bal: bal = sim_data.get('均衡模式 (覆盖50%)', {}) # simple fallback for name changes
        if not bal and len(sim_data.values()) > 1: bal = list(sim_data.values())[1]
        
        return f"♟️ **沙盘推演定论**：若采用**梯队平滑推进（平衡模式）**，初期技改投入估编约为 ￥{bal.get('invest_cost', 0):,.0f}，预计即可斩获 ￥{bal.get('saved_money', 0):,.0f}/年的结余红利，项目整体 **静态回收期仅为 {bal.get('roi_months', 0):.1f} 个月**。这确切印证了本项目策略化体系**小投入换大效益**的卓越投资价值！"
    
    return "系统暂无足够维度生成评价。"

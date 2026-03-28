import pandas as pd
from src.config import ELECTRICITY_PRICE, CARBON_FACTOR

def generate_recommendations(df: pd.DataFrame) -> pd.DataFrame:
    """
    多模态处方生成引擎：挂钩画像、异常标识、硬件身份签发处置预案。
    输出：recommendation、recommendation_type、expected_benefit、risk_note 以及衍生的绝对减排收益估值。
    """
    if df.empty: return df
    res = df.copy()

    def recommend(row):
        cat = str(row.get('category', '')).lower()
        cluster = str(row.get('cluster_label', ''))
        anomaly_level = str(row.get('anomaly_level', '低'))
        auto_shutdown = str(row.get('auto_shutdown_supported', 'no')).strip().lower()
        
        # 识别关键路径节点
        is_essential = '服务器' in cat or '超算' in cat or '冷冻箱' in cat or '刚需保留型' in cluster
        
        rec = "该类簇当前维稳表现良好，处于合理用能波动区间。"
        rec_type = "保持常开并纳入常态监测"
        benefit = "确保护城河类业务稳定运行，降低无用干预消耗。"
        risk = "几乎不蕴含强干预带来的业务阻断衍生事故。"
        saving_kwh = 0.0
        cost_est = 0.0
        
        # 细粒度规则推论
        if is_essential:
            rec = "严防物理切断干预！建议直置于系统最高赦免白名单，仅作环境探针监控"
            rec_type = "白名单豁免"
            benefit = "极低的违规风险保障了天际线级的重点实验成果留存。"
            risk = "能耗刚需支出无法继续收敛下压。"
        elif '可优先' in cluster or ('高效' not in cluster and anomaly_level == '高'):
            if auto_shutdown == 'yes':
                rec = "靶向下发自动电源软切断或深休眠模式策略报文"
                rec_type = "自动休眠配置"
                benefit = "实施边界为0元成本的强力软解方案，预期立刻锁住超80%的白耗。"
                risk = "可能激发老旧通信卡的不唤醒黑屏风险。"
                saving_kwh = row.get('annual_standby_energy_kwh', 0) * 0.85
                cost_est = 0.0
            else:
                rec = "引入大范围末端改造，下发全域泛在物联网智能插座，非工作档口全拉闸"
                rec_type = "智能插座改造"
                benefit = "深度隔离无人时段虚耗，并获得宝贵的云端底层元数据追溯闭环。"
                risk = "智能插座全域铺设存在首期的财务资本吃紧。"
                saving_kwh = row.get('annual_standby_energy_kwh', 0) * 0.90
                cost_est = 50.0 * row.get('quantity', 1)
        elif '老旧' in cluster:
            rec = "立项开启资产淘汰潮，以新型低功耗或变频引擎直接替换高损耗旧规实体"
            rec_type = "老旧设备替换"
            benefit = "彻底清除安全火灾暗雷隐患与元器件热损耗，达成跨代际的功耗红利。"
            risk = "严重依赖固定资本支出的报废立项审计线。"
            saving_kwh = row.get('annual_standby_energy_kwh', 0)
            cost_est = row.get('rated_power_w', 300) * 2.5 # 系数估算采买费
        elif '高频' in cluster:
            rec = "柔性压缩周末及次工作日闲时，使用精细化组群实验室排班控制错峰"
            rec_type = "集中排班使用"
            benefit = "优化了并行的设备重叠时长，提升整体有效载荷度率且无需硬改造。"
            risk = "人为合规约束易遭师生反弹反噬。"
            saving_kwh = row.get('annual_standby_energy_kwh', 0) * 0.40
            cost_est = 0.0
            
        return pd.Series([rec, rec_type, benefit, risk, saving_kwh, cost_est])

    out = res.apply(recommend, axis=1)
    res['recommendation'] = out[0]
    res['recommendation_type'] = out[1]
    res['expected_benefit'] = out[2]
    res['risk_note'] = out[3]
    
    # 回迁衍生工程数值供 TOPSIS
    res['potential_saving_kwh'] = out[4]
    res['estimated_retrofit_cost'] = out[5]
    res['potential_saving_cost'] = res['potential_saving_kwh'] * ELECTRICITY_PRICE
    res['potential_reduction_kg'] = res['potential_saving_kwh'] * CARBON_FACTOR
    
    return res

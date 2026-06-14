import pandas as pd

from src.config import CARBON_FACTOR, ELECTRICITY_PRICE


def generate_recommendations(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate rule-based governance recommendations.

    Output fields include recommendation, recommendation_type, priority_level,
    expected_benefit, risk_note, and estimated saving metrics.
    """
    if df.empty:
        return df

    res = df.copy()

    def recommend(row):
        cat = str(row.get("category", "")).lower()
        cluster = str(row.get("cluster_label", ""))
        anomaly_level = str(row.get("anomaly_level", "低"))
        auto_shutdown = str(row.get("auto_shutdown_supported", "no")).strip().lower()

        is_essential = (
            "服务器" in cat
            or "超算" in cat
            or "冷冻箱" in cat
            or "刚需保留型" in cluster
        )
        standby_energy = float(row.get("annual_standby_energy_kwh", 0) or 0)
        standby_ratio = float(
            row.get("standby_energy_ratio", row.get("standby_waste_ratio", 0)) or 0
        )
        age_years = float(row.get("age_years", 0) or 0)

        rec = "维持现有管理方式，纳入定期复核。"
        rec_type = "常规观察"
        priority = "低"
        benefit = "保持设备运行稳定，避免不必要的治理投入。"
        risk = "节能收益有限。"
        saving_kwh = 0.0
        cost_est = 0.0

        if is_essential:
            rec = "列入关键设备白名单，不建议直接断电，可仅做状态监测和使用记录复核。"
            rec_type = "白名单豁免"
            benefit = "降低误断电对实验或服务连续性的影响。"
            risk = "刚性运行设备的节能空间有限。"
        elif age_years >= 6 and standby_ratio >= 0.35:
            rec = "建议报废更新或更换为低待机功耗设备，并在替换前复核实际使用频率。"
            rec_type = "报废更新"
            priority = "高"
            benefit = "减少老旧设备长期待机损耗，并降低后续维护风险。"
            risk = "需要一次性设备购置预算。"
            saving_kwh = standby_energy
            cost_est = row.get("rated_power_w", 300) * 2.5
        elif (
            "可优先" in cluster
            or ("高效" not in cluster and anomaly_level == "高")
            or standby_energy >= 80
        ):
            if auto_shutdown == "yes":
                rec = "建议配置自动休眠或定时关机策略，优先减少夜间和周末待机。"
                rec_type = "自动休眠配置"
                priority = "高"
                benefit = "改造成本低，预计可减少大部分非使用时段待机耗电。"
                risk = "需确认自动唤醒和数据保存设置。"
                saving_kwh = standby_energy * 0.85
                cost_est = 0.0
            else:
                rec = "建议夜间强制断电或配置时控插座，实施前确认不会影响实验连续性。"
                rec_type = "时控插座改造"
                priority = "高"
                benefit = "可直接减少无人时段待机耗电。"
                risk = "需要现场确认断电边界和设备重启要求。"
                saving_kwh = standby_energy * 0.90
                cost_est = 50.0 * row.get("quantity", 1)
        elif "老旧" in cluster:
            rec = "建议纳入老旧设备替换计划，优先选择低待机功耗型号。"
            rec_type = "老旧设备替换"
            priority = "中"
            benefit = "降低老旧设备待机损耗和维护风险。"
            risk = "依赖设备更新预算。"
            saving_kwh = standby_energy
            cost_est = row.get("rated_power_w", 300) * 2.5
        elif "高频" in cluster:
            rec = "建议优化预约和排班，减少周末及低使用时段的空载待机。"
            rec_type = "集中排班使用"
            priority = "中"
            benefit = "无需硬件改造即可减少部分待机时间。"
            risk = "需要使用人员配合。"
            saving_kwh = standby_energy * 0.40
            cost_est = 0.0

        return pd.Series([rec, rec_type, priority, benefit, risk, saving_kwh, cost_est])

    out = res.apply(recommend, axis=1)
    res["recommendation"] = out[0]
    res["recommendation_type"] = out[1]
    res["priority_level"] = out[2]
    res["expected_benefit"] = out[3]
    res["risk_note"] = out[4]

    res["potential_saving_kwh"] = out[5]
    res["estimated_retrofit_cost"] = out[6]
    res["potential_saving_cost"] = res["potential_saving_kwh"] * ELECTRICITY_PRICE
    res["potential_reduction_kg"] = res["potential_saving_kwh"] * CARBON_FACTOR

    return res

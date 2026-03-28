import io

import pandas as pd
import streamlit as st

from src.page_utils import compute_core_metrics, render_page_intro, render_result_summary
from src.simulator import simulate_governance_modes

st.set_page_config(page_title="报告导出", layout="wide")

render_page_intro(
    "报告导出",
    "导出结果摘要、设备明细和治理方案比较结果，便于归档、答辩展示和后续复核。",
    "先查看将要导出的内容，再下载 Excel 文件。",
    "本页用于把系统分析结果转为可复核、可留档的正式材料。",
)

if "master_data" not in st.session_state or st.session_state["master_data"].empty:
    st.warning("请先在“数据接入与设备台账”页面完成分析。")
    st.stop()

df = st.session_state["master_data"]
metrics = compute_core_metrics(df)
sim_data = simulate_governance_modes(df)

summary_df = pd.DataFrame(
    [
        ["总设备数", metrics["total_devices"], "台"],
        ["年总耗电量", metrics["total_energy_kwh"], "kWh"],
        ["年待机耗电量", metrics["standby_energy_kwh"], "kWh"],
        ["待机占比", metrics["standby_ratio"], ""],
        ["高优先级设备数", metrics["high_priority_devices"], "台"],
        ["治理潜力总量", metrics["governance_potential_kwh"], "kWh/年"],
        ["预计节省电费", metrics["saving_cost"], "元/年"],
        ["预计减少碳排放", metrics["reduction_kg"], "kg/年"],
        ["预估治理成本", metrics["retrofit_cost"], "元"],
        ["预估回本周期", metrics["payback_months"] if metrics["payback_months"] is not None else "", "个月"],
    ],
    columns=["指标", "数值", "单位"],
)

preview_col1, preview_col2 = st.columns(2)
with preview_col1:
    st.markdown("### 导出内容")
    st.markdown(
        "- 结果摘要：核心指标与主要结论\n"
        "- 设备明细：各设备测算结果、异常信息、分组结果、优先级与建议\n"
        "- 方案比较：保守、均衡、全面三类治理方案的收益比较"
    )

with preview_col2:
    st.markdown("### 结果摘要预览")
    st.dataframe(summary_df, use_container_width=True)

preview_columns = [
    col
    for col in [
        "device_name",
        "category",
        "location",
        "annual_total_energy_kwh",
        "annual_standby_energy_kwh",
        "anomaly_level",
        "cluster_label",
        "governance_priority_level",
        "recommendation_type",
    ]
    if col in df.columns
]
if preview_columns:
    st.markdown("### 设备明细预览")
    st.dataframe(df[preview_columns].head(15), use_container_width=True)

buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    summary_df.to_excel(writer, index=False, sheet_name="结果摘要")
    df.to_excel(writer, index=False, sheet_name="设备明细")
    if sim_data:
        sim_df = pd.DataFrame(sim_data).T.reset_index().rename(columns={"index": "方案"})
        sim_df.to_excel(writer, index=False, sheet_name="方案比较")

st.download_button(
    label="下载分析结果 Excel",
    data=buffer.getvalue(),
    file_name="高校实验室待机能耗分析结果.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    type="primary",
)

summary_lines = [
    "导出文件已包含结果摘要、设备明细和方案比较三部分内容，便于答辩展示和后续归档。",
    f"本次导出共覆盖 {metrics['total_devices']} 台设备，预计可节省电费 {metrics['saving_cost']:,.0f} 元/年。"
    if metrics["total_devices"] > 0
    else "当前没有可导出的设备分析结果。",
    "建议在答辩材料中优先引用结果摘要页的核心指标，再根据需要附上设备明细和方案比较表。",
]
render_result_summary(summary_lines)

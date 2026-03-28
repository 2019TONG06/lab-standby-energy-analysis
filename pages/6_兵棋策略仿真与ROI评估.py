import pandas as pd
import plotly.express as px
import streamlit as st

from src.page_utils import render_page_intro, render_result_summary
from src.simulator import simulate_governance_modes

st.set_page_config(page_title="治理方案比较与收益评估", layout="wide")

render_page_intro(
    "治理方案比较与收益评估",
    "对不同覆盖比例下的治理方案进行比较，展示投资、节省电费、减排效果和回本周期。",
    "先看核心指标，再看方案对比图，最后查看明细执行建议。",
    "本页用于论证治理方案是否值得实施，以及应当选择保守推进、均衡推进还是全面推进。",
)

if "master_data" not in st.session_state or st.session_state["master_data"].empty:
    st.warning("请先在“数据接入与设备台账”页面完成分析。")
    st.stop()

df = st.session_state["master_data"]
sim_data = simulate_governance_modes(df)
if not sim_data:
    st.info("当前数据不足以形成治理方案比较结果。")
    render_result_summary(["请先确保优先级评估结果已生成，再进入本页查看方案比较。"])
    st.stop()

sim_df = pd.DataFrame(sim_data).T.reset_index().rename(columns={"index": "方案"})
sim_df["方案"] = sim_df["方案"].replace(
    {
        "保守模式 (治理Top20%)": "保守方案（前20%）",
        "平衡模式 (治理Top50%)": "均衡方案（前50%）",
        "激进模式 (治理Top100%)": "全面方案（100%）",
    }
)

balanced_row = sim_df[sim_df["方案"].str.contains("均衡")].iloc[0] if sim_df["方案"].str.contains("均衡").any() else sim_df.iloc[0]

m1, m2, m3, m4 = st.columns(4)
m1.metric("推荐展示方案", str(balanced_row["方案"]))
m2.metric("预计覆盖设备数", f"{int(balanced_row['devices_touched'])} 台")
m3.metric("预计节省电费", f"¥ {balanced_row['saved_money']:,.0f}/年")
m4.metric("预计回本周期", f"{balanced_row['roi_months']:.1f} 个月")

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.markdown("### 治理方案对比图")
    compare_df = sim_df.melt(
        id_vars="方案",
        value_vars=["invest_cost", "saved_money"],
        var_name="指标",
        value_name="金额",
    )
    compare_df["指标"] = compare_df["指标"].map(
        {"invest_cost": "治理成本", "saved_money": "年节省电费"}
    )
    fig = px.bar(
        compare_df,
        x="方案",
        y="金额",
        color="指标",
        barmode="group",
        labels={"金额": "金额 (元)", "方案": "治理方案", "指标": "指标"},
        color_discrete_map={"治理成本": "#64748B", "年节省电费": "#059669"},
    )
    fig.update_layout(margin=dict(l=0, r=20, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("该图直接比较不同治理方案的投入与产出，适合在答辩中说明“花多少钱、每年能省多少钱”。")

with chart_col2:
    st.markdown("### 回本周期与减排效果")
    roi_fig = px.bar(
        sim_df,
        x="方案",
        y="roi_months",
        text="roi_months",
        labels={"roi_months": "回本周期 (个月)", "方案": "治理方案"},
        color="reduction_kg",
        color_continuous_scale="YlGn",
    )
    roi_fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    roi_fig.update_layout(margin=dict(l=0, r=20, t=10, b=0), coloraxis_colorbar_title="减排量(kg)")
    st.plotly_chart(roi_fig, use_container_width=True)
    st.caption("在投入条件接近时，回本周期更短、减排量更高的方案通常更适合作为优先展示和落地方案。")

st.markdown("### 方案比较明细")
display_df = sim_df.rename(
    columns={
        "cover_ratio": "覆盖比例",
        "devices_touched": "覆盖设备数",
        "saved_kwh": "节电量(kWh/年)",
        "saved_money": "节省电费(元/年)",
        "reduction_kg": "减少碳排放(kg/年)",
        "invest_cost": "治理成本(元)",
        "roi_months": "回本周期(月)",
    }
)
st.dataframe(
    display_df.style.format(
        {
            "覆盖比例": "{:.0%}",
            "节电量(kWh/年)": "{:,.0f}",
            "节省电费(元/年)": "{:,.0f}",
            "减少碳排放(kg/年)": "{:,.0f}",
            "治理成本(元)": "{:,.0f}",
            "回本周期(月)": "{:.1f}",
        }
    ),
    use_container_width=True,
)

st.markdown("### 主要执行建议")
detail_cols = [
    col
    for col in [
        "governance_priority_rank",
        "device_name",
        "recommendation_type",
        "recommendation",
        "risk_note",
    ]
    if col in df.columns
]
if detail_cols:
    detail_df = df[detail_cols].sort_values(detail_cols[0]).rename(
        columns={
            "governance_priority_rank": "排序",
            "device_name": "设备名称",
            "recommendation_type": "建议类型",
            "recommendation": "建议内容",
            "risk_note": "风险提示",
        }
    )
    st.dataframe(detail_df, use_container_width=True)
else:
    st.info("当前数据中暂无可展示的执行建议。")

positive_roi_df = sim_df[sim_df["saved_money"] > 0].copy()
best_plan = (
    positive_roi_df.sort_values(["roi_months", "saved_money"], ascending=[True, False]).iloc[0]
    if not positive_roi_df.empty
    else None
)

summary_lines = [
    f"均衡方案预计覆盖 {int(balanced_row['devices_touched'])} 台设备，年节省电费约 {balanced_row['saved_money']:,.0f} 元，回本周期约 {balanced_row['roi_months']:.1f} 个月。",
    f"从当前测算结果看，最值得优先考虑的方案是 {best_plan['方案']}。"
    if best_plan is not None
    else "当前样本尚不足以区分更优的治理方案。",
    "方案比较结果适合和优先级评估页一起展示，用于说明为什么选择某一覆盖比例作为答辩建议方案。",
]
render_result_summary(summary_lines)

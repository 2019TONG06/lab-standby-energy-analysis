import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.page_utils import (
    PRIORITY_COLOR_MAP,
    PRIORITY_ORDER,
    compute_core_metrics,
    numeric_series,
    render_page_intro,
    render_result_summary,
    text_series,
    top_group_name,
    top_item_name,
)

st.set_page_config(page_title="系统总览", layout="wide")

render_page_intro(
    "系统总览",
    "汇总展示设备规模、待机能耗、治理潜力、优先级和主要分布情况。",
    "先看上方 10 项核心指标，再看下方排行图、分组分布图和场景热力图。",
    "本页用于快速回答“浪费规模有多大、重点设备是谁、治理收益是否值得做”三个问题。",
)

if "master_data" not in st.session_state or st.session_state["master_data"].empty:
    st.warning("请先在“数据接入与设备台账”页面完成分析。")
    st.stop()

df = st.session_state["master_data"].copy()
df["_device_name"] = text_series(df, "device_name", "未命名设备")
df["_category"] = text_series(df, "category", "未标注类别")
df["_location"] = text_series(df, "location", "未标注场所")
df["_cluster_label"] = text_series(df, "cluster_label", "未分组")
df["_priority_level"] = text_series(df, "governance_priority_level", "未分级")
df["_priority_score"] = numeric_series(df, "governance_priority_score")
df["_annual_total_energy_kwh"] = numeric_series(df, "annual_total_energy_kwh")
df["_annual_standby_energy_kwh"] = numeric_series(df, "annual_standby_energy_kwh")

metrics = compute_core_metrics(df)

row1 = st.columns(5)
row1[0].metric("总设备数", f"{metrics['total_devices']} 台")
row1[1].metric("年总耗电量", f"{metrics['total_energy_kwh']:,.0f} kWh")
row1[2].metric("年待机耗电量", f"{metrics['standby_energy_kwh']:,.0f} kWh")
row1[3].metric("待机占比", f"{metrics['standby_ratio']:.1%}")
row1[4].metric("高优先级设备数", f"{metrics['high_priority_devices']} 台")

row2 = st.columns(5)
row2[0].metric("治理潜力总量", f"{metrics['governance_potential_kwh']:,.0f} kWh/年")
row2[1].metric("预计节省电费", f"¥ {metrics['saving_cost']:,.0f}/年")
row2[2].metric("预计减少碳排放", f"{metrics['reduction_kg']:,.0f} kg/年")
row2[3].metric("预估治理成本", f"¥ {metrics['retrofit_cost']:,.0f}")
row2[4].metric(
    "预估回本周期",
    f"{metrics['payback_months']:.1f} 个月" if metrics["payback_months"] is not None else "暂无估算",
)

top_row_left, top_row_right = st.columns(2)

with top_row_left:
    st.markdown("### 高浪费设备排行")
    waste_rank_df = df.sort_values("_annual_standby_energy_kwh", ascending=False).head(10)
    if waste_rank_df.empty or waste_rank_df["_annual_standby_energy_kwh"].max() <= 0:
        st.info("当前数据不足以形成待机耗电排行。")
    else:
        fig = px.bar(
            waste_rank_df.sort_values("_annual_standby_energy_kwh", ascending=True),
            x="_annual_standby_energy_kwh",
            y="_device_name",
            orientation="h",
            labels={
                "_annual_standby_energy_kwh": "年待机耗电量 (kWh)",
                "_device_name": "设备名称",
            },
            color="_annual_standby_energy_kwh",
            color_continuous_scale="OrRd",
        )
        fig.update_layout(margin=dict(l=0, r=20, t=10, b=0), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("排名靠前的设备通常是首轮现场核查对象，适合优先确认是否存在夜间常开、待机功率偏高等问题。")

with top_row_right:
    st.markdown("### 优先级排序")
    priority_rank_df = df.sort_values("_priority_score", ascending=False).head(10)
    if priority_rank_df.empty or priority_rank_df["_priority_score"].max() <= 0:
        st.info("当前数据不足以形成稳定的优先级排序。")
    else:
        fig = px.bar(
            priority_rank_df.sort_values("_priority_score", ascending=True),
            x="_priority_score",
            y="_device_name",
            orientation="h",
            color="_priority_level",
            labels={
                "_priority_score": "优先级得分",
                "_device_name": "设备名称",
                "_priority_level": "优先级",
            },
            color_discrete_map=PRIORITY_COLOR_MAP,
            category_orders={"_priority_level": PRIORITY_ORDER},
        )
        fig.update_layout(margin=dict(l=0, r=20, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("优先级得分越高，说明其待机浪费、治理收益和实施难度的综合结果越适合尽快纳入治理计划。")

bottom_row_left, bottom_row_right = st.columns(2)

with bottom_row_left:
    st.markdown("### 设备分组分布")
    cluster_count_df = (
        df["_cluster_label"]
        .value_counts()
        .rename_axis("cluster_label")
        .reset_index(name="device_count")
    )
    fig = px.bar(
        cluster_count_df,
        x="cluster_label",
        y="device_count",
        labels={"cluster_label": "设备分组", "device_count": "设备数"},
        color="device_count",
        color_continuous_scale="Blues",
    )
    fig.update_layout(margin=dict(l=0, r=20, t=10, b=0), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("分组分布反映了样本中各类设备的数量结构，便于判断治理工作是集中在少数高风险组，还是需要分批覆盖。")

with bottom_row_right:
    st.markdown("### 场景维度热力图")
    heatmap_df = pd.pivot_table(
        df,
        index="_location",
        columns="_category",
        values="_annual_standby_energy_kwh",
        aggfunc="sum",
        fill_value=0,
    )
    if heatmap_df.empty:
        st.info("当前数据不足以形成场景维度热力图。")
    else:
        heatmap_fig = go.Figure(
            data=go.Heatmap(
                z=heatmap_df.values,
                x=heatmap_df.columns,
                y=heatmap_df.index,
                colorscale="YlOrRd",
                colorbar_title="kWh/年",
                hovertemplate="场所：%{y}<br>类别：%{x}<br>待机耗电：%{z:.0f} kWh<extra></extra>",
            )
        )
        heatmap_fig.update_layout(
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis_title="设备类别",
            yaxis_title="场所",
        )
        st.plotly_chart(heatmap_fig, use_container_width=True)
        st.caption("热力图适合在答辩中快速说明“问题主要集中在哪些场所、哪些类别”，便于把治理策略落到具体使用场景。")

top_waste_name = top_item_name(df, "_annual_standby_energy_kwh", "_device_name")
top_priority_name = top_item_name(df, "_priority_score", "_device_name")
top_cluster_name = top_group_name(df, "_cluster_label", "_annual_standby_energy_kwh")

summary_lines = [
    f"当前共纳入 {metrics['total_devices']} 台设备，年总耗电量为 {metrics['total_energy_kwh']:,.0f} kWh，其中待机耗电量为 {metrics['standby_energy_kwh']:,.0f} kWh，待机占比 {metrics['standby_ratio']:.1%}。",
    f"预计通过治理可节省电费 {metrics['saving_cost']:,.0f} 元/年，减少碳排放 {metrics['reduction_kg']:,.0f} kg/年。"
    if metrics["saving_cost"] > 0
    else "当前样本尚未形成明显的节能收益估算，建议检查治理建议和参数设置是否完整。",
    f"高浪费设备中，{top_waste_name} 的待机耗电最值得优先核查。"
    if top_waste_name
    else "当前未识别出明显突出的高浪费设备。",
    f"优先级评估显示，{top_priority_name} 可作为第一批治理对象；待机耗电压力最大的设备分组为“{top_cluster_name}”。"
    if top_priority_name and top_cluster_name
    else "当前分组和优先级结果可用于后续页面进一步展开核查。",
]
render_result_summary(summary_lines)

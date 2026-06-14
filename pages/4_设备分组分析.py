import plotly.express as px
import streamlit as st

from src.page_utils import numeric_series, render_page_intro, render_result_summary, text_series

st.set_page_config(page_title="设备分组分析", layout="wide")

render_page_intro(
    "设备分组分析",
    "按照设备的待机强度、利用效率、待机占比和治理难度，对设备进行分组并总结各组特征。",
    "先看分组数量分布，再看分组特征雷达图和散点分布图，最后结合分组说明理解各组含义。",
    "分组分析有助于把逐台治理转为按组治理，便于制定更有针对性的管理策略。",
)

if "master_data" not in st.session_state or st.session_state["master_data"].empty:
    st.warning("请先在“数据接入与设备台账”页面完成分析。")
    st.stop()

df = st.session_state["master_data"].copy()
df["_device_name"] = text_series(df, "device_name", "未命名设备")
df["_cluster_label"] = text_series(df, "cluster_label", "未分组")
df["_cluster_description"] = text_series(df, "cluster_description", "暂无说明")
df["_standby_waste_ratio"] = numeric_series(df, "standby_waste_ratio")
df["_annual_electricity_cost"] = numeric_series(df, "annual_electricity_cost")
df["_daily_standby_hours"] = numeric_series(df, "daily_standby_hours")
df["_annual_standby_energy_kwh"] = numeric_series(df, "annual_standby_energy_kwh")
df["_standby_intensity_index"] = numeric_series(df, "standby_intensity_index")
df["_utilization_efficiency_index"] = numeric_series(df, "utilization_efficiency_index")
df["_governance_difficulty_index"] = numeric_series(df, "governance_difficulty_index")

top_row_left, top_row_right = st.columns(2)

with top_row_left:
    st.markdown("### 设备分组分布图")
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
    st.caption("先看每个分组的设备数量，可以快速判断治理工作是集中在少数分组，还是需要分批推进。")

with top_row_right:
    st.markdown("### 分组散点图")
    scatter_fig = px.scatter(
        df,
        x="_standby_waste_ratio",
        y="_annual_electricity_cost",
        color="_cluster_label",
        size="_daily_standby_hours",
        hover_name="_device_name",
        labels={
            "_standby_waste_ratio": "待机占比",
            "_annual_electricity_cost": "年度电费 (元)",
            "_cluster_label": "设备分组",
            "_daily_standby_hours": "日待机时长",
        },
    )
    scatter_fig.update_layout(margin=dict(l=0, r=20, t=10, b=0))
    st.plotly_chart(scatter_fig, use_container_width=True)
    st.caption("越靠右上且气泡越大的设备，往往同时具备高待机占比、高成本和较长待机时长，更值得纳入重点治理。")

st.markdown("### 分组特征对比")
feature_map = {
    "_standby_intensity_index": "待机强度",
    "_utilization_efficiency_index": "利用效率",
    "_standby_waste_ratio": "待机占比",
    "_governance_difficulty_index": "治理难度",
}
radar_df = df.groupby("_cluster_label")[list(feature_map.keys())].mean().reset_index()
if radar_df.empty:
    st.info("当前数据不足以展示分组特征。")
else:
    radar_melt = radar_df.melt(
        id_vars="_cluster_label",
        var_name="feature_name",
        value_name="feature_value",
    )
    radar_melt["feature_name"] = radar_melt["feature_name"].map(feature_map)
    radar_fig = px.line_polar(
        radar_melt,
        r="feature_value",
        theta="feature_name",
        color="_cluster_label",
        line_close=True,
    )
    radar_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(radar_fig, use_container_width=True)
    st.caption("雷达图适合比较不同设备分组的共性差异，例如哪一组待机强度更高、哪一组治理难度更大。")

st.markdown("### 分组说明与典型设备")
cluster_summary = (
    df.groupby("_cluster_label")
    .agg(
        设备数=("_device_name", "count"),
        年待机耗电量=("_annual_standby_energy_kwh", "sum"),
        平均待机占比=("_standby_waste_ratio", "mean"),
        平均治理难度=("_governance_difficulty_index", "mean"),
    )
    .reset_index()
    .rename(columns={"_cluster_label": "设备分组"})
)
cluster_desc = (
    df[["_cluster_label", "_cluster_description"]]
    .drop_duplicates()
    .rename(columns={"_cluster_label": "设备分组", "_cluster_description": "分组说明"})
)
cluster_summary = cluster_summary.merge(cluster_desc, on="设备分组", how="left")
st.dataframe(cluster_summary, use_container_width=True)

sample_df = df[
    ["_device_name", "_cluster_label", "_standby_waste_ratio", "_utilization_efficiency_index"]
].rename(
    columns={
        "_device_name": "设备名称",
        "_cluster_label": "设备分组",
        "_standby_waste_ratio": "待机占比",
        "_utilization_efficiency_index": "利用效率",
    }
)
st.dataframe(sample_df.head(10), use_container_width=True)

cluster_count = int(df["_cluster_label"].nunique())
largest_cluster = cluster_count_df.iloc[0]["cluster_label"] if not cluster_count_df.empty else ""
largest_cluster_size = int(cluster_count_df.iloc[0]["device_count"]) if not cluster_count_df.empty else 0
highest_waste_cluster = (
    cluster_summary.sort_values("年待机耗电量", ascending=False).iloc[0]["设备分组"]
    if not cluster_summary.empty
    else ""
)

summary_lines = [
    f"当前样本共形成 {cluster_count} 个设备分组，其中“{largest_cluster}”数量最多，共 {largest_cluster_size} 台。"
    if largest_cluster
    else "当前样本尚未形成稳定的设备分组。",
    f"按年待机耗电量看，“{highest_waste_cluster}”是最需要重点分析的分组。"
    if highest_waste_cluster
    else "当前无法判断哪个分组的待机耗电压力更高。",
    "分组结果适合与优先级评估结合使用：先识别问题分组，再从组内挑选优先治理设备。",
]
render_result_summary(summary_lines)

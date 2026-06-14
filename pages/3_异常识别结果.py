import plotly.express as px
import streamlit as st

from src.page_utils import numeric_series, render_page_intro, render_result_summary, text_series

st.set_page_config(page_title="异常识别结果", layout="wide")

render_page_intro(
    "异常识别结果",
    "识别偏离常规用能轮廓的设备，并给出异常分数和原因说明。",
    "优先观察左侧散点图中待机占比高、异常分数高的设备，再查看右侧排行和下方异常清单。",
    "异常识别有助于快速锁定高浪费或使用行为异常的设备，为现场复核和重点治理提供依据。",
)

if "master_data" not in st.session_state or st.session_state["master_data"].empty:
    st.warning("请先在“数据接入与设备台账”页面完成分析。")
    st.stop()

df = st.session_state["master_data"].copy()
df["_device_name"] = text_series(df, "device_name", "未命名设备")
df["_anomaly_level"] = text_series(df, "anomaly_level", "未评级")
df["_anomaly_reason"] = text_series(df, "anomaly_reason", "暂无说明")
df["_anomaly_score"] = numeric_series(df, "anomaly_score")
df["_standby_waste_ratio"] = numeric_series(df, "standby_waste_ratio")
df["_annual_standby_energy_kwh"] = numeric_series(df, "annual_standby_energy_kwh")

col_left, col_right = st.columns([1.6, 1])
with col_left:
    st.markdown("### 异常分布图")
    scatter_fig = px.scatter(
        df,
        x="_standby_waste_ratio",
        y="_anomaly_score",
        color="_anomaly_level",
        size="_annual_standby_energy_kwh",
        hover_name="_device_name",
        labels={
            "_standby_waste_ratio": "待机占比",
            "_anomaly_score": "异常分数",
            "_anomaly_level": "异常等级",
            "_annual_standby_energy_kwh": "年待机耗电量 (kWh)",
        },
        color_discrete_map={"高": "#B42318", "中": "#F79009", "低": "#98A2B3", "未评级": "#98A2B3"},
    )
    scatter_fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(scatter_fig, use_container_width=True)
    st.caption("右上区域的设备通常同时具备较高待机占比和较高异常分数，是优先复核的重点对象。")

with col_right:
    st.markdown("### 异常设备排行")
    ranking_df = df.sort_values("_anomaly_score", ascending=False).head(10)
    if ranking_df.empty or ranking_df["_anomaly_score"].max() <= 0:
        st.info("当前样本未形成明显的异常分层。")
    else:
        fig = px.bar(
            ranking_df.sort_values("_anomaly_score", ascending=True),
            x="_anomaly_score",
            y="_device_name",
            orientation="h",
            color="_anomaly_level",
            labels={
                "_anomaly_score": "异常分数",
                "_device_name": "设备名称",
                "_anomaly_level": "异常等级",
            },
            color_discrete_map={"高": "#B42318", "中": "#F79009", "低": "#98A2B3", "未评级": "#98A2B3"},
        )
        fig.update_layout(margin=dict(l=0, r=20, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("分数越高表示设备越偏离同类对象的常规用能轮廓，适合优先安排实地排查。")

st.markdown("### 异常清单")
show_df = (
    df[df["_anomaly_level"].isin(["高", "中"])]
    [["_device_name", "_anomaly_level", "_anomaly_score", "_anomaly_reason"]]
    .rename(
        columns={
            "_device_name": "设备名称",
            "_anomaly_level": "异常等级",
            "_anomaly_score": "异常分数",
            "_anomaly_reason": "异常原因",
        }
    )
    .sort_values("异常分数", ascending=False)
)
if show_df.empty:
    st.info("当前样本中未识别出中高等级异常设备。")
else:
    st.dataframe(show_df, use_container_width=True)

anomaly_count = int(df["_anomaly_level"].isin(["高", "中"]).sum())
top_device = df.sort_values("_anomaly_score", ascending=False).iloc[0]["_device_name"] if not df.empty else ""
top_reason = df.sort_values("_anomaly_score", ascending=False).iloc[0]["_anomaly_reason"] if not df.empty else ""

summary_lines = [
    f"本次识别出 {anomaly_count} 台中高等级异常设备，占全部样本的 {anomaly_count / len(df):.1%}。"
    if len(df) > 0
    else "当前无可分析样本。",
    f"异常分数最高的设备为 {top_device}，其主要原因是：{top_reason}。"
    if top_device and top_reason
    else "当前没有可供说明的异常原因。",
    "异常识别结果适合与待机耗电排行、优先级排序结合使用，以判断哪些设备既异常又值得优先治理。",
]
render_result_summary(summary_lines)

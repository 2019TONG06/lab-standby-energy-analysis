import plotly.express as px
import streamlit as st

from src.page_utils import (
    PRIORITY_COLOR_MAP,
    PRIORITY_ORDER,
    numeric_series,
    render_page_intro,
    render_result_summary,
    text_series,
)

st.set_page_config(page_title="优先级评估", layout="wide")

render_page_intro(
    "优先级评估",
    "结合治理收益、待机浪费、异常表现和实施难度，对设备进行排序和分级。",
    "先看排序图，再看类别分布，最后查看明细表中的排序依据与原因说明。",
    "本页用于回答“先治哪些设备更划算、更稳妥”，便于安排分批治理计划。",
)

if "master_data" not in st.session_state or st.session_state["master_data"].empty:
    st.warning("请先在“数据接入与设备台账”页面完成分析。")
    st.stop()

df = st.session_state["master_data"].copy()
df["_device_name"] = text_series(df, "device_name", "未命名设备")
df["_category"] = text_series(df, "category", "未标注类别")
df["_priority_level"] = text_series(df, "governance_priority_level", "未分级")
df["_priority_score"] = numeric_series(df, "governance_priority_score")
df["_priority_rank"] = numeric_series(df, "governance_priority_rank")
df["_priority_reason"] = text_series(df, "priority_reason", "暂无说明")

top_col, dist_col = st.columns([1.6, 1])

with top_col:
    st.markdown("### 优先级排序图")
    top_df = df.sort_values("_priority_score", ascending=False).head(15)
    if top_df.empty or top_df["_priority_score"].max() <= 0:
        st.info("当前数据不足以形成稳定的优先级排序。")
    else:
        fig = px.bar(
            top_df.sort_values("_priority_score", ascending=True),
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
        st.caption("排序越靠前，说明其治理收益更高、问题更突出或治理阻力相对较低，适合进入首批治理名单。")

with dist_col:
    st.markdown("### 优先级分布")
    level_count_df = (
        df["_priority_level"]
        .value_counts()
        .reindex(PRIORITY_ORDER, fill_value=0)
        .rename_axis("priority_level")
        .reset_index(name="device_count")
    )
    fig = px.bar(
        level_count_df,
        x="priority_level",
        y="device_count",
        labels={"priority_level": "优先级", "device_count": "设备数"},
        color="priority_level",
        color_discrete_map=PRIORITY_COLOR_MAP,
        category_orders={"priority_level": PRIORITY_ORDER},
    )
    fig.update_layout(margin=dict(l=0, r=20, t=10, b=0), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("分布图有助于说明样本中高优先级设备的占比，以及治理任务是集中突破还是逐步推进。")

st.markdown("### 类别维度分布")
category_dist_df = (
    df.groupby(["_category", "_priority_level"])
    .size()
    .reset_index(name="device_count")
)
fig = px.bar(
    category_dist_df,
    x="_category",
    y="device_count",
    color="_priority_level",
    barmode="stack",
    labels={"_category": "设备类别", "device_count": "设备数", "_priority_level": "优先级"},
    color_discrete_map=PRIORITY_COLOR_MAP,
    category_orders={"_priority_level": PRIORITY_ORDER},
)
fig.update_layout(margin=dict(l=0, r=20, t=10, b=0))
st.plotly_chart(fig, use_container_width=True)
st.caption("类别维度分布便于说明高优先级设备主要集中在哪些设备类别，为后续治理资源配置提供依据。")

st.markdown("### 优先级明细")
detail_df = (
    df[["_priority_rank", "_device_name", "_priority_score", "_priority_level", "_priority_reason"]]
    .rename(
        columns={
            "_priority_rank": "排序",
            "_device_name": "设备名称",
            "_priority_score": "优先级得分",
            "_priority_level": "优先级",
            "_priority_reason": "排序依据",
        }
    )
    .sort_values(["排序", "优先级得分"], ascending=[True, False])
)
st.dataframe(detail_df, use_container_width=True)

top_device = top_df.iloc[0]["_device_name"] if not top_df.empty else ""
high_priority_count = int(df["_priority_level"].str.contains("一级", na=False).sum())

summary_lines = [
    f"本次优先级评估中共有 {high_priority_count} 台设备进入一级优先治理序列。"
    if high_priority_count
    else "当前样本中没有进入一级优先治理序列的设备。",
    f"排序首位的设备为 {top_device}，可作为首批治理对象。"
    if top_device
    else "当前没有可直接推荐的首位治理对象。",
    "建议将本页结果与异常识别、设备分组页面结合阅读，以避免只看分数而忽略具体场景差异。",
]
render_result_summary(summary_lines)

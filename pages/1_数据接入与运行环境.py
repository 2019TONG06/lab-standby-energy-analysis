import pandas as pd
import plotly.express as px
import streamlit as st

from src.page_utils import render_page_intro, render_result_summary, text_series
from src.utils import get_sample_data_path, validate_dataframe

st.set_page_config(page_title="数据接入与设备台账", layout="wide")

render_page_intro(
    "数据接入与设备台账",
    "导入设备台账，完成字段校验、样本预览，并生成后续分析所需的基础数据。",
    "先确认设备数、类别数和场所数，再检查表格预览和下方分布图，最后执行分析流程。",
    "这是后续能耗测算、异常识别、分组分析和优先级评估的起点，数据质量会直接影响结论可靠性。",
)


def load_dataframe(df: pd.DataFrame) -> None:
    valid, message = validate_dataframe(df)
    if not valid:
        st.error(message)
        return
    st.session_state["raw_data"] = df.copy()
    st.session_state.pop("master_data", None)
    st.success(f"{message}，当前已载入 {len(df)} 条设备记录。")


source_col, upload_col = st.columns(2)
with source_col:
    if st.button("加载内置样例数据", type="primary", use_container_width=True):
        sample_df = pd.read_csv(get_sample_data_path())
        load_dataframe(sample_df)

with upload_col:
    uploaded_file = st.file_uploader("上传设备台账 CSV", type=["csv"])
    if uploaded_file is not None:
        try:
            upload_df = pd.read_csv(uploaded_file)
            load_dataframe(upload_df)
        except Exception as exc:
            st.error(f"CSV 读取失败：{exc}")

if "raw_data" not in st.session_state or st.session_state["raw_data"].empty:
    render_result_summary(
        [
            "当前尚未载入设备台账，建议先加载内置样例或上传符合字段要求的 CSV 文件。",
            "完成数据接入后，本页会展示台账概况，并可一键生成后续页面所需分析结果。",
        ]
    )
    st.stop()

raw_df = st.session_state["raw_data"]
valid, message = validate_dataframe(raw_df)
if not valid:
    st.error(message)
    st.stop()

category_count = raw_df["category"].nunique() if "category" in raw_df.columns else 0
location_count = raw_df["location"].nunique() if "location" in raw_df.columns else 0
standby_yes = int(text_series(raw_df, "night_standby", "No").str.lower().eq("yes").sum())
device_total = len(raw_df)

m1, m2, m3, m4 = st.columns(4)
m1.metric("设备记录数", f"{device_total} 条")
m2.metric("设备类别数", f"{category_count} 类")
m3.metric("场所数", f"{location_count} 处")
m4.metric("标记夜间待机设备", f"{standby_yes} 台")

st.markdown("### 台账预览")
st.dataframe(raw_df.head(20), use_container_width=True)

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    if "category" in raw_df.columns:
        category_df = (
            raw_df["category"]
            .fillna("未标注类别")
            .value_counts()
            .rename_axis("category")
            .reset_index(name="device_count")
        )
        fig = px.bar(
            category_df,
            x="device_count",
            y="category",
            orientation="h",
            labels={"device_count": "设备数", "category": "设备类别"},
            color="device_count",
            color_continuous_scale="Blues",
        )
        fig.update_layout(margin=dict(l=0, r=20, t=10, b=0), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("设备类别分布有助于判断样本覆盖是否均衡，避免后续结论被少数类别主导。")

with chart_col2:
    if "location" in raw_df.columns:
        location_df = (
            raw_df["location"]
            .fillna("未标注场所")
            .value_counts()
            .rename_axis("location")
            .reset_index(name="device_count")
        )
        fig = px.bar(
            location_df,
            x="location",
            y="device_count",
            labels={"location": "场所", "device_count": "设备数"},
            color="device_count",
            color_continuous_scale="Greens",
        )
        fig.update_layout(margin=dict(l=0, r=20, t=10, b=0), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("场所分布可用于检查样本是否覆盖实验室、机房、办公室等主要用能场景。")

if st.button("执行测算与分析", use_container_width=True):
    try:
        from src.pipeline import run_full_pipeline

        with st.spinner("正在执行能耗测算、异常识别、设备分组和优先级评估..."):
            st.session_state["master_data"] = run_full_pipeline(raw_df)
        st.success("分析结果已生成，可继续查看“系统总览”及后续页面。")
    except Exception as exc:
        st.error(f"分析执行失败：{exc}")

summary_lines = [
    f"当前台账共载入 {device_total} 条设备记录，覆盖 {category_count} 类设备和 {location_count} 个场所。",
    f"其中标记为夜间待机的设备有 {standby_yes} 台，这部分对象通常是后续待机能耗分析的重点。",
]
if "master_data" in st.session_state and not st.session_state["master_data"].empty:
    summary_lines.append("后续分析结果已生成，可以直接进入系统总览、异常识别和方案比较页面继续查看。")
else:
    summary_lines.append("如需继续展示，请点击“执行测算与分析”生成后续页面所需结果。")

render_result_summary(summary_lines)

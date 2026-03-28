from __future__ import annotations

import pandas as pd
import streamlit as st

PRIORITY_ORDER = [
    "🔴 一级优先治理",
    "🟠 二级优先治理",
    "🟡 三级常规治理",
    "🟢 观察对象",
    "🟢 观察维稳",
    "未分级",
]

PRIORITY_COLOR_MAP = {
    "🔴 一级优先治理": "#C2410C",
    "🟠 二级优先治理": "#F59E0B",
    "🟡 三级常规治理": "#2563EB",
    "🟢 观察对象": "#059669",
    "🟢 观察维稳": "#059669",
    "未分级": "#94A3B8",
}


def apply_global_styles() -> None:
    st.markdown(
        """
        <style>
        html {
            font-size: 22px;
        }
        body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            font-size: 1.18rem !important;
        }
        [data-testid="stSidebar"] {
            font-size: 1.18rem !important;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            font-size: 1.55rem !important;
        }
        [data-testid="stSidebar"] .stMarkdown p,
        [data-testid="stSidebar"] .stMarkdown li,
        [data-testid="stSidebar"] .stMarkdown div,
        [data-testid="stSidebar"] a {
            font-size: 1.22rem !important;
            line-height: 1.8 !important;
        }
        h1 {
            font-size: 2.9rem !important;
            line-height: 1.25 !important;
        }
        h2 {
            font-size: 2.15rem !important;
            line-height: 1.35 !important;
        }
        h3 {
            font-size: 1.65rem !important;
            line-height: 1.45 !important;
        }
        p, li, label, .stCaption, .stMarkdown, .stText, .stAlert, .st-emotion-cache-10trblm, .st-emotion-cache-16idsys {
            font-size: 1.15rem !important;
            line-height: 1.85 !important;
        }
        [data-testid="stMetricLabel"] {
            font-size: 1.15rem !important;
        }
        [data-testid="stMetricValue"] {
            font-size: 2.15rem !important;
            line-height: 1.2 !important;
        }
        [data-testid="stMetricDelta"] {
            font-size: 1.05rem !important;
        }
        .stButton button, .stDownloadButton button {
            font-size: 1.15rem !important;
            padding-top: 0.8rem !important;
            padding-bottom: 0.8rem !important;
        }
        .stDataFrame, .stTable, [data-testid="stDataFrame"], [data-testid="stTable"] {
            font-size: 1.08rem !important;
        }
        .stSelectbox label, .stFileUploader label {
            font-size: 1.15rem !important;
        }
        .stTabs [data-baseweb="tab"] {
            font-size: 1.12rem !important;
        }
        .stExpander summary {
            font-size: 1.15rem !important;
        }
        .js-plotly-plot .plotly .gtitle,
        .js-plotly-plot .plotly .xtitle,
        .js-plotly-plot .plotly .ytitle,
        .js-plotly-plot .plotly .legendtext,
        .js-plotly-plot .plotly .xtick text,
        .js-plotly-plot .plotly .ytick text {
            font-size: 18px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_navigation() -> None:
    apply_global_styles()
    st.markdown(
        """
        <style>
        [data-testid="stSidebarNav"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("### 页面导航")
        st.page_link("pages/1_数据接入与运行环境.py", label="1. 数据接入与设备台账")
        st.page_link("pages/2_设备级能耗孪生测算.py", label="2. 系统总览")
        st.page_link("pages/3_孤立网络异常诊断分析.py", label="3. 异常识别结果")
        st.page_link("pages/4_自适应群组画像研判.py", label="4. 设备分组分析")
        st.page_link("pages/5_多目标治理优先级决策.py", label="5. 优先级评估")
        st.page_link("pages/6_兵棋策略仿真与ROI评估.py", label="6. 治理方案比较与收益评估")
        st.page_link("pages/7_系统结论归档与产物导出.py", label="7. 报告导出")


def has_columns(df: pd.DataFrame, columns: list[str]) -> bool:
    return df is not None and not df.empty and all(column in df.columns for column in columns)


def numeric_series(df: pd.DataFrame, column: str, default: float = 0.0) -> pd.Series:
    if df is None or df.empty:
        return pd.Series(dtype="float64")
    if column not in df.columns:
        return pd.Series([default] * len(df), index=df.index, dtype="float64")
    return pd.to_numeric(df[column], errors="coerce").fillna(default)


def text_series(df: pd.DataFrame, column: str, default: str = "未提供") -> pd.Series:
    if df is None or df.empty:
        return pd.Series(dtype="object")
    if column not in df.columns:
        return pd.Series([default] * len(df), index=df.index, dtype="object")
    return df[column].fillna(default).astype(str)


def safe_sum(df: pd.DataFrame, column: str) -> float:
    series = numeric_series(df, column)
    return float(series.sum()) if not series.empty else 0.0


def safe_ratio(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def contains_count(series: pd.Series, keyword: str) -> int:
    if series is None or series.empty:
        return 0
    return int(series.astype(str).str.contains(keyword, na=False).sum())


def compute_core_metrics(df: pd.DataFrame) -> dict:
    total_energy = safe_sum(df, "annual_total_energy_kwh")
    standby_energy = safe_sum(df, "annual_standby_energy_kwh")
    potential_saving_cost = safe_sum(df, "potential_saving_cost")
    retrofit_cost = safe_sum(df, "estimated_retrofit_cost")

    return {
        "total_devices": int(len(df)) if df is not None else 0,
        "total_energy_kwh": total_energy,
        "standby_energy_kwh": standby_energy,
        "standby_ratio": safe_ratio(standby_energy, total_energy),
        "high_priority_devices": contains_count(
            text_series(df, "governance_priority_level", "未分级"),
            "一级",
        ),
        "governance_potential_kwh": safe_sum(df, "potential_saving_kwh"),
        "saving_cost": potential_saving_cost,
        "reduction_kg": safe_sum(df, "potential_reduction_kg"),
        "retrofit_cost": retrofit_cost,
        "payback_months": (
            retrofit_cost / (potential_saving_cost / 12.0)
            if potential_saving_cost > 0
            else None
        ),
        "annual_cost": safe_sum(df, "annual_electricity_cost"),
        "annual_carbon_kg": safe_sum(df, "annual_carbon_emission_kg"),
    }


def top_item_name(df: pd.DataFrame, value_column: str, name_column: str = "device_name") -> str:
    if df is None or df.empty or value_column not in df.columns:
        return ""
    temp_df = df.copy()
    temp_df["_value"] = numeric_series(temp_df, value_column)
    temp_df["_name"] = text_series(temp_df, name_column, "未命名设备")
    if temp_df["_value"].max() <= 0:
        return ""
    return str(temp_df.sort_values("_value", ascending=False).iloc[0]["_name"])


def top_group_name(df: pd.DataFrame, group_column: str, value_column: str) -> str:
    if df is None or df.empty or group_column not in df.columns:
        return ""
    temp_df = df.copy()
    temp_df["_group"] = text_series(temp_df, group_column, "未分组")
    temp_df["_value"] = numeric_series(temp_df, value_column)
    group_sum = temp_df.groupby("_group")["_value"].sum()
    if group_sum.empty or group_sum.max() <= 0:
        return ""
    return str(group_sum.idxmax())


def render_page_intro(title: str, what: str, how: str, why: str) -> None:
    render_sidebar_navigation()
    st.title(title)
    st.markdown("### 本页说明")
    st.markdown(
        f"- 该页做什么：{what}\n"
        f"- 如何阅读本页结果：{how}\n"
        f"- 对治理分析的意义：{why}"
    )


def render_result_summary(lines: list[str], title: str = "结果摘要") -> None:
    st.write("---")
    st.markdown(f"### {title}")
    valid_lines = [line for line in lines if line]
    if not valid_lines:
        st.write("当前数据不足以形成稳定结论。")
        return
    for line in valid_lines:
        st.write(f"- {line}")

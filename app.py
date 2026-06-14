import pandas as pd
import streamlit as st

from src.page_utils import (
    apply_global_styles,
    compute_core_metrics,
    render_result_summary,
    render_sidebar_navigation,
)
from src.utils import get_sample_data_path, validate_dataframe

st.set_page_config(
    page_title="实验室待机能耗分析系统",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_styles()

st.markdown(
    """
    <style>
    .hero-wrap {
        padding: 0.5rem 0 1.5rem 0;
    }
    .hero-title {
        font-size: 3.35rem;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.2;
        margin-bottom: 0.8rem;
    }
    .hero-subtitle {
        font-size: 1.32rem;
        color: #475569;
        margin-bottom: 1.4rem;
        max-width: 980px;
        line-height: 1.8;
    }
    .section-card {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
        border: 1px solid #D9E2EC;
        border-left: 4px solid #1D4ED8;
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        margin-bottom: 1rem;
        min-height: 210px;
    }
    .section-card h3 {
        margin: 0 0 0.7rem 0;
        font-size: 1.45rem;
        color: #0F172A;
    }
    .section-card p, .section-card li {
        color: #334155;
        font-size: 1.12rem;
        line-height: 1.85;
    }
    .section-card ul {
        padding-left: 1.2rem;
        margin-bottom: 0;
    }
    .status-box {
        background: #0F172A;
        border-radius: 12px;
        padding: 1.15rem 1.35rem;
        color: #E2E8F0;
        margin-bottom: 1rem;
        font-size: 1.15rem;
        line-height: 1.8;
    }
    .status-box strong {
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

render_sidebar_navigation()

st.markdown(
    """
    <div class="hero-wrap">
        <div class="hero-title">高校实验室待机能耗分析与治理评估系统</div>
        <div class="hero-subtitle">
            本系统面向高校实验室常见设备的待机能耗问题，围绕“测算、识别、排序、比较、导出”形成完整展示链路，
            用于场景分析、设备筛查与治理方案论证。
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

action_col, status_col = st.columns([1, 1.7])
with action_col:
    if st.button("加载内置样例并生成演示结果", type="primary", use_container_width=True):
        try:
            raw_df = pd.read_csv(get_sample_data_path())
            valid, message = validate_dataframe(raw_df)
            if not valid:
                st.error(message)
            else:
                from src.pipeline import run_full_pipeline

                with st.spinner("正在生成演示结果..."):
                    st.session_state["raw_data"] = raw_df
                    st.session_state["master_data"] = run_full_pipeline(raw_df)
                st.success("样例数据已加载，可直接进入各页面查看结果。")
        except Exception as exc:
            st.error(f"演示数据生成失败：{exc}")

with status_col:
    if "master_data" in st.session_state and not st.session_state["master_data"].empty:
        metrics = compute_core_metrics(st.session_state["master_data"])
        st.markdown(
            (
                "<div class='status-box'><strong>当前展示状态：</strong>"
                f" 已载入 {metrics['total_devices']} 台设备的分析结果，"
                f"年待机耗电量 {metrics['standby_energy_kwh']:,.0f} kWh，"
                f"预计可节省电费 {metrics['saving_cost']:,.0f} 元/年。"
                "</div>"
            ),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            (
                "<div class='status-box'><strong>当前展示状态：</strong>"
                " 尚未载入分析结果。可先使用内置样例快速演示，或前往“数据接入与设备台账”页面上传 CSV 数据。"
                "</div>"
            ),
            unsafe_allow_html=True,
        )

if "master_data" in st.session_state and not st.session_state["master_data"].empty:
    metrics = compute_core_metrics(st.session_state["master_data"])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("总设备数", f"{metrics['total_devices']} 台")
    m2.metric("年待机耗电量", f"{metrics['standby_energy_kwh']:,.0f} kWh")
    m3.metric("高优先级设备数", f"{metrics['high_priority_devices']} 台")
    m4.metric("预计减少碳排放", f"{metrics['reduction_kg']:,.0f} kg")

left_col, right_col = st.columns(2)

with left_col:
    st.markdown(
        """
        <div class="section-card">
            <h3>项目背景</h3>
            <p>高校实验室设备类型多、分布散、运行节奏不一致。许多设备在夜间、周末和低利用时段长期处于待机状态，
            虽然单台功率不高，但叠加后会形成可观的能源浪费和电费支出。</p>
        </div>
        <div class="section-card">
            <h3>现实问题</h3>
            <ul>
                <li>后勤总表能看到总电量，但很难定位到具体设备。</li>
                <li>简单拉闸可能影响服务器、培养箱、精密实验设备等刚需对象。</li>
                <li>经费有限时，需要先找出“治理收益高、风险较低”的设备。</li>
            </ul>
        </div>
        <div class="section-card">
            <h3>研究目标</h3>
            <ul>
                <li>测算实验室常见设备的年总耗电量和年待机耗电量。</li>
                <li>识别高浪费设备、异常设备和优先治理对象。</li>
                <li>比较不同治理方案的节能收益、成本和回本周期。</li>
            </ul>
        </div>
        <div class="section-card">
            <h3>数据来源</h3>
            <ul>
                <li>设备基础台账：设备名称、类别、场所、数量、使用年限。</li>
                <li>运行参数：额定功率、待机功率、日使用时长、周使用天数。</li>
                <li>管理条件：是否夜间待机、是否支持自动关机、备注信息。</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right_col:
    st.markdown(
        """
        <div class="section-card">
            <h3>分析流程</h3>
            <ul>
                <li>数据接入与字段校验</li>
                <li>设备级能耗测算</li>
                <li>异常识别与设备分组</li>
                <li>优先级评估</li>
                <li>治理方案比较与报告导出</li>
            </ul>
        </div>
        <div class="section-card">
            <h3>主要方法</h3>
            <ul>
                <li>基于设备功率和运行时长测算年总耗电量、年待机耗电量和成本。</li>
                <li>使用 IsolationForest 识别偏离常规用能轮廓的设备。</li>
                <li>使用 KMeans 对设备进行分组，便于观察不同设备群体的共性。</li>
                <li>使用熵权法与 TOPSIS 对治理对象进行排序。</li>
            </ul>
        </div>
        <div class="section-card">
            <h3>应用场景</h3>
            <ul>
                <li>高校实验室、机房、办公室和公共教学场所。</li>
                <li>待机设备数量多、人工巡检成本高的校内场景。</li>
                <li>需要在安全与节能之间进行平衡决策的设备管理场景。</li>
            </ul>
        </div>
        <div class="section-card">
            <h3>节能与减排效果</h3>
            <p>
                系统将治理潜力、电费节约、碳减排和改造成本放在同一框架下展示。
                若已载入数据，本页上方指标将直接给出当前样本的测算结果；若尚未载入数据，
                可先使用内置样例查看完整展示效果。
            </p>
        </div>
    """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="section-card">
        <h3>适用范围与局限性</h3>
        <p>
            本系统适用于具备设备台账和基本运行参数的高校场景，尤其适合用来做待机能耗摸底、重点设备筛查与方案比较。
            目前的结果主要基于台账参数和规则化假设进行测算，若缺少实测功率、季节性负荷或更细粒度时序数据，
            结果应作为治理研判依据，而非替代现场复核。
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

summary_lines = [
    "首页用于说明项目背景、目标、方法、适用范围以及建议的展示顺序。",
    "如果已经载入数据，页面顶部会同步显示核心测算结果，便于快速了解当前样本的主要结论。",
    "若尚未载入数据，可先使用内置样例或前往“数据接入与设备台账”页面开始分析。",
]
render_result_summary(summary_lines)

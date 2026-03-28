import os
import pandas as pd

def export_to_excel(df: pd.DataFrame, file_path: str):
    """
    将分析结果导出为 Excel 文件
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    df.to_excel(file_path, index=False)
    return file_path

def generate_markdown_report(df: pd.DataFrame) -> str:
    """
    生成降本增效的 Markdown 报告摘要
    """
    total_energy = df['annual_total_energy_kwh'].sum()
    total_standby = df['annual_standby_energy_kwh'].sum()
    saving_kwh = df['potential_saving_kwh'].sum()
    saving_cost = df['potential_saving_cost'].sum()
    reduction_c = df['potential_reduction_kg'].sum()
    
    md_content = f"""# 高校设备能耗诊断报告

## 1. 总体概况
- **总设备数**：{len(df)} 台
- **年度总能耗**：{total_energy:,.2f} kWh
- **年度待机能耗**：{total_standby:,.2f} kWh
- **整体待机浪费占比**：{total_standby/(total_energy + 1e-9):.2%}

## 2. 节能减排潜力
通过系统智能推荐的策略（如夜间断电、智能插座调度、老旧设备更替等），预计可实现以下节能环保效益：
- **预计年节省电量**：⚡ {saving_kwh:,.2f} kWh
- **预计年节约电费**：💰 {saving_cost:,.2f} 元
- **预计年减少碳排**：🌱 {reduction_c:,.2f} kg CO2

## 3. 优先执行策略
建议优先对 `priority_level == '高'` 的设备实施智能断电管控，这是投入产出比最高的举措！
"""
    return md_content

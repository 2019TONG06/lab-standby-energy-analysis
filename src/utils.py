import os
import pandas as pd
from typing import Tuple
from src.config import REQUIRED_COLUMNS

def get_project_root() -> str:
    """获取项目根目录绝对路径，避免路径硬编码带来的错误"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_sample_data_path() -> str:
    """获取样例数据的绝对路径"""
    return os.path.join(get_project_root(), "data", "sample_devices.csv")

def validate_dataframe(df: pd.DataFrame) -> Tuple[bool, str]:
    """验证数据表格式及内容，防止空数据和字段混用崩溃"""
    if df is None or df.empty:
        return False, "数据表为空，请检查数据源！"
    
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        return False, f"数据格式错误，缺少必需的字段: {', '.join(missing_cols)}"
        
    return True, "验证通过"

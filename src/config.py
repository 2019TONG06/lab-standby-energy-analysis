# 全局配置参数

# 电费单价 (元/kWh)
ELECTRICITY_PRICE = 0.8

# 碳排放因子 (kgCO2/kWh)
CARBON_FACTOR = 0.785

# 一年按多少周计算
WEEKS_PER_YEAR = 52

# 定义设备数据必须包含的字段
REQUIRED_COLUMNS = [
    "device_id", "device_name", "category", "location", "quantity",
    "rated_power_w", "standby_power_w", "daily_use_hours", "weekly_use_days",
    "night_standby", "age_years", "auto_shutdown_supported", "remarks"
]

# 聚类使用的特征
CLUSTER_FEATURES = [
    "standby_power_w", "daily_use_hours", "annual_standby_energy_kwh",
    "standby_energy_ratio", "age_years"
]

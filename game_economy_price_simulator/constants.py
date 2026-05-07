"""模拟器常量配置"""

MAX_PRICE_CHANGE_RATIO = 0.1  # 每周期最大价格变动比例(±10%)
DEFAULT_SIMULATION_CYCLES = 20  # 默认模拟周期数
PRICE_DECIMAL_PLACES = 2  # 价格小数位数

# 稀有度系数 - 影响价格基础值和供需敏感度
RARITY_COEFFICIENTS = {
    "common": {"price_multiplier": 1.0, "sensitivity": 0.8},
    "uncommon": {"price_multiplier": 1.5, "sensitivity": 1.0},
    "rare": {"price_multiplier": 3.0, "sensitivity": 1.2},
    "epic": {"price_multiplier": 8.0, "sensitivity": 1.5},
    "legendary": {"price_multiplier": 20.0, "sensitivity": 2.0}
}

# 缺货状态相关配置
OUT_OF_STOCK_THRESHOLD = 0.0  # 缺货阈值
OUT_OF_STOCK_EXTRA_SENSITIVITY = 0.5  # 缺货时额外的价格敏感度加成

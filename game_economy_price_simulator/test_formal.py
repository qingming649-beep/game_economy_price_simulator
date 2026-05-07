"""
正式测试用例 - 验证价格模拟器规则

测试目标：
1. 供给大于需求时价格应该下降
2. 需求大于供给时价格应该上涨
3. 单周期涨跌幅不能超过配置里的上限(±10%)
4. 库存不能被扣成负数
5. 库存为0时要有明确的缺货原因

额外测试：
- 玩家净需求的影响
- 供需平衡时价格稳定
"""

from typing import Dict, List, Tuple
from item import Item
from simulator import EconomySimulator
from constants import MAX_PRICE_CHANGE_RATIO


class TestResult:
    """测试结果类"""
    
    def __init__(self, test_name: str):
        self.test_name = test_name
        self.passed: bool = True
        self.messages: List[str] = []
        self.details: Dict = {}
    
    def add_check(self, condition: bool, success_msg: str, fail_msg: str):
        """添加检查点"""
        if condition:
            self.messages.append(f"[通过] {success_msg}")
        else:
            self.messages.append(f"[失败] {fail_msg}")
            self.passed = False
    
    def add_detail(self, key: str, value):
        """添加详细数据"""
        self.details[key] = value


def print_test_result(result: TestResult):
    """打印测试结果"""
    status = "通过" if result.passed else "失败"
    status_icon = "✓" if result.passed else "✗"
    
    print(f"\n{'='*70}")
    print(f"{status_icon} 测试: {result.test_name} [{status}]")
    print(f"{'='*70}")
    
    for msg in result.messages:
        print(f"  {msg}")
    
    if result.details:
        print(f"\n  详细数据:")
        for key, value in result.details.items():
            print(f"    - {key}: {value}")


# ============================================================================
# 测试用例1: 供给大于需求时价格应该下降
# ============================================================================
def test_supply_exceeds_demand_price_down() -> TestResult:
    """
    测试用例1: 供给大于需求时价格应该下降
    
    设计思路：
    - 创建一个供给明显大于需求的道具
    - 系统产出 > 系统消耗
    - 供需比 > 1
    - 预期：价格应该下跌
    """
    result = TestResult("供给大于需求时价格应该下降")
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 创建测试道具：供给120，需求80 → 供需比=1.5（供给过剩50%）
    item = Item(
        item_id="test_supply_001",
        name="过剩道具",
        base_price=100.0,
        rarity="common",
        production_rate=120.0,  # 系统产出
        consumption_rate=80.0,   # 系统消耗
        initial_inventory=1000.0,
        player_net_demand=0.0    # 玩家交易平衡
    )
    
    simulator.add_item(item)
    
    # 记录初始价格
    initial_price = item.current_price
    
    # 运行1个周期
    result_cycle = simulator.run_cycle()
    item_data = result_cycle["items"]["test_supply_001"]
    
    # 计算预期
    supply_demand_ratio = item.calculate_supply_demand_ratio()
    result.add_detail("初始价格", f"{initial_price:.2f}")
    result.add_detail("最终价格", f"{item_data['new_price']:.2f}")
    result.add_detail("供需比", f"{supply_demand_ratio:.4f}")
    result.add_detail("价格变化", f"{item_data['price_change_ratio']:.2f}%")
    result.add_detail("调整原因", item_data['reason'])
    
    # 检查点1: 供需比 > 1
    result.add_check(
        supply_demand_ratio > 1.0,
        f"供需比={supply_demand_ratio:.4f} > 1，确实供给过剩",
        f"供需比={supply_demand_ratio:.4f} 应该 > 1"
    )
    
    # 检查点2: 价格应该下降
    result.add_check(
        item_data['price_change_ratio'] < 0,
        f"价格从{initial_price:.2f}下跌到{item_data['new_price']:.2f}，符合预期",
        f"价格变化{item_data['price_change_ratio']:.2f}%，应该下跌"
    )
    
    # 检查点3: 调整原因应该包含"供给过剩"或"价格下跌"
    reason = item_data['reason']
    has_supply_keyword = "供给" in reason and ("过剩" in reason or "大于" in reason)
    has_down_keyword = "下跌" in reason
    result.add_check(
        has_supply_keyword or has_down_keyword,
        f"调整原因正确: {reason}",
        f"调整原因应该包含供给过剩相关描述，实际: {reason}"
    )
    
    return result


# ============================================================================
# 测试用例2: 需求大于供给时价格应该上涨
# ============================================================================
def test_demand_exceeds_supply_price_up() -> TestResult:
    """
    测试用例2: 需求大于供给时价格应该上涨
    
    设计思路：
    - 创建一个需求明显大于供给的道具
    - 系统产出 < 系统消耗
    - 供需比 < 1
    - 预期：价格应该上涨
    """
    result = TestResult("需求大于供给时价格应该上涨")
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 创建测试道具：供给80，需求120 → 供需比≈0.67（需求过剩）
    item = Item(
        item_id="test_demand_001",
        name="稀缺道具",
        base_price=100.0,
        rarity="common",
        production_rate=80.0,   # 系统产出
        consumption_rate=120.0,  # 系统消耗
        initial_inventory=1000.0,
        player_net_demand=0.0    # 玩家交易平衡
    )
    
    simulator.add_item(item)
    
    # 记录初始价格
    initial_price = item.current_price
    
    # 运行1个周期
    result_cycle = simulator.run_cycle()
    item_data = result_cycle["items"]["test_demand_001"]
    
    # 计算预期
    supply_demand_ratio = item.calculate_supply_demand_ratio()
    result.add_detail("初始价格", f"{initial_price:.2f}")
    result.add_detail("最终价格", f"{item_data['new_price']:.2f}")
    result.add_detail("供需比", f"{supply_demand_ratio:.4f}")
    result.add_detail("价格变化", f"{item_data['price_change_ratio']:.2f}%")
    result.add_detail("调整原因", item_data['reason'])
    
    # 检查点1: 供需比 < 1
    result.add_check(
        supply_demand_ratio < 1.0,
        f"供需比={supply_demand_ratio:.4f} < 1，确实需求过剩",
        f"供需比={supply_demand_ratio:.4f} 应该 < 1"
    )
    
    # 检查点2: 价格应该上涨
    result.add_check(
        item_data['price_change_ratio'] > 0,
        f"价格从{initial_price:.2f}上涨到{item_data['new_price']:.2f}，符合预期",
        f"价格变化{item_data['price_change_ratio']:.2f}%，应该上涨"
    )
    
    # 检查点3: 调整原因应该包含"需求"或"价格上涨"
    reason = item_data['reason']
    has_demand_keyword = "需求" in reason and ("大于" in reason or "旺盛" in reason)
    has_up_keyword = "上涨" in reason
    result.add_check(
        has_demand_keyword or has_up_keyword,
        f"调整原因正确: {reason}",
        f"调整原因应该包含需求相关描述，实际: {reason}"
    )
    
    return result


# ============================================================================
# 测试用例3: 单周期涨跌幅不能超过配置上限
# ============================================================================
def test_price_change_limit() -> TestResult:
    """
    测试用例3: 单周期涨跌幅不能超过配置里的上限(±10%)
    
    设计思路：
    - 创建一个供需极度不平衡的道具，使得理论涨跌幅远超10%
    - 预期：实际涨跌幅被限制在±10%以内
    """
    result = TestResult(f"单周期涨跌幅不能超过上限(±{MAX_PRICE_CHANGE_RATIO*100:.0f}%)")
    
    max_allowed_ratio = MAX_PRICE_CHANGE_RATIO * 100  # 转换为百分比
    
    # --- 测试涨幅限制 ---
    result.add_detail("配置上限", f"±{max_allowed_ratio:.0f}%")
    
    simulator_up = EconomySimulator()
    # 供给20，需求100 → 供需比=0.2，理论涨幅应该很大
    item_up = Item(
        item_id="test_limit_up",
        name="极度稀缺道具",
        base_price=100.0,
        rarity="common",
        production_rate=20.0,
        consumption_rate=100.0,
        initial_inventory=1000.0,
        player_net_demand=0.0
    )
    simulator_up.add_item(item_up)
    
    # 计算理论涨幅（不考虑限制）
    theoretical_ratio_up = item_up.calculate_supply_demand_ratio()
    theoretical_adjustment_up = (1.0 - theoretical_ratio_up) * item_up.get_rarity_sensitivity() * 100
    
    # 运行1个周期
    result_up = simulator_up.run_cycle()
    actual_change_up = result_up["items"]["test_limit_up"]["price_change_ratio"]
    
    result.add_detail("【涨幅测试】理论供需比", f"{theoretical_ratio_up:.4f}")
    result.add_detail("【涨幅测试】理论涨幅", f"{theoretical_adjustment_up:.2f}%")
    result.add_detail("【涨幅测试】实际涨幅", f"{actual_change_up:.2f}%")
    
    # 检查点1: 实际涨幅 ≤ 上限
    result.add_check(
        actual_change_up <= max_allowed_ratio + 0.01,  # 允许微小浮点误差
        f"实际涨幅{actual_change_up:.2f}% ≤ 上限{max_allowed_ratio:.0f}%，符合预期",
        f"实际涨幅{actual_change_up:.2f}% 超过上限{max_allowed_ratio:.0f}%"
    )
    
    # 检查点2: 应该被限制（理论涨幅 > 上限）
    result.add_check(
        theoretical_adjustment_up > max_allowed_ratio,
        f"理论涨幅{theoretical_adjustment_up:.2f}% > 上限{max_allowed_ratio:.0f}%，确实需要限制",
        f"理论涨幅{theoretical_adjustment_up:.2f}% 未超过上限，测试场景可能不够极端"
    )
    
    # 检查点3: 调整原因应该包含"限制"
    reason_up = result_up["items"]["test_limit_up"]["reason"]
    result.add_check(
        "限制" in reason_up,
        f"涨幅限制原因正确: {reason_up}",
        f"涨幅限制原因应该包含'限制'，实际: {reason_up}"
    )
    
    # --- 测试跌幅限制 ---
    simulator_down = EconomySimulator()
    # 供给100，需求20 → 供需比=5.0，理论跌幅应该很大
    item_down = Item(
        item_id="test_limit_down",
        name="极度过剩道具",
        base_price=100.0,
        rarity="common",
        production_rate=100.0,
        consumption_rate=20.0,
        initial_inventory=1000.0,
        player_net_demand=0.0
    )
    simulator_down.add_item(item_down)
    
    # 计算理论跌幅
    theoretical_ratio_down = item_down.calculate_supply_demand_ratio()
    theoretical_adjustment_down = (1.0 - theoretical_ratio_down) * item_down.get_rarity_sensitivity() * 100
    
    # 运行1个周期
    result_down = simulator_down.run_cycle()
    actual_change_down = result_down["items"]["test_limit_down"]["price_change_ratio"]
    
    result.add_detail("【跌幅测试】理论供需比", f"{theoretical_ratio_down:.4f}")
    result.add_detail("【跌幅测试】理论跌幅", f"{theoretical_adjustment_down:.2f}%")
    result.add_detail("【跌幅测试】实际跌幅", f"{actual_change_down:.2f}%")
    
    # 检查点4: 实际跌幅 ≥ -上限
    result.add_check(
        actual_change_down >= -max_allowed_ratio - 0.01,  # 允许微小浮点误差
        f"实际跌幅{actual_change_down:.2f}% ≥ -{max_allowed_ratio:.0f}%，符合预期",
        f"实际跌幅{actual_change_down:.2f}% 超过上限-{max_allowed_ratio:.0f}%"
    )
    
    # 检查点5: 应该被限制（理论跌幅 < -上限）
    result.add_check(
        theoretical_adjustment_down < -max_allowed_ratio,
        f"理论跌幅{theoretical_adjustment_down:.2f}% < -{max_allowed_ratio:.0f}%，确实需要限制",
        f"理论跌幅{theoretical_adjustment_down:.2f}% 未超过上限，测试场景可能不够极端"
    )
    
    # 检查点6: 调整原因应该包含"限制"
    reason_down = result_down["items"]["test_limit_down"]["reason"]
    result.add_check(
        "限制" in reason_down,
        f"跌幅限制原因正确: {reason_down}",
        f"跌幅限制原因应该包含'限制'，实际: {reason_down}"
    )
    
    return result


# ============================================================================
# 测试用例4: 库存不能被扣成负数
# ============================================================================
def test_inventory_not_negative() -> TestResult:
    """
    测试用例4: 库存不能被扣成负数
    
    设计思路：
    - 创建一个库存很少，但需求持续大于供给的道具
    - 运行多个周期，观察库存是否会变成负数
    - 预期：库存应该被限制在0及以上
    """
    result = TestResult("库存不能被扣成负数")
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 创建测试道具：初始库存只有30，每周期净减少15
    # 供给5，需求20 → 每周期净减少15
    # 预期：第1周期后库存=15，第2周期后库存=0，第3周期后库存=0（不会变负）
    item = Item(
        item_id="test_inventory_001",
        name="即将缺货道具",
        base_price=100.0,
        rarity="common",
        production_rate=5.0,   # 每周期产出5
        consumption_rate=20.0,  # 每周期消耗20
        initial_inventory=30.0,  # 初始库存30
        player_net_demand=0.0
    )
    
    simulator.add_item(item)
    
    result.add_detail("初始库存", f"{item.inventory:.0f}")
    result.add_detail("每周期净变化", f"{item.calculate_inventory_change():.0f}")
    
    # 运行3个周期
    for cycle in range(1, 4):
        result_cycle = simulator.run_cycle()
        item_data = result_cycle["items"]["test_inventory_001"]
        
        result.add_detail(
            f"周期{cycle}库存", 
            f"{item_data['new_inventory']:.0f} (变化: {item_data['inventory_change']:+.0f})"
        )
        
        # 检查点：每个周期结束后库存 ≥ 0
        result.add_check(
            item_data['new_inventory'] >= 0,
            f"周期{cycle}库存={item_data['new_inventory']:.0f} ≥ 0，符合预期",
            f"周期{cycle}库存={item_data['new_inventory']:.0f} < 0，应该限制为0"
        )
    
    # 检查最终状态
    final_status = item.get_status()
    result.add_detail("最终库存", f"{final_status['inventory']:.0f}")
    result.add_detail("是否缺货", final_status['is_out_of_stock'])
    
    # 检查点：第3周期后应该缺货
    result.add_check(
        final_status['is_out_of_stock'],
        "最终状态标记为缺货，符合预期",
        "最终状态应该标记为缺货"
    )
    
    return result


# ============================================================================
# 测试用例5: 库存为0时要有明确的缺货原因
# ============================================================================
def test_out_of_stock_reason() -> TestResult:
    """
    测试用例5: 库存为0时要有明确的缺货原因
    
    设计思路：
    - 创建一个库存为0且需求大于供给的道具
    - 预期：调整原因应该包含"[缺货]"标记
    """
    result = TestResult("库存为0时要有明确的缺货原因")
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 创建测试道具：库存为0，需求大于供给
    item = Item(
        item_id="test_oos_001",
        name="缺货道具",
        base_price=100.0,
        rarity="common",
        production_rate=10.0,   # 供给10
        consumption_rate=30.0,  # 需求30
        initial_inventory=0.0,  # 初始库存为0
        player_net_demand=0.0
    )
    
    simulator.add_item(item)
    
    # 验证初始状态
    initial_status = item.get_status()
    result.add_detail("初始库存", f"{initial_status['inventory']:.0f}")
    result.add_detail("初始供需比", f"{initial_status['supply_demand_ratio']:.4f}")
    result.add_detail("初始是否缺货", initial_status['is_out_of_stock'])
    
    # 检查点1: 初始状态应该缺货
    result.add_check(
        initial_status['is_out_of_stock'],
        "初始状态已标记为缺货",
        "初始状态应该标记为缺货（库存=0且需求>供给）"
    )
    
    # 运行1个周期
    result_cycle = simulator.run_cycle()
    item_data = result_cycle["items"]["test_oos_001"]
    
    result.add_detail("调整原因", item_data['reason'])
    result.add_detail("价格变化", f"{item_data['price_change_ratio']:.2f}%")
    
    # 检查点2: 调整原因应该包含"[缺货]"标记
    result.add_check(
        "[缺货]" in item_data['reason'],
        f"调整原因包含[缺货]标记: {item_data['reason']}",
        f"调整原因应该包含[缺货]标记，实际: {item_data['reason']}"
    )
    
    # 检查点3: 价格应该上涨（因为缺货且需求大于供给）
    result.add_check(
        item_data['price_change_ratio'] > 0,
        f"缺货时价格上涨{item_data['price_change_ratio']:.2f}%，符合预期",
        f"缺货且需求大于供给时价格应该上涨，实际变化{item_data['price_change_ratio']:.2f}%"
    )
    
    return result


# ============================================================================
# 测试用例6: 供需平衡时价格稳定
# ============================================================================
def test_supply_demand_balance() -> TestResult:
    """
    测试用例6: 供需平衡时价格稳定
    
    设计思路：
    - 创建一个供给等于需求的道具
    - 预期：价格保持稳定（变化极小或为0）
    """
    result = TestResult("供需平衡时价格稳定")
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 创建测试道具：供给=需求=100
    item = Item(
        item_id="test_balance_001",
        name="平衡道具",
        base_price=100.0,
        rarity="common",
        production_rate=100.0,  # 供给100
        consumption_rate=100.0,  # 需求100
        initial_inventory=500.0,
        player_net_demand=0.0
    )
    
    simulator.add_item(item)
    
    # 计算供需比
    supply_demand_ratio = item.calculate_supply_demand_ratio()
    result.add_detail("供需比", f"{supply_demand_ratio:.4f}")
    result.add_detail("总供给", f"{item.calculate_total_supply():.0f}")
    result.add_detail("总需求", f"{item.calculate_total_demand():.0f}")
    
    # 检查点1: 供需比应该等于1
    result.add_check(
        abs(supply_demand_ratio - 1.0) < 0.001,
        f"供需比={supply_demand_ratio:.4f}，供需平衡",
        f"供需比应该=1.0，实际={supply_demand_ratio:.4f}"
    )
    
    # 运行1个周期
    initial_price = item.current_price
    result_cycle = simulator.run_cycle()
    item_data = result_cycle["items"]["test_balance_001"]
    
    result.add_detail("初始价格", f"{initial_price:.2f}")
    result.add_detail("最终价格", f"{item_data['new_price']:.2f}")
    result.add_detail("价格变化", f"{item_data['price_change_ratio']:.2f}%")
    result.add_detail("调整原因", item_data['reason'])
    
    # 检查点2: 价格变化应该很小（在±1%以内）
    result.add_check(
        abs(item_data['price_change_ratio']) < 1.0,
        f"价格变化{item_data['price_change_ratio']:.2f}% < 1%，基本稳定",
        f"价格变化{item_data['price_change_ratio']:.2f}%，应该基本稳定"
    )
    
    # 检查点3: 调整原因应该包含"平衡"或"稳定"
    reason = item_data['reason']
    result.add_check(
        "平衡" in reason or "稳定" in reason,
        f"调整原因正确: {reason}",
        f"调整原因应该包含平衡相关描述，实际: {reason}"
    )
    
    return result


# ============================================================================
# 测试用例7: 玩家净需求的影响
# ============================================================================
def test_player_net_demand_effect() -> TestResult:
    """
    测试用例7: 玩家净需求的影响
    
    设计思路：
    - 测试玩家净买入（正值）如何增加需求
    - 测试玩家净卖出（负值）如何增加供给
    """
    result = TestResult("玩家净需求的影响")
    
    # --- 测试1: 玩家净买入增加需求 ---
    # 场景：系统产出=100，系统消耗=100（供需平衡）
    # 但玩家净买入=50 → 总需求变成150，供需比=100/150≈0.67（需求过剩）
    item_buy = Item(
        item_id="test_player_buy",
        name="玩家抢购道具",
        base_price=100.0,
        rarity="common",
        production_rate=100.0,   # 系统产出
        consumption_rate=100.0,  # 系统消耗
        initial_inventory=500.0,
        player_net_demand=50.0   # 玩家净买入50
    )
    
    result.add_detail("【玩家净买入】系统供需", "产出=100, 消耗=100 (平衡)")
    result.add_detail("【玩家净买入】玩家净需求", "+50 (净买入)")
    result.add_detail("【玩家净买入】总供给", f"{item_buy.calculate_total_supply():.0f}")
    result.add_detail("【玩家净买入】总需求", f"{item_buy.calculate_total_demand():.0f}")
    result.add_detail("【玩家净买入】供需比", f"{item_buy.calculate_supply_demand_ratio():.4f}")
    
    # 检查点1: 玩家净买入应该增加总需求
    result.add_check(
        item_buy.calculate_total_demand() > item_buy.consumption_rate,
        f"总需求={item_buy.calculate_total_demand():.0f} > 系统消耗={item_buy.consumption_rate:.0f}，玩家净买入增加了需求",
        "玩家净买入应该增加总需求"
    )
    
    # 检查点2: 供需比应该 < 1（需求过剩）
    result.add_check(
        item_buy.calculate_supply_demand_ratio() < 1.0,
        f"供需比={item_buy.calculate_supply_demand_ratio():.4f} < 1，需求过剩",
        "玩家净买入应该导致需求过剩"
    )
    
    # --- 测试2: 玩家净卖出增加供给 ---
    # 场景：系统产出=100，系统消耗=100（供需平衡）
    # 但玩家净卖出=50（player_net_demand=-50）→ 总供给变成150，供需比=150/100=1.5（供给过剩）
    item_sell = Item(
        item_id="test_player_sell",
        name="玩家抛售道具",
        base_price=100.0,
        rarity="common",
        production_rate=100.0,   # 系统产出
        consumption_rate=100.0,  # 系统消耗
        initial_inventory=500.0,
        player_net_demand=-50.0  # 玩家净卖出50
    )
    
    result.add_detail("【玩家净卖出】系统供需", "产出=100, 消耗=100 (平衡)")
    result.add_detail("【玩家净卖出】玩家净需求", "-50 (净卖出)")
    result.add_detail("【玩家净卖出】总供给", f"{item_sell.calculate_total_supply():.0f}")
    result.add_detail("【玩家净卖出】总需求", f"{item_sell.calculate_total_demand():.0f}")
    result.add_detail("【玩家净卖出】供需比", f"{item_sell.calculate_supply_demand_ratio():.4f}")
    
    # 检查点3: 玩家净卖出应该增加总供给
    result.add_check(
        item_sell.calculate_total_supply() > item_sell.production_rate,
        f"总供给={item_sell.calculate_total_supply():.0f} > 系统产出={item_sell.production_rate:.0f}，玩家净卖出增加了供给",
        "玩家净卖出应该增加总供给"
    )
    
    # 检查点4: 供需比应该 > 1（供给过剩）
    result.add_check(
        item_sell.calculate_supply_demand_ratio() > 1.0,
        f"供需比={item_sell.calculate_supply_demand_ratio():.4f} > 1，供给过剩",
        "玩家净卖出应该导致供给过剩"
    )
    
    return result


# ============================================================================
# 主测试函数
# ============================================================================
def run_all_tests() -> List[TestResult]:
    """运行所有测试"""
    tests = [
        test_supply_exceeds_demand_price_down,
        test_demand_exceeds_supply_price_up,
        test_price_change_limit,
        test_inventory_not_negative,
        test_out_of_stock_reason,
        test_supply_demand_balance,
        test_player_net_demand_effect,
    ]
    
    results = []
    for test_func in tests:
        result = test_func()
        results.append(result)
        print_test_result(result)
    
    return results


def print_summary(results: List[TestResult]):
    """打印测试汇总"""
    passed = sum(1 for r in results if r.passed)
    total = len(results)
    
    print(f"\n\n{'#'*70}")
    print(f"# 测试汇总")
    print(f"{'#'*70}")
    print(f"\n  总测试数: {total}")
    print(f"  通过: {passed}")
    print(f"  失败: {total - passed}")
    print(f"\n  详细结果:")
    for result in results:
        status = "✓ 通过" if result.passed else "✗ 失败"
        print(f"    {status}: {result.test_name}")
    
    if passed == total:
        print(f"\n  ✓ 所有测试通过！")
    else:
        print(f"\n  ✗ 有 {total - passed} 个测试失败！")


if __name__ == "__main__":
    print(f"\n{'#'*70}")
    print(f"# 游戏经济系统价格模拟器 - 正式测试")
    print(f"{'#'*70}")
    
    results = run_all_tests()
    print_summary(results)

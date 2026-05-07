"""
游戏经济系统价格模拟器 - 单元测试

运行方式：
    pytest test_unit.py -v
    或
    python -m pytest test_unit.py -v

测试覆盖：
1. 供给大于需求时价格应该下降
2. 需求大于供给时价格应该上涨
3. 单周期涨跌幅不能超过配置上限(±10%)
4. 库存不能被扣成负数
5. 库存为0时要有明确的缺货原因
6. 供需平衡时价格稳定
7. 玩家净需求的影响
"""

import pytest
from item import Item
from simulator import EconomySimulator
from constants import MAX_PRICE_CHANGE_RATIO


class TestSupplyDemandPriceRules:
    """测试供需关系与价格规则"""
    
    def test_supply_exceeds_demand_price_should_down(self):
        """
        测试用例1: 供给大于需求时价格应该下降
        
        验证：
        - 供需比 > 1 时，价格应该下跌
        """
        # 创建模拟器
        simulator = EconomySimulator()
        
        # 创建测试道具：供给120，需求80 → 供需比=1.50（供给过剩50%）
        item = Item(
            item_id="test_supply_001",
            name="过剩道具",
            base_price=100.0,
            rarity="common",
            production_rate=120.0,
            consumption_rate=80.0,
            initial_inventory=1000.0,
            player_net_demand=0.0
        )
        simulator.add_item(item)
        
        # 验证供需比 > 1
        supply_demand_ratio = item.calculate_supply_demand_ratio()
        assert supply_demand_ratio > 1.0, f"供需比={supply_demand_ratio} 应该 > 1"
        
        # 记录初始价格
        initial_price = item.current_price
        
        # 运行1个周期
        result = simulator.run_cycle()
        item_data = result["items"]["test_supply_001"]
        
        # 验证价格下跌
        assert item_data["price_change_ratio"] < 0, \
            f"价格变化{item_data['price_change_ratio']:.2f}%，应该下跌"
        assert item_data["new_price"] < initial_price, \
            f"新价格{item_data['new_price']:.2f} 应该 < 初始价格{initial_price:.2f}"
        
        # 验证调整原因包含正确描述
        reason = item_data["reason"]
        assert "供给" in reason or "下跌" in reason, \
            f"调整原因应该包含供给相关描述，实际: {reason}"
    
    def test_demand_exceeds_supply_price_should_up(self):
        """
        测试用例2: 需求大于供给时价格应该上涨
        
        验证：
        - 供需比 < 1 时，价格应该上涨
        """
        # 创建模拟器
        simulator = EconomySimulator()
        
        # 创建测试道具：供给80，需求120 → 供需比≈0.67（需求过剩）
        item = Item(
            item_id="test_demand_001",
            name="稀缺道具",
            base_price=100.0,
            rarity="common",
            production_rate=80.0,
            consumption_rate=120.0,
            initial_inventory=1000.0,
            player_net_demand=0.0
        )
        simulator.add_item(item)
        
        # 验证供需比 < 1
        supply_demand_ratio = item.calculate_supply_demand_ratio()
        assert supply_demand_ratio < 1.0, f"供需比={supply_demand_ratio} 应该 < 1"
        
        # 记录初始价格
        initial_price = item.current_price
        
        # 运行1个周期
        result = simulator.run_cycle()
        item_data = result["items"]["test_demand_001"]
        
        # 验证价格上涨
        assert item_data["price_change_ratio"] > 0, \
            f"价格变化{item_data['price_change_ratio']:.2f}%，应该上涨"
        assert item_data["new_price"] > initial_price, \
            f"新价格{item_data['new_price']:.2f} 应该 > 初始价格{initial_price:.2f}"
        
        # 验证调整原因包含正确描述
        reason = item_data["reason"]
        assert "需求" in reason or "上涨" in reason, \
            f"调整原因应该包含需求相关描述，实际: {reason}"


class TestPriceChangeLimit:
    """测试价格涨跌幅限制"""
    
    def test_price_increase_limit(self):
        """
        测试用例3a: 单周期涨幅不能超过上限
        
        验证：
        - 即使理论涨幅远超过10%，实际涨幅也被限制在10%以内
        """
        max_allowed_ratio = MAX_PRICE_CHANGE_RATIO * 100  # 10%
        
        # 创建模拟器：供给20，需求100 → 供需比=0.2，理论涨幅应该很大
        simulator = EconomySimulator()
        item = Item(
            item_id="test_limit_up",
            name="极度稀缺道具",
            base_price=100.0,
            rarity="common",
            production_rate=20.0,
            consumption_rate=100.0,
            initial_inventory=1000.0,
            player_net_demand=0.0
        )
        simulator.add_item(item)
        
        # 计算理论涨幅（不考虑限制）
        theoretical_ratio = item.calculate_supply_demand_ratio()
        theoretical_adjustment = (1.0 - theoretical_ratio) * item.get_rarity_sensitivity() * 100
        
        # 确认理论涨幅超过上限
        assert theoretical_adjustment > max_allowed_ratio, \
            f"测试场景不够极端，理论涨幅{theoretical_adjustment:.2f}% 应该 > {max_allowed_ratio}%"
        
        # 运行1个周期
        result = simulator.run_cycle()
        actual_change = result["items"]["test_limit_up"]["price_change_ratio"]
        
        # 验证实际涨幅 ≤ 上限
        assert actual_change <= max_allowed_ratio + 0.01, \
            f"实际涨幅{actual_change:.2f}% 超过上限{max_allowed_ratio}%"
        
        # 验证调整原因包含"限制"
        reason = result["items"]["test_limit_up"]["reason"]
        assert "限制" in reason, \
            f"涨幅限制原因应该包含'限制'，实际: {reason}"
    
    def test_price_decrease_limit(self):
        """
        测试用例3b: 单周期跌幅不能超过上限
        
        验证：
        - 即使理论跌幅远超过10%，实际跌幅也被限制在10%以内
        """
        max_allowed_ratio = MAX_PRICE_CHANGE_RATIO * 100  # 10%
        
        # 创建模拟器：供给100，需求20 → 供需比=5.0，理论跌幅应该很大
        simulator = EconomySimulator()
        item = Item(
            item_id="test_limit_down",
            name="极度过剩道具",
            base_price=100.0,
            rarity="common",
            production_rate=100.0,
            consumption_rate=20.0,
            initial_inventory=1000.0,
            player_net_demand=0.0
        )
        simulator.add_item(item)
        
        # 计算理论跌幅（不考虑限制）
        theoretical_ratio = item.calculate_supply_demand_ratio()
        theoretical_adjustment = (1.0 - theoretical_ratio) * item.get_rarity_sensitivity() * 100
        
        # 确认理论跌幅超过上限
        assert theoretical_adjustment < -max_allowed_ratio, \
            f"测试场景不够极端，理论跌幅{theoretical_adjustment:.2f}% 应该 < -{max_allowed_ratio}%"
        
        # 运行1个周期
        result = simulator.run_cycle()
        actual_change = result["items"]["test_limit_down"]["price_change_ratio"]
        
        # 验证实际跌幅 ≥ -上限
        assert actual_change >= -max_allowed_ratio - 0.01, \
            f"实际跌幅{actual_change:.2f}% 超过上限-{max_allowed_ratio}%"
        
        # 验证调整原因包含"限制"
        reason = result["items"]["test_limit_down"]["reason"]
        assert "限制" in reason, \
            f"跌幅限制原因应该包含'限制'，实际: {reason}"


class TestInventoryRules:
    """测试库存规则"""
    
    def test_inventory_not_negative(self):
        """
        测试用例4: 库存不能被扣成负数
        
        验证：
        - 即使每周期净减少量超过当前库存，库存也不会变成负数
        """
        # 创建模拟器：初始库存30，每周期净减少15
        # 预期：周期1后库存=15，周期2后库存=0，周期3后库存=0（不会变负）
        simulator = EconomySimulator()
        item = Item(
            item_id="test_inventory_001",
            name="即将缺货道具",
            base_price=100.0,
            rarity="common",
            production_rate=5.0,   # 产出5
            consumption_rate=20.0,  # 消耗20 → 净减少15
            initial_inventory=30.0,
            player_net_demand=0.0
        )
        simulator.add_item(item)
        
        # 验证初始库存
        assert item.inventory == 30.0, f"初始库存应该是30，实际{item.inventory}"
        
        # 运行3个周期
        for cycle in range(1, 4):
            result = simulator.run_cycle()
            item_data = result["items"]["test_inventory_001"]
            
            # 验证库存 ≥ 0
            assert item_data["new_inventory"] >= 0, \
                f"周期{cycle}库存={item_data['new_inventory']:.0f} < 0，应该限制为0"
        
        # 验证最终状态应该缺货
        assert item.is_out_of_stock, "最终状态应该标记为缺货"
    
    def test_out_of_stock_status(self):
        """
        测试用例5: 库存为0时要有明确的缺货原因
        
        验证：
        - 初始库存为0且需求>供给时，应该标记为缺货
        - 调整原因应该包含"[缺货]"标记
        """
        # 创建模拟器：库存为0，需求大于供给
        simulator = EconomySimulator()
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
        
        # 验证初始状态缺货
        assert item.is_out_of_stock, "初始状态应该标记为缺货（库存=0且需求>供给）"
        
        # 运行1个周期
        result = simulator.run_cycle()
        item_data = result["items"]["test_oos_001"]
        
        # 验证调整原因包含"[缺货]"标记
        assert "[缺货]" in item_data["reason"], \
            f"调整原因应该包含'[缺货]'标记，实际: {item_data['reason']}"
        
        # 验证缺货时价格应该上涨（因为需求>供给）
        assert item_data["price_change_ratio"] > 0, \
            f"缺货且需求大于供给时价格应该上涨，实际变化{item_data['price_change_ratio']:.2f}%"


class TestSupplyDemandBalance:
    """测试供需平衡"""
    
    def test_balance_price_stable(self):
        """
        测试用例6: 供需平衡时价格稳定
        
        验证：
        - 供需比=1时，价格应该基本稳定（变化<1%）
        """
        # 创建模拟器：供给=需求=100
        simulator = EconomySimulator()
        item = Item(
            item_id="test_balance_001",
            name="平衡道具",
            base_price=100.0,
            rarity="common",
            production_rate=100.0,
            consumption_rate=100.0,
            initial_inventory=500.0,
            player_net_demand=0.0
        )
        simulator.add_item(item)
        
        # 验证供需比=1
        supply_demand_ratio = item.calculate_supply_demand_ratio()
        assert abs(supply_demand_ratio - 1.0) < 0.001, \
            f"供需比应该=1.0，实际={supply_demand_ratio}"
        
        # 记录初始价格
        initial_price = item.current_price
        
        # 运行1个周期
        result = simulator.run_cycle()
        item_data = result["items"]["test_balance_001"]
        
        # 验证价格变化很小（<1%）
        assert abs(item_data["price_change_ratio"]) < 1.0, \
            f"价格变化{item_data['price_change_ratio']:.2f}% 应该 < 1%"
        
        # 验证调整原因包含"平衡"或"稳定"
        reason = item_data["reason"]
        assert "平衡" in reason or "稳定" in reason, \
            f"调整原因应该包含平衡相关描述，实际: {reason}"


class TestPlayerNetDemandEffect:
    """测试玩家净需求的影响"""
    
    def test_player_buy_increases_demand(self):
        """
        测试用例7a: 玩家净买入增加需求
        
        验证：
        - 玩家净买入（正值）会增加总需求
        - 供需比会变小（可能从=1变成<1）
        """
        # 场景：系统产出=100，系统消耗=100（供需平衡）
        # 但玩家净买入=50 → 总需求变成150，供需比=100/150≈0.67（需求过剩）
        item = Item(
            item_id="test_player_buy",
            name="被抢购的道具",
            base_price=100.0,
            rarity="common",
            production_rate=100.0,
            consumption_rate=100.0,
            initial_inventory=500.0,
            player_net_demand=50.0  # 玩家净买入
        )
        
        # 验证总需求 > 系统消耗
        assert item.calculate_total_demand() > item.consumption_rate, \
            f"总需求应该 > 系统消耗"
        
        # 验证供需比 < 1（需求过剩）
        assert item.calculate_supply_demand_ratio() < 1.0, \
            f"玩家净买入应该导致需求过剩，供需比<1"
    
    def test_player_sell_increases_supply(self):
        """
        测试用例7b: 玩家净卖出增加供给
        
        验证：
        - 玩家净卖出（负值）会增加总供给
        - 供需比会变大（可能从=1变成>1）
        """
        # 场景：系统产出=100，系统消耗=100（供需平衡）
        # 但玩家净卖出=50（player_net_demand=-50）→ 总供给变成150，供需比=150/100=1.5（供给过剩）
        item = Item(
            item_id="test_player_sell",
            name="被抛售的道具",
            base_price=100.0,
            rarity="common",
            production_rate=100.0,
            consumption_rate=100.0,
            initial_inventory=500.0,
            player_net_demand=-50.0  # 玩家净卖出
        )
        
        # 验证总供给 > 系统产出
        assert item.calculate_total_supply() > item.production_rate, \
            f"总供给应该 > 系统产出"
        
        # 验证供需比 > 1（供给过剩）
        assert item.calculate_supply_demand_ratio() > 1.0, \
            f"玩家净卖出应该导致供给过剩，供需比>1"
    
    def test_player_trade_balance_no_effect(self):
        """
        测试用例7c: 玩家交易平衡不影响供需
        
        验证：
        - 玩家净需求=0时，总供给=系统产出，总需求=系统消耗
        """
        item = Item(
            item_id="test_player_balance",
            name="交易平衡的道具",
            base_price=100.0,
            rarity="common",
            production_rate=100.0,
            consumption_rate=80.0,
            initial_inventory=500.0,
            player_net_demand=0.0  # 交易平衡
        )
        
        # 验证总供给 = 系统产出
        assert item.calculate_total_supply() == item.production_rate, \
            f"交易平衡时总供给应该等于系统产出"
        
        # 验证总需求 = 系统消耗
        assert item.calculate_total_demand() == item.consumption_rate, \
            f"交易平衡时总需求应该等于系统消耗"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

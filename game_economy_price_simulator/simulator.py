"""游戏经济系统价格模拟器"""

from typing import Dict, List, Tuple, Optional
from item import Item
from constants import (
    MAX_PRICE_CHANGE_RATIO, 
    PRICE_DECIMAL_PLACES,
    OUT_OF_STOCK_EXTRA_SENSITIVITY
)


class EconomySimulator:
    """游戏经济系统价格模拟器，管理多个道具的价格模拟"""
    
    def __init__(self):
        """初始化模拟器"""
        self.items: Dict[str, Item] = {}
        self.current_cycle: int = 0
        self.cycle_results: List[Dict] = []
    
    def add_item(self, item: Item):
        """
        添加道具到模拟器
        
        Args:
            item: Item实例
        """
        if item.item_id in self.items:
            raise ValueError(f"道具ID已存在: {item.item_id}")
        self.items[item.item_id] = item
    
    def add_multiple_items(self, items_list: List[Item]):
        """
        批量添加道具
        
        Args:
            items_list: Item实例列表
        """
        for item in items_list:
            self.add_item(item)
    
    def _calculate_price_adjustment(self, item: Item) -> Tuple[float, str]:
        """
        计算价格调整幅度和原因
        
        价格调整规则：
        1. 供需比 > 1：供给过剩 → 价格下跌
        2. 供需比 < 1：需求过剩 → 价格上涨
        3. 供需比 = 1：供需平衡 → 价格稳定
        
        价格调整公式：
        基础调整比例 = (1 - 供需比) × 稀有度敏感度
        
        涨跌幅限制：
        - 单周期最大涨幅不超过 MAX_PRICE_CHANGE_RATIO（默认10%）
        - 单周期最大跌幅不超过 MAX_PRICE_CHANGE_RATIO（默认10%）
        
        缺货状态：
        - 当库存为0且需求 > 供给时，标记为缺货
        - 缺货时可能有额外的价格上涨压力
        
        Args:
            item: 道具实例
            
        Returns:
            Tuple[价格调整比例, 调整原因]
        """
        supply_demand_ratio = item.calculate_supply_demand_ratio()
        rarity_sensitivity = item.get_rarity_sensitivity()
        
        # 检查缺货状态
        is_out_of_stock = item.check_out_of_stock()
        
        # 计算基础调整比例：供需比偏离1的程度 * 稀有度敏感度
        # 例如：供需比=1.2 (供给过剩20%)，敏感度=1.0 → 基础调整=-20%
        # 例如：供需比=0.8 (需求过剩20%)，敏感度=1.0 → 基础调整=+20%
        base_adjustment = (1.0 - supply_demand_ratio) * rarity_sensitivity
        
        # 缺货时额外的价格敏感度加成
        if is_out_of_stock and base_adjustment > 0:
            base_adjustment *= (1.0 + OUT_OF_STOCK_EXTRA_SENSITIVITY)
        
        # 限制价格波动幅度
        max_change = MAX_PRICE_CHANGE_RATIO
        
        # 判断调整方向并生成原因
        if is_out_of_stock:
            # 缺货状态
            if base_adjustment > max_change:
                adjustment = max_change
                reason = (f"[缺货] 库存为0且需求旺盛(供需比={supply_demand_ratio:.2f})，"
                         f"价格上涨，但限制最大涨幅")
            elif base_adjustment > 0.01:
                adjustment = base_adjustment
                reason = (f"[缺货] 库存为0且需求大于供给(供需比={supply_demand_ratio:.2f})，"
                         f"价格上涨")
            else:
                adjustment = 0.0
                reason = (f"[缺货] 库存为0但供需基本平衡(供需比={supply_demand_ratio:.2f})，"
                         f"价格保持稳定")
        else:
            # 正常状态
            if base_adjustment > max_change:
                adjustment = max_change
                reason = (f"需求旺盛(供需比={supply_demand_ratio:.2f}，"
                         f"供给短缺{(1-supply_demand_ratio)*100:.1f}%)，"
                         f"价格上涨，但限制最大涨幅")
            elif base_adjustment < -max_change:
                adjustment = -max_change
                reason = (f"供给过剩(供需比={supply_demand_ratio:.2f}，"
                         f"供给过剩{(supply_demand_ratio-1)*100:.1f}%)，"
                         f"价格下跌，但限制最大跌幅")
            elif base_adjustment > 0.01:
                adjustment = base_adjustment
                reason = (f"需求大于供给(供需比={supply_demand_ratio:.2f}，"
                         f"供给短缺{(1-supply_demand_ratio)*100:.1f}%)，"
                         f"价格上涨{adjustment*100:.2f}%")
            elif base_adjustment < -0.01:
                adjustment = base_adjustment
                reason = (f"供给大于需求(供需比={supply_demand_ratio:.2f}，"
                         f"供给过剩{(supply_demand_ratio-1)*100:.1f}%)，"
                         f"价格下跌{abs(adjustment)*100:.2f}%")
            else:
                adjustment = 0.0
                reason = (f"供需平衡(供需比={supply_demand_ratio:.2f})，"
                         f"价格保持稳定")
        
        return adjustment, reason
    
    def _update_item_state(self, item: Item, adjustment: float, reason: str):
        """
        更新道具状态（价格、库存等）
        
        Args:
            item: 道具实例
            adjustment: 价格调整比例
            reason: 调整原因
        """
        # 更新价格
        old_price = item.current_price
        new_price = old_price * (1 + adjustment)
        item.current_price = round(new_price, PRICE_DECIMAL_PLACES)
        
        # 更新库存：总供给 - 总需求
        net_inventory_change = item.calculate_inventory_change()
        item.update_inventory(net_inventory_change)
        
        # 记录周期数据
        item.record_cycle_data(
            cycle=self.current_cycle,
            supply_demand_ratio=item.calculate_supply_demand_ratio(),
            reason=reason
        )
    
    def run_cycle(self) -> Dict:
        """
        运行一个周期的模拟
        
        Returns:
            当前周期的模拟结果
        """
        self.current_cycle += 1
        cycle_result = {
            "cycle": self.current_cycle,
            "items": {}
        }
        
        for item_id, item in self.items.items():
            # 计算价格调整
            adjustment, reason = self._calculate_price_adjustment(item)
            old_price = item.current_price
            old_inventory = item.inventory
            
            # 更新道具状态
            self._update_item_state(item, adjustment, reason)
            
            # 记录结果
            cycle_result["items"][item_id] = {
                "name": item.name,
                "old_price": old_price,
                "new_price": item.current_price,
                "price_change": item.current_price - old_price,
                "price_change_ratio": adjustment * 100,  # 百分比
                "old_inventory": old_inventory,
                "new_inventory": item.inventory,
                "inventory_change": item.inventory - old_inventory,
                "total_supply": item.calculate_total_supply(),
                "total_demand": item.calculate_total_demand(),
                "supply_demand_ratio": item.calculate_supply_demand_ratio(),
                "is_out_of_stock": item.is_out_of_stock,
                "reason": reason
            }
        
        self.cycle_results.append(cycle_result)
        return cycle_result
    
    def run_multiple_cycles(self, cycles: int) -> List[Dict]:
        """
        运行多个周期的模拟
        
        Args:
            cycles: 周期数
            
        Returns:
            所有周期的模拟结果列表
        """
        all_results = []
        for _ in range(cycles):
            result = self.run_cycle()
            all_results.append(result)
        return all_results
    
    def print_cycle_result(self, cycle_result: Dict):
        """
        打印单个周期的模拟结果
        
        Args:
            cycle_result: 周期结果字典
        """
        cycle = cycle_result["cycle"]
        print(f"\n{'='*70}")
        print(f"周期 {cycle} 结果")
        print(f"{'='*70}")
        
        for item_id, data in cycle_result["items"].items():
            stock_status = "[缺货]" if data["is_out_of_stock"] else ""
            print(f"\n道具: {data['name']} (ID: {item_id}) {stock_status}")
            print(f"  价格: {data['old_price']:.2f} → {data['new_price']:.2f} "
                  f"({data['price_change_ratio']:+.2f}%)")
            print(f"  库存: {data['old_inventory']:.0f} → {data['new_inventory']:.0f} "
                  f"({data['inventory_change']:+.0f})")
            print(f"  总供给: {data['total_supply']:.0f}, 总需求: {data['total_demand']:.0f}")
            print(f"  供需比: {data['supply_demand_ratio']:.4f}")
            print(f"  调整原因: {data['reason']}")
    
    def print_all_results(self):
        """打印所有周期的模拟结果"""
        for result in self.cycle_results:
            self.print_cycle_result(result)
    
    def get_item_history(self, item_id: str) -> Optional[Dict]:
        """
        获取指定道具的历史数据
        
        Args:
            item_id: 道具ID
            
        Returns:
            道具历史数据字典
        """
        if item_id not in self.items:
            return None
        
        item = self.items[item_id]
        return {
            "item_id": item_id,
            "name": item.name,
            "price_history": item.price_history,
            "inventory_history": item.inventory_history,
            "supply_demand_ratio_history": item.supply_demand_ratio_history,
            "adjustment_reasons": item.adjustment_reasons
        }
    
    def get_all_items_status(self) -> Dict[str, Dict]:
        """
        获取所有道具当前状态
        
        Returns:
            所有道具状态字典
        """
        return {item_id: item.get_status() for item_id, item in self.items.items()}

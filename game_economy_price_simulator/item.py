"""游戏道具类定义"""

from typing import Dict, Optional
from constants import RARITY_COEFFICIENTS, PRICE_DECIMAL_PLACES


class Item:
    """游戏道具类，包含道具的所有属性和状态管理"""
    
    def __init__(self, 
                 item_id: str,
                 name: str,
                 base_price: float,
                 rarity: str = "common",
                 production_rate: float = 100.0,
                 consumption_rate: float = 80.0,
                 initial_inventory: float = 500.0,
                 player_net_demand: float = 0.0):
        """
        初始化道具
        
        Args:
            item_id: 道具唯一标识符
            name: 道具名称
            base_price: 基础价格
            rarity: 稀有度 (common, uncommon, rare, epic, legendary)
            production_rate: 每周期系统产出速度（怪物掉落、任务奖励等）
            consumption_rate: 每周期系统消耗速度（NPC回收、使用消耗等）
            initial_inventory: 初始库存量
            player_net_demand: 玩家净需求
                - 正值 = 玩家净买入（增加市场需求）
                - 负值 = 玩家净卖出（增加市场供给）
                - 零 = 玩家交易平衡（纯换手，不影响供需）
        """
        self.item_id = item_id
        self.name = name
        self.base_price = base_price
        self.rarity = rarity.lower()
        
        # 验证稀有度
        if self.rarity not in RARITY_COEFFICIENTS:
            raise ValueError(f"无效稀有度: {rarity}，有效选项: {list(RARITY_COEFFICIENTS.keys())}")
        
        # 动态属性
        self.current_price = self._calculate_initial_price()
        self.production_rate = production_rate
        self.consumption_rate = consumption_rate
        self.inventory = initial_inventory
        self.player_net_demand = player_net_demand  # 玩家净需求
        
        # 历史记录
        self.price_history: Dict[int, float] = {0: self.current_price}
        self.inventory_history: Dict[int, float] = {0: self.inventory}
        self.supply_demand_ratio_history: Dict[int, float] = {}
        self.adjustment_reasons: Dict[int, str] = {}
        
        # 状态标记
        self.is_out_of_stock: bool = False  # 是否缺货
        
        # 检查初始缺货状态
        self.check_out_of_stock()
    
    def _calculate_initial_price(self) -> float:
        """根据基础价格和稀有度计算初始价格"""
        rarity_data = RARITY_COEFFICIENTS[self.rarity]
        return round(self.base_price * rarity_data["price_multiplier"], PRICE_DECIMAL_PLACES)
    
    def get_rarity_sensitivity(self) -> float:
        """获取稀有度对应的供需敏感度系数"""
        return RARITY_COEFFICIENTS[self.rarity]["sensitivity"]
    
    def calculate_total_supply(self) -> float:
        """
        计算总供给
        
        公式：总供给 = 系统产出 + max(0, -玩家净需求)
        解释：
        - 系统产出：游戏系统产生的道具（怪物掉落、任务奖励等）
        - 玩家净需求为负时，表示玩家净卖出，向市场投放道具，增加供给
        """
        player_sell_volume = max(0.0, -self.player_net_demand)
        return self.production_rate + player_sell_volume
    
    def calculate_total_demand(self) -> float:
        """
        计算总需求
        
        公式：总需求 = 系统消耗 + max(0, 玩家净需求)
        解释：
        - 系统消耗：游戏系统销毁的道具（NPC回收、使用消耗等）
        - 玩家净需求为正时，表示玩家净买入，从市场拿走道具，增加需求
        """
        player_buy_volume = max(0.0, self.player_net_demand)
        return self.consumption_rate + player_buy_volume
    
    def calculate_supply_demand_ratio(self) -> float:
        """
        计算当前供需比
        
        公式：供需比 = 总供给 / 总需求
        
        解释：
        - 供需比 > 1：供给过剩 → 价格应该下跌
        - 供需比 < 1：需求过剩 → 价格应该上涨
        - 供需比 = 1：供需平衡 → 价格保持稳定
        
        玩家净需求的影响：
        - 玩家净买入（正值）：增加总需求，供需比变小（可能从>1变成<1）
        - 玩家净卖出（负值）：增加总供给，供需比变大（可能从<1变成>1）
        - 玩家交易平衡（零）：只影响系统本身的供需
        
        示例：
        - 系统产出=100, 系统消耗=80, 玩家净需求=0
          → 总供给=100, 总需求=80, 供需比=1.25（供给过剩25%）
        
        - 系统产出=100, 系统消耗=80, 玩家净需求=+30（玩家净买入）
          → 总供给=100, 总需求=110, 供需比≈0.91（需求过剩）
        
        - 系统产出=100, 系统消耗=80, 玩家净需求=-20（玩家净卖出）
          → 总供给=120, 总需求=80, 供需比=1.50（供给过剩）
        """
        total_supply = self.calculate_total_supply()
        total_demand = self.calculate_total_demand()
        
        # 防止除以零
        if total_demand == 0:
            total_demand = 1.0
        
        return total_supply / total_demand
    
    def calculate_inventory_change(self) -> float:
        """
        计算库存变化量
        
        公式：库存变化 = 总供给 - 总需求
        
        解释：
        - 正值：库存增加（供给 > 需求）
        - 负值：库存减少（供给 < 需求）
        """
        return self.calculate_total_supply() - self.calculate_total_demand()
    
    def check_out_of_stock(self) -> bool:
        """
        检查是否缺货
        
        缺货条件：库存为0 且 需求 > 供给
        """
        if self.inventory <= 0:
            supply_demand_ratio = self.calculate_supply_demand_ratio()
            if supply_demand_ratio < 1.0:
                self.is_out_of_stock = True
                return True
        self.is_out_of_stock = False
        return False
    
    def update_inventory(self, net_change: float):
        """
        更新库存量
        
        Args:
            net_change: 库存变化量(正为增加，负为减少)
        """
        self.inventory += net_change
        # 库存不能为负
        if self.inventory < 0:
            self.inventory = 0
        # 检查缺货状态
        self.check_out_of_stock()
    
    def record_cycle_data(self, cycle: int, supply_demand_ratio: float, reason: str):
        """
        记录周期数据
        
        Args:
            cycle: 周期数
            supply_demand_ratio: 供需比
            reason: 价格调整原因
        """
        self.price_history[cycle] = self.current_price
        self.inventory_history[cycle] = self.inventory
        self.supply_demand_ratio_history[cycle] = supply_demand_ratio
        self.adjustment_reasons[cycle] = reason
    
    def get_status(self) -> Dict:
        """获取道具当前状态"""
        total_supply = self.calculate_total_supply()
        total_demand = self.calculate_total_demand()
        
        return {
            "item_id": self.item_id,
            "name": self.name,
            "rarity": self.rarity,
            "current_price": self.current_price,
            "inventory": self.inventory,
            "is_out_of_stock": self.is_out_of_stock,
            "production_rate": self.production_rate,
            "consumption_rate": self.consumption_rate,
            "player_net_demand": self.player_net_demand,
            "total_supply": total_supply,
            "total_demand": total_demand,
            "supply_demand_ratio": self.calculate_supply_demand_ratio()
        }
    
    def __str__(self) -> str:
        status = self.get_status()
        stock_status = "[缺货]" if status["is_out_of_stock"] else ""
        return (f"Item: {self.name} (ID: {self.item_id}) {stock_status}\n"
                f"  价格: {self.current_price:.2f}, 库存: {self.inventory:.0f}\n"
                f"  总供给: {status['total_supply']:.0f}, 总需求: {status['total_demand']:.0f}\n"
                f"  供需比: {status['supply_demand_ratio']:.4f}")

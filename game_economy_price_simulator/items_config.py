"""
预定义道具配置

重要：使用新的 player_net_demand（玩家净需求）参数

玩家净需求语义：
- 正值 (+)：玩家净买入（从市场拿走道具，增加需求）
- 负值 (-)：玩家净卖出（向市场投放道具，增加供给）
- 零 (0)：玩家交易平衡（纯换手，不影响供需）
"""

from item import Item


def create_sample_items() -> list:
    """
    创建几种示例道具配置
    
    设计说明：
    - 覆盖不同稀有度（普通、稀有、史诗、传奇）
    - 覆盖不同供需状态（供给过剩、需求过剩、供需平衡）
    - 覆盖不同玩家净需求场景（玩家抢购、玩家抛售、交易平衡）
    
    Returns:
        Item实例列表
    """
    items = [
        # 场景1：普通道具 - 供给过剩 + 玩家抛售
        # 系统产出120，系统消耗100（供给过剩20）
        # 玩家净卖出30（向市场投放更多）
        # 总供给=120+30=150，总需求=100，供需比=1.50（严重供给过剩）
        Item(
            item_id="herb_001",
            name="基础草药",
            base_price=10.0,
            rarity="common",
            production_rate=120.0,
            consumption_rate=100.0,
            initial_inventory=1000.0,
            player_net_demand=-30.0  # 玩家抛售，向市场投放
        ),
        
        # 场景2：普通道具 - 供需基本平衡
        # 系统产出95，系统消耗100（微不足）
        # 玩家交易平衡
        # 供需比=0.95（轻微需求过剩）
        Item(
            item_id="ore_001",
            name="铁矿石",
            base_price=15.0,
            rarity="common",
            production_rate=95.0,
            consumption_rate=100.0,
            initial_inventory=800.0,
            player_net_demand=0.0  # 交易平衡
        ),
        
        # 场景3：稀有道具 - 需求过剩 + 玩家抢购
        # 系统产出40，系统消耗50（需求过剩）
        # 玩家净买入20（从市场拿走）
        # 总供给=40，总需求=50+20=70，供需比≈0.57（严重需求过剩）
        Item(
            item_id="crystal_001",
            name="魔法水晶",
            base_price=50.0,
            rarity="rare",
            production_rate=40.0,
            consumption_rate=50.0,
            initial_inventory=200.0,
            player_net_demand=20.0  # 玩家抢购
        ),
        
        # 场景4：史诗道具 - 极度稀缺
        # 系统产出10，系统消耗25
        # 玩家净买入10
        # 供需比=10/(25+10)=0.29（极度稀缺）
        Item(
            item_id="scale_001",
            name="龙鳞",
            base_price=200.0,
            rarity="epic",
            production_rate=10.0,
            consumption_rate=25.0,
            initial_inventory=50.0,
            player_net_demand=10.0  # 玩家抢购
        ),
        
        # 场景5：传奇道具 - 极度稀缺，可能缺货
        # 系统产出2，系统消耗8
        # 玩家净买入5
        # 供需比=2/(8+5)≈0.15（极度稀缺）
        Item(
            item_id="artifact_001",
            name="神器碎片",
            base_price=1000.0,
            rarity="legendary",
            production_rate=2.0,
            consumption_rate=8.0,
            initial_inventory=10.0,
            player_net_demand=5.0  # 玩家抢购
        ),
        
        # 场景6：普通道具 - 供给过剩（无玩家影响）
        # 系统产出150，系统消耗80
        # 玩家交易平衡
        # 供需比=150/80=1.875（严重供给过剩）
        Item(
            item_id="cloth_001",
            name="亚麻布料",
            base_price=8.0,
            rarity="common",
            production_rate=150.0,
            consumption_rate=80.0,
            initial_inventory=1200.0,
            player_net_demand=0.0  # 交易平衡
        )
    ]
    
    return items


def create_test_scenarios() -> dict:
    """
    创建不同的测试场景
    
    Returns:
        场景名称到道具列表的映射
    """
    return {
        "基础场景": create_sample_items(),
        
        # 供给过剩场景
        "供给过剩场景": [
            Item(
                item_id="oversupply_001",
                name="过剩的草药",
                base_price=10.0,
                rarity="common",
                production_rate=200.0,
                consumption_rate=50.0,
                initial_inventory=500.0,
                player_net_demand=-20.0  # 玩家抛售，加剧供给过剩
            )
        ],
        
        # 需求过剩场景
        "需求过剩场景": [
            Item(
                item_id="undersupply_001",
                name="稀缺的宝石",
                base_price=100.0,
                rarity="rare",
                production_rate=20.0,
                consumption_rate=100.0,
                initial_inventory=100.0,
                player_net_demand=30.0  # 玩家抢购，加剧需求过剩
            )
        ],
        
        # 供需平衡场景
        "供需平衡场景": [
            Item(
                item_id="balanced_001",
                name="稳定的木材",
                base_price=20.0,
                rarity="uncommon",
                production_rate=100.0,
                consumption_rate=100.0,
                initial_inventory=500.0,
                player_net_demand=0.0  # 交易平衡
            )
        ],
        
        # 玩家抢购场景：系统平衡但玩家抢购导致需求过剩
        "玩家抢购场景": [
            Item(
                item_id="player_buy_001",
                name="被抢购的道具",
                base_price=50.0,
                rarity="common",
                production_rate=100.0,
                consumption_rate=100.0,
                initial_inventory=500.0,
                player_net_demand=50.0  # 玩家净买入，从供需平衡变成需求过剩
            )
        ],
        
        # 玩家抛售场景：系统平衡但玩家抛售导致供给过剩
        "玩家抛售场景": [
            Item(
                item_id="player_sell_001",
                name="被抛售的道具",
                base_price=50.0,
                rarity="common",
                production_rate=100.0,
                consumption_rate=100.0,
                initial_inventory=500.0,
                player_net_demand=-50.0  # 玩家净卖出，从供需平衡变成供给过剩
            )
        ],
        
        # 缺货场景：初始库存为0且需求大于供给
        "缺货场景": [
            Item(
                item_id="out_of_stock_001",
                name="缺货道具",
                base_price=100.0,
                rarity="epic",
                production_rate=5.0,
                consumption_rate=30.0,
                initial_inventory=0.0,  # 初始库存为0
                player_net_demand=10.0  # 玩家抢购
            )
        ]
    }


def get_item_status_summary(item: Item) -> dict:
    """
    获取道具状态摘要（用于打印）
    
    Args:
        item: Item实例
        
    Returns:
        状态摘要字典
    """
    status = item.get_status()
    return {
        "名称": status["name"],
        "稀有度": status["rarity"],
        "当前价格": f"{status['current_price']:.2f}",
        "库存": f"{status['inventory']:.0f}",
        "缺货": "是" if status["is_out_of_stock"] else "否",
        "系统产出": f"{status['production_rate']:.0f}",
        "系统消耗": f"{status['consumption_rate']:.0f}",
        "玩家净需求": f"{status['player_net_demand']:+.0f}",
        "总供给": f"{status['total_supply']:.0f}",
        "总需求": f"{status['total_demand']:.0f}",
        "供需比": f"{status['supply_demand_ratio']:.4f}"
    }

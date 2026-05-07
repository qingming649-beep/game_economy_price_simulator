"""
演示脚本 - 快速运行模拟器

注意：这是一个简单的演示脚本，用于快速验证模拟器功能。
正式测试请使用 test_unit.py (pytest) 或 test_formal.py。
"""

from simulator import EconomySimulator
from items_config import create_sample_items


def test_simulation():
    """运行一个简单的模拟演示"""
    print("="*70)
    print("游戏经济系统价格模拟器 - 演示运行")
    print("="*70)
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 添加示例道具
    items = create_sample_items()
    simulator.add_multiple_items(items)
    
    print("\n初始道具状态:")
    initial_status = simulator.get_all_items_status()
    for item_id, status in initial_status.items():
        stock_status = "[缺货]" if status["is_out_of_stock"] else ""
        print(f"\n  {status['name']} (稀有度: {status['rarity']}) {stock_status}")
        print(f"    价格: {status['current_price']:.2f}")
        print(f"    库存: {status['inventory']:.0f}")
        print(f"    总供给: {status['total_supply']:.0f}, 总需求: {status['total_demand']:.0f}")
        print(f"    供需比: {status['supply_demand_ratio']:.4f}")
        print(f"    玩家净需求: {status['player_net_demand']:+.0f}")
    
    # 运行5个周期
    print("\n" + "="*70)
    print("运行5个周期的模拟...")
    print("="*70)
    
    results = simulator.run_multiple_cycles(5)
    
    # 打印结果
    simulator.print_all_results()
    
    # 打印最终统计
    print("\n" + "="*70)
    print("模拟结束 - 最终统计")
    print("="*70)
    
    final_status = simulator.get_all_items_status()
    for item_id, status in final_status.items():
        history = simulator.get_item_history(item_id)
        stock_status = "[缺货]" if status["is_out_of_stock"] else ""
        
        if history:
            first_cycle = min(history['price_history'].keys())
            last_cycle = max(history['price_history'].keys())
            
            initial_price = history['price_history'][first_cycle]
            final_price = history['price_history'][last_cycle]
            price_change_pct = ((final_price - initial_price) / initial_price * 100)
            
            initial_inventory = history['inventory_history'][first_cycle]
            final_inventory = history['inventory_history'][last_cycle]
            inventory_change = final_inventory - initial_inventory
            
            print(f"\n{status['name']} {stock_status}:")
            print(f"  价格: {initial_price:.2f} → {final_price:.2f} ({price_change_pct:+.2f}%)")
            print(f"  库存: {initial_inventory:.0f} → {final_inventory:.0f} ({inventory_change:+.0f})")
            print(f"  最终供需比: {status['supply_demand_ratio']:.4f}")
    
    print("\n" + "="*70)
    print("演示完成!")
    print("="*70)
    
    return simulator


if __name__ == "__main__":
    test_simulation()

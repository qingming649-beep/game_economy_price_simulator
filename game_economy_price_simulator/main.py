"""
游戏经济系统价格模拟器 - 主程序入口

重要：使用新的玩家净需求模型
"""

import sys
from simulator import EconomySimulator
from items_config import create_sample_items, create_test_scenarios, get_item_status_summary
from constants import DEFAULT_SIMULATION_CYCLES


def print_separator(char: str = "=", length: int = 70):
    """打印分隔线"""
    print(char * length)


def run_basic_simulation(cycles: int = DEFAULT_SIMULATION_CYCLES):
    """
    运行基础模拟场景
    
    Args:
        cycles: 模拟周期数
    """
    print_separator("#")
    print("# 游戏经济系统价格模拟器")
    print(f"# 模拟周期数: {cycles}")
    print_separator("#")
    
    # 创建模拟器
    simulator = EconomySimulator()
    
    # 添加示例道具
    items = create_sample_items()
    simulator.add_multiple_items(items)
    
    # 打印初始状态
    print_separator("=")
    print("初始道具状态")
    print_separator("=")
    
    initial_status = simulator.get_all_items_status()
    for item_id, status in initial_status.items():
        stock_status = "[缺货]" if status["is_out_of_stock"] else ""
        print(f"\n{status['name']} (ID: {item_id}) {stock_status}")
        print(f"  稀有度: {status['rarity']}")
        print(f"  初始价格: {status['current_price']:.2f}")
        print(f"  初始库存: {status['inventory']:.0f}")
        print(f"  系统产出: {status['production_rate']:.0f}/周期")
        print(f"  系统消耗: {status['consumption_rate']:.0f}/周期")
        print(f"  玩家净需求: {status['player_net_demand']:+.0f} "
              f"({'净买入' if status['player_net_demand'] > 0 else '净卖出' if status['player_net_demand'] < 0 else '交易平衡'})")
        print(f"  总供给: {status['total_supply']:.0f}")
        print(f"  总需求: {status['total_demand']:.0f}")
        print(f"  初始供需比: {status['supply_demand_ratio']:.4f}")
    
    # 运行模拟
    print_separator("=")
    print("开始模拟...")
    print_separator("=")
    
    results = simulator.run_multiple_cycles(cycles)
    
    # 打印所有周期结果
    simulator.print_all_results()
    
    # 打印最终状态
    print_separator("=")
    print("模拟结束 - 最终状态汇总")
    print_separator("=")
    
    final_status = simulator.get_all_items_status()
    for item_id, status in final_status.items():
        # 获取历史数据
        history = simulator.get_item_history(item_id)
        stock_status = "[缺货]" if status["is_out_of_stock"] else ""
        
        if history and len(history['price_history']) > 1:
            first_cycle = min(history['price_history'].keys())
            last_cycle = max(history['price_history'].keys())
            
            initial_price = history['price_history'][first_cycle]
            final_price = history['price_history'][last_cycle]
            price_change_pct = ((final_price - initial_price) / initial_price * 100)
            
            initial_inv = history['inventory_history'][first_cycle]
            final_inv = history['inventory_history'][last_cycle]
            inventory_change = final_inv - initial_inv
            
            print(f"\n{status['name']} (ID: {item_id}) {stock_status}")
            print(f"  价格: {initial_price:.2f} → {final_price:.2f} ({price_change_pct:+.2f}%)")
            print(f"  库存: {initial_inv:.0f} → {final_inv:.0f} ({inventory_change:+.0f})")
            print(f"  最终供需比: {status['supply_demand_ratio']:.4f}")
        else:
            print(f"\n{status['name']} (ID: {item_id}) {stock_status}")
            print(f"  最终价格: {status['current_price']:.2f}")
            print(f"  最终库存: {status['inventory']:.0f}")
            print(f"  最终供需比: {status['supply_demand_ratio']:.4f}")
    
    return simulator


def run_test_scenarios():
    """运行各种测试场景"""
    print_separator("#")
    print("# 测试场景演示")
    print_separator("#")
    
    scenarios = create_test_scenarios()
    
    for scenario_name, items in scenarios.items():
        print_separator("=")
        print(f"场景: {scenario_name}")
        print_separator("=")
        
        # 打印道具初始状态
        for item in items:
            summary = get_item_status_summary(item)
            stock_status = "[缺货]" if summary["缺货"] == "是" else ""
            print(f"\n  {summary['名称']} {stock_status}")
            print(f"    稀有度: {summary['稀有度']}")
            print(f"    价格: {summary['当前价格']}")
            print(f"    库存: {summary['库存']}")
            print(f"    玩家净需求: {summary['玩家净需求']}")
            print(f"    总供给: {summary['总供给']}, 总需求: {summary['总需求']}")
            print(f"    供需比: {summary['供需比']}")
        
        # 创建模拟器
        simulator = EconomySimulator()
        simulator.add_multiple_items(items)
        
        # 运行5个周期
        print(f"\n  运行5个周期...")
        results = simulator.run_multiple_cycles(5)
        simulator.print_all_results()


def main():
    """主函数"""
    # 解析命令行参数
    cycles = DEFAULT_SIMULATION_CYCLES
    if len(sys.argv) > 1:
        try:
            cycles = int(sys.argv[1])
            if cycles <= 0:
                raise ValueError("周期数必须大于0")
        except ValueError as e:
            print(f"错误: {e}，使用默认周期数 {DEFAULT_SIMULATION_CYCLES}")
            cycles = DEFAULT_SIMULATION_CYCLES
    
    # 运行基础模拟
    run_basic_simulation(cycles)
    
    # 询问是否运行测试场景
    print_separator("=")
    user_input = input("是否运行测试场景演示? (y/n): ").strip().lower()
    if user_input == 'y' or user_input == 'yes':
        run_test_scenarios()
    else:
        print("跳过测试场景演示。")


if __name__ == "__main__":
    main()

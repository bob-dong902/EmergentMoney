"""
LocalEconSim - 主入口
区域经济动态内循环模拟器
"""

import argparse
import sys


def run_simulation():
    """运行经济模拟"""
    from simulator import EconomySimulator
    
    print("🚀 LocalEconSim - 区域经济模拟器")
    print("=" * 60)
    
    sim = EconomySimulator()
    df = sim.run()
    sim.save_results()
    
    # 显示摘要
    summary = sim.get_summary()
    print("\n" + "=" * 60)
    print("📊 模拟结果摘要")
    print("=" * 60)
    print(f"模拟天数: {summary['total_days']} 天 ({summary['total_days']/365:.1f} 年)")
    print(f"初始资金: {summary['initial_capital']:,.0f} 💰")
    print(f"最终资金: {summary['final_capital']:,.0f} 💰")
    print(f"累计流失: {summary['total_loss']:,.0f} 💰 ({summary['loss_rate']*100:.1f}%)")
    print(f"工业等级: {summary['final_industry_level']:,.1f}")
    print(f"总GDP: {summary['total_gdp']:,.0f} 💰")
    print(f"日均GDP: {summary['avg_daily_gdp']:,.0f} 💰")
    
    return sim


def run_web():
    """启动Web界面"""
    import subprocess
    import sys
    
    print("🌐 启动 Streamlit Web 界面...")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])


def run_report():
    """生成报告"""
    from reporter import DailyReporter
    
    print("📄 生成经济运行报告...")
    reporter = DailyReporter()
    report = reporter.generate_report()
    reporter.save_report(report)
    
    print("\n" + report)


def run_scheduler_service():
    """启动定时服务"""
    from scheduler import run_scheduler
    run_scheduler()


def main():
    parser = argparse.ArgumentParser(
        description='LocalEconSim - 区域经济动态内循环模拟器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py              # 运行模拟
  python main.py --web        # 启动Web界面
  python main.py --report     # 生成报告
  python main.py --schedule   # 启动定时服务
        """
    )
    
    parser.add_argument('--web', action='store_true', help='启动Web界面')
    parser.add_argument('--report', action='store_true', help='生成每日报告')
    parser.add_argument('--schedule', action='store_true', help='启动定时报告服务')
    parser.add_argument('--setup-cron', action='store_true', help='设置系统定时任务')
    
    args = parser.parse_args()
    
    if args.web:
        run_web()
    elif args.report:
        run_report()
    elif args.schedule:
        run_scheduler_service()
    elif args.setup_cron:
        from scheduler import setup_cron
        setup_cron()
    else:
        # 默认运行模拟
        run_simulation()
        print("\n💡 提示: 使用 --web 参数启动可视化界面")


if __name__ == "__main__":
    main()

"""
LocalEconSim - 定时报告服务
每天9:30自动发送经济运行报告
"""

import schedule
import time
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from reporter import send_daily_report
from message import send  # 使用OpenClaw的消息发送功能


def daily_report_job():
    """每日报告任务"""
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 生成每日经济报告...")
    
    try:
        report = send_daily_report()
        print("✅ 报告生成完成")
        
        # 发送报告 (通过OpenClaw message工具)
        # 注意：实际发送需要在OpenClaw环境中运行
        print("📤 报告内容预览:")
        print("-" * 50)
        print(report[:500] + "..." if len(report) > 500 else report)
        print("-" * 50)
        
        return report
        
    except Exception as e:
        error_msg = f"❌ 报告生成失败: {str(e)}"
        print(error_msg)
        return error_msg


def run_scheduler():
    """运行定时调度器"""
    print("=" * 60)
    print("🕘 LocalEconSim 定时报告服务启动")
    print("📅 每日报告时间: 09:30")
    print("⏹️  按 Ctrl+C 停止")
    print("=" * 60)
    
    # 设置定时任务 - 每天9:30
    schedule.every().day.at("09:30").do(daily_report_job)
    
    # 首次运行立即生成一次报告
    print("\n🚀 首次运行，立即生成报告...")
    daily_report_job()
    
    # 进入调度循环
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次


def setup_cron():
    """设置系统cron任务 (Unix/Linux/Mac)"""
    import subprocess
    
    # 获取当前脚本的绝对路径
    script_path = os.path.abspath(__file__)
    python_path = sys.executable
    
    # 构建cron表达式: 每天9:30运行
    cron_line = f"30 9 * * * cd {os.path.dirname(script_path)} && {python_path} {script_path} --run-once >> cron.log 2>&1"
    
    # 读取现有crontab
    try:
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        existing = result.stdout if result.returncode == 0 else ""
    except:
        existing = ""
    
    # 检查是否已存在
    if script_path in existing:
        print("✅ cron任务已存在")
        return
    
    # 添加新任务
    new_crontab = existing + "\n" + cron_line + "\n"
    
    # 写入crontab
    subprocess.run(['crontab', '-'], input=new_crontab, text=True)
    print("✅ cron任务已设置: 每天9:30自动发送报告")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='LocalEconSim 定时报告服务')
    parser.add_argument('--run-once', action='store_true', help='运行一次报告生成')
    parser.add_argument('--setup-cron', action='store_true', help='设置系统cron任务')
    
    args = parser.parse_args()
    
    if args.setup_cron:
        setup_cron()
    elif args.run_once:
        daily_report_job()
    else:
        run_scheduler()

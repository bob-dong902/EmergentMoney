#!/usr/bin/env python3
"""
OpenClaw Cron Task - LocalEconSim Daily Report
每天9:30自动发送经济运行报告到Feishu
"""

import subprocess
import sys
import os

def generate_and_send_report():
    """生成报告并通过message工具发送"""
    
    # 切换到项目目录
    project_dir = os.path.expanduser("~/github/EmergentMoney")
    os.chdir(project_dir)
    
    # 运行报告生成
    result = subprocess.run(
        [sys.executable, "reporter.py"],
        capture_output=True,
        text=True
    )
    
    report = result.stdout
    
    if result.returncode != 0:
        report = f"⚠️ 报告生成出现警告:\n{result.stderr}\n\n部分报告:\n{report}"
    
    # 输出报告 (OpenClaw会捕获并发送到消息渠道)
    print(report)
    
    return report

if __name__ == "__main__":
    generate_and_send_report()

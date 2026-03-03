#!/usr/bin/env python3
"""OpenClaw Daily Report Task for LocalEconSim"""
import sys
import os
sys.path.insert(0, os.path.expanduser("~/github/EmergentMoney"))

from reporter import DailyReporter

def main():
    try:
        reporter = DailyReporter()
        report = reporter.generate_report()
        reporter.save_report(report)
        # 输出报告（OpenClaw会捕获并发送到消息渠道）
        print(report)
        return 0
    except Exception as e:
        print(f"❌ 报告生成失败: {e}")
        return 1

if __name__ == "__main__":
    exit(main())

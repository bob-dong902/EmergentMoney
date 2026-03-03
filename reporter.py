"""
LocalEconSim - 每日报告生成与发送模块
"""

import yaml
import pandas as pd
from datetime import datetime
import json
import os
from simulator import EconomySimulator


class DailyReporter:
    """每日报告生成器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.report_config = self.config.get('reporting', {})
        self.results_file = "simulation_results.csv"
        self.summary_file = "simulation_results_summary.json"
    
    def load_data(self):
        """加载模拟数据"""
        if not os.path.exists(self.results_file):
            # 如果没有数据，先运行模拟
            print("🚀 首次运行，生成模拟数据...")
            sim = EconomySimulator()
            sim.run()
            sim.save_results()
        
        self.df = pd.read_csv(self.results_file)
        
        if os.path.exists(self.summary_file):
            with open(self.summary_file) as f:
                self.summary = json.load(f)
        else:
            self.summary = {}
    
    def generate_report(self) -> str:
        """生成报告文本"""
        self.load_data()
        
        if len(self.df) == 0:
            return "暂无数据"
        
        # 获取最新一天的数据
        latest = self.df.iloc[-1]
        
        # 计算最近7天平均
        last_7_days = self.df.tail(7)
        avg_gdp_7d = last_7_days['daily_transactions'].mean()
        avg_leakage_7d = last_7_days['daily_leakage'].mean()
        
        # 获取年初至今
        current_day = int(latest['day'])
        year_start_day = ((current_day - 1) // 365) * 365 + 1
        year_data = self.df[self.df['day'] >= year_start_day]
        year_gdp = year_data['daily_transactions'].sum()
        
        # 计算货币周转率
        turnover_rate = latest['daily_transactions'] / latest['total_capital'] if latest['total_capital'] > 0 else 0
        
        # 构建报告
        report = f"""
📊 **LocalEconSim 经济运行日报** 📊
*报告时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*

---

**📈 核心指标 (第 {current_day} 天)**

💰 **本地剩余资金:** {latest['total_capital']:,.0f} 
   └ 初始资金: {self.summary.get('initial_capital', 1000000):,.0f} | 流失率: {(1-latest['total_capital']/self.summary.get('initial_capital', 1000000))*100:.1f}%

📉 **累计流失资金:** {latest['external_loss']:,.0f}

🏭 **工业技术等级:** {latest['industry_level']:,.1f}

📊 **平均漏损率:** {latest['avg_leakage_rate']*100:.2f}%

---

**💹 今日交易数据**

| 行业 | 日营收 |
|------|--------|
| 🌾 农业 | {latest['agriculture_revenue']:,.0f} |
| 🏭 工业 | {latest['industry_revenue']:,.0f} |
| 🍽️ 餐饮 | {latest['catering_revenue']:,.0f} |
| 📦 快递 | {latest['delivery_revenue']:,.0f} |
| 🎭 演艺 | {latest['show_revenue']:,.0f} |
| **合计(GDP)** | **{latest['daily_transactions']:,.0f}** |

---

**📊 趋势分析 (最近7天平均)**

- 日均GDP: {avg_gdp_7d:,.0f} 💰
- 日均漏损: {avg_leakage_7d:,.0f} 💰
- 货币周转率: {turnover_rate*100:.2f}%

**本年累计 (第 {((current_day-1)//365)+1} 年)**
- 年度GDP: {year_gdp:,.0f} 💰

---

**💡 分析洞察**
"""
        
        # 添加分析洞察
        insights = []
        
        # 1. 资金流失趋势
        if len(self.df) >= 30:
            last_30 = self.df.tail(30)
            leakage_trend = last_30['daily_leakage'].iloc[-1] - last_30['daily_leakage'].iloc[0]
            if leakage_trend < 0:
                insights.append(f"✅ 好消息：近30天日漏损呈下降趋势，工业技术进步正在减少资金外流")
            else:
                insights.append(f"⚠️ 注意：近30天日漏损仍在增加")
        
        # 2. 工业等级评估
        max_level = self.config['leakage']['max_industry_level']
        level_progress = (latest['industry_level'] / max_level) * 100
        insights.append(f"🏭 工业技术等级已达 {level_progress:.1f}%，漏损率降低 {(level_progress * 0.25):.1f}%")
        
        # 3. 经济活力
        if turnover_rate > 0.5:
            insights.append(f"🔥 货币周转活跃，经济活力良好")
        else:
            insights.append(f"💤 货币周转较慢，经济趋于保守")
        
        # 4. 预测
        if latest['total_capital'] > 100000:
            days_left = latest['total_capital'] / latest['daily_leakage'] if latest['daily_leakage'] > 0 else float('inf')
            if days_left < 365:
                insights.append(f"⚠️ 预警：按当前漏损速度，本地资金将在约 {days_left:.0f} 天后枯竭")
            else:
                insights.append(f"✅ 本地资金储备充足，预计可维持 {days_left:.0f} 天以上")
        
        report += "\n".join([f"• {insight}" for insight in insights])
        
        report += f"""

---

📁 *完整数据: simulation_results.csv*
🌐 *查看可视化: streamlit run app.py*
        """
        
        return report
    
    def save_report(self, report: str, filepath: str = None):
        """保存报告到文件"""
        if filepath is None:
            date_str = datetime.now().strftime('%Y%m%d')
            filepath = f"reports/daily_report_{date_str}.txt"
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"📄 报告已保存: {filepath}")
        return filepath


def send_daily_report():
    """生成并返回每日报告 (用于定时任务)"""
    reporter = DailyReporter()
    report = reporter.generate_report()
    reporter.save_report(report)
    return report


if __name__ == "__main__":
    # 测试运行
    reporter = DailyReporter()
    report = reporter.generate_report()
    print(report)
    reporter.save_report(report)

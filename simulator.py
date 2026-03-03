"""
LocalEconSim - 区域经济动态内循环模拟器
核心引擎模块
"""

import yaml
import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List
from datetime import datetime
import json


@dataclass
class Industry:
    """行业数据类"""
    name: str
    code: str
    population: int
    base_leakage: float
    daily_revenue: float = 0.0
    cumulative_revenue: float = 0.0
    tech_accumulation: float = 0.0  # 仅工业使用
    
    @property
    def current_leakage(self, industry_level: float = 0, max_level: float = 1000) -> float:
        """计算当前漏损率，受工业技术等级影响"""
        if self.code == 'industry':
            return self.base_leakage
        # 动态漏损公式: Current_Leakage = Base_Leakage * (1 - (Local_Industry_Level / Max_Level))
        reduction = industry_level / max_level
        return self.base_leakage * (1 - reduction)


@dataclass
class Resident:
    """居民数据类"""
    id: int
    industry: str
    daily_income: float
    savings: float = 0.0


class EconomySimulator:
    """经济模拟器主类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.sim_config = self.config['simulation']
        self.pop_dist = self.config['population_distribution']
        self.cons_config = self.config['consumption']
        self.cons_weights = self.config['consumption_weights']
        self.leakage_config = self.config['leakage']
        self.industry_config = self.config['industry']
        
        # 初始化状态
        self.day = 0
        self.total_capital = self.sim_config['initial_capital']
        self.external_loss = 0.0  # 流向外部市场的资金
        self.industries: Dict[str, Industry] = {}
        self.residents: List[Resident] = []
        self.history: List[Dict] = []
        
        self._initialize()
    
    def _initialize(self):
        """初始化经济体"""
        total_pop = self.sim_config['population']
        base_rates = self.leakage_config['base_rates']
        
        # 初始化各行业
        industry_configs = [
            ('agriculture', 'Agri', base_rates['agriculture']),
            ('industry', 'Indu', base_rates['industry']),
            ('catering', 'Catering', base_rates['catering']),
            ('delivery', 'Delivery', base_rates['delivery']),
            ('show', 'Show', base_rates['show']),
        ]
        
        resident_id = 0
        for key, code, leakage in industry_configs:
            pop_count = int(total_pop * self.pop_dist[key])
            self.industries[key] = Industry(
                name=key.capitalize(),
                code=code,
                population=pop_count,
                base_leakage=leakage
            )
            
            # 创建该行业的居民
            for _ in range(pop_count):
                self.residents.append(Resident(
                    id=resident_id,
                    industry=key,
                    daily_income=self.cons_config['income_per_capita']
                ))
                resident_id += 1
        
        print(f"✅ 经济体初始化完成")
        print(f"   总人口: {len(self.residents)}")
        print(f"   初始资金: {self.total_capital:,.0f} 💰")
        for key, ind in self.industries.items():
            print(f"   {ind.name} ({ind.code}): {ind.population}人, 基础漏损{ind.base_leakage*100:.1f}%")
    
    @property
    def industry_level(self) -> float:
        """获取当前工业技术等级"""
        return self.industries['industry'].tech_accumulation
    
    def get_current_leakage(self, industry_key: str) -> float:
        """获取指定行业的当前漏损率"""
        industry = self.industries[industry_key]
        if industry_key == 'industry':
            return industry.base_leakage
        return industry.current_leakage(
            self.industry_level, 
            self.leakage_config['max_industry_level']
        )
    
    def step(self) -> Dict:
        """执行一天的模拟"""
        self.day += 1
        
        # 重置当日营收
        for ind in self.industries.values():
            ind.daily_revenue = 0.0
        
        # 每日循环：居民消费
        daily_transactions = 0.0
        daily_leakage = 0.0
        
        for resident in self.residents:
            # 1. 居民获得收入
            income = resident.daily_income
            
            # 2. 生存必需支出 (购买农产品)
            survival_cost = self.cons_config['survival_cost']
            if self.total_capital >= survival_cost:
                self.industries['agriculture'].daily_revenue += survival_cost
                daily_transactions += survival_cost
                
                # 农业漏损
                agri_leakage_rate = self.get_current_leakage('agriculture')
                agri_leakage = survival_cost * agri_leakage_rate
                daily_leakage += agri_leakage
                self.external_loss += agri_leakage
                self.total_capital -= agri_leakage
                
                # 剩余给农业从业者
                agri_income = survival_cost - agri_leakage
            else:
                agri_income = 0
            
            # 3. 剩余资金按权重分配给服务业
            remaining = income - survival_cost
            if remaining > 0:
                weights = self.cons_weights
                total_weight = sum(weights.values())
                
                # 分配给餐饮
                catering_spend = remaining * (weights['catering'] / total_weight)
                self.industries['catering'].daily_revenue += catering_spend
                daily_transactions += catering_spend
                catering_leakage_rate = self.get_current_leakage('catering')
                catering_leakage = catering_spend * catering_leakage_rate
                daily_leakage += catering_leakage
                self.external_loss += catering_leakage
                
                # 分配给快递
                delivery_spend = remaining * (weights['delivery'] / total_weight)
                self.industries['delivery'].daily_revenue += delivery_spend
                daily_transactions += delivery_spend
                delivery_leakage_rate = self.get_current_leakage('delivery')
                delivery_leakage = delivery_spend * delivery_leakage_rate
                daily_leakage += delivery_leakage
                self.external_loss += delivery_leakage
                
                # 分配给演艺
                show_spend = remaining * (weights['show'] / total_weight)
                self.industries['show'].daily_revenue += show_spend
                daily_transactions += show_spend
                show_leakage_rate = self.get_current_leakage('show')
                show_leakage = show_spend * show_leakage_rate
                daily_leakage += show_leakage
                self.external_loss += show_leakage
        
        # 4. 计算各行业净收入 (扣除漏损)
        industry_net_income = {}
        for key, ind in self.industries.items():
            if key != 'agriculture':  # 农业已在上面处理
                leakage_rate = self.get_current_leakage(key)
                leakage = ind.daily_revenue * leakage_rate
                daily_leakage += leakage
                self.external_loss += leakage
                industry_net_income[key] = ind.daily_revenue - leakage
            else:
                industry_net_income[key] = ind.daily_revenue * (1 - self.get_current_leakage(key))
        
        # 5. 工业利润转化为技术积累
        ind_profit = industry_net_income.get('industry', 0)
        tech_addition = ind_profit * self.industry_config['tech_conversion_rate']
        self.industries['industry'].tech_accumulation += tech_addition
        
        # 6. 更新累计营收
        for key, ind in self.industries.items():
            if key == 'agriculture':
                ind.cumulative_revenue += ind.daily_revenue
            else:
                ind.cumulative_revenue += industry_net_income.get(key, 0)
        
        # 7. 计算本地剩余资金
        self.total_capital = (
            self.sim_config['initial_capital'] - self.external_loss
        )
        
        # 8. 记录历史
        record = {
            'day': self.day,
            'total_capital': self.total_capital,
            'external_loss': self.external_loss,
            'daily_transactions': daily_transactions,
            'daily_leakage': daily_leakage,
            'industry_level': self.industry_level,
            'avg_leakage_rate': self._calculate_avg_leakage(),
            'agriculture_revenue': self.industries['agriculture'].daily_revenue,
            'industry_revenue': self.industries['industry'].daily_revenue,
            'catering_revenue': self.industries['catering'].daily_revenue,
            'delivery_revenue': self.industries['delivery'].daily_revenue,
            'show_revenue': self.industries['show'].daily_revenue,
        }
        self.history.append(record)
        
        return record
    
    def _calculate_avg_leakage(self) -> float:
        """计算平均漏损率"""
        rates = [self.get_current_leakage(key) for key in self.industries.keys()]
        return np.mean(rates)
    
    def run(self, steps: int = None) -> pd.DataFrame:
        """运行模拟"""
        if steps is None:
            steps = self.sim_config['steps']
        
        print(f"\n🚀 开始模拟 {steps} 天...")
        
        for i in range(steps):
            self.step()
            if (i + 1) % 365 == 0:
                year = (i + 1) // 365
                print(f"   第 {year} 年完成 | 剩余资金: {self.total_capital:,.0f} 💰 | 工业等级: {self.industry_level:,.0f}")
        
        print(f"\n✅ 模拟完成!")
        print(f"   最终剩余资金: {self.total_capital:,.0f} 💰")
        print(f"   累计流失: {self.external_loss:,.0f} 💰")
        print(f"   工业技术等级: {self.industry_level:,.0f}")
        
        return pd.DataFrame(self.history)
    
    def get_summary(self) -> Dict:
        """获取模拟摘要"""
        if not self.history:
            return {}
        
        df = pd.DataFrame(self.history)
        
        return {
            'total_days': self.day,
            'initial_capital': self.sim_config['initial_capital'],
            'final_capital': self.total_capital,
            'total_loss': self.external_loss,
            'loss_rate': self.external_loss / self.sim_config['initial_capital'],
            'final_industry_level': self.industry_level,
            'final_avg_leakage': self._calculate_avg_leakage(),
            'total_gdp': df['daily_transactions'].sum(),
            'avg_daily_gdp': df['daily_transactions'].mean(),
        }
    
    def save_results(self, filepath: str = "simulation_results.csv"):
        """保存模拟结果"""
        df = pd.DataFrame(self.history)
        df.to_csv(filepath, index=False)
        print(f"📊 结果已保存至: {filepath}")
        
        # 同时保存摘要
        summary = self.get_summary()
        with open(filepath.replace('.csv', '_summary.json'), 'w') as f:
            json.dump(summary, f, indent=2)


if __name__ == "__main__":
    sim = EconomySimulator()
    df = sim.run()
    sim.save_results()
    print("\n📈 前5天数据预览:")
    print(df.head())

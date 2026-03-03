"""
LocalEconSim - Streamlit Web UI
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from simulator import EconomySimulator
import json
import os

st.set_page_config(
    page_title="LocalEconSim - 区域经济模拟器",
    page_icon="💰",
    layout="wide"
)

st.title("🏘️ LocalEconSim - 区域经济动态内循环模拟器")
st.markdown("---")

# 侧边栏配置
st.sidebar.header("⚙️ 模拟配置")

# 检查是否有已有结果
results_exist = os.path.exists("simulation_results.csv")

if st.sidebar.button("🚀 运行模拟 (10年)", type="primary"):
    with st.spinner("正在模拟经济运行..."):
        sim = EconomySimulator()
        df = sim.run()
        sim.save_results()
        st.session_state['sim_df'] = df
        st.session_state['sim_summary'] = sim.get_summary()
        st.success("✅ 模拟完成！")
    st.rerun()

if results_exist and 'sim_df' not in st.session_state:
    st.session_state['sim_df'] = pd.read_csv("simulation_results.csv")
    if os.path.exists("simulation_results_summary.json"):
        with open("simulation_results_summary.json") as f:
            st.session_state['sim_summary'] = json.load(f)

# 主界面
if 'sim_df' in st.session_state:
    df = st.session_state['sim_df']
    summary = st.session_state.get('sim_summary', {})
    
    # 仪表盘指标
    st.subheader("📊 核心指标")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💰 最终剩余资金", 
            f"{summary.get('final_capital', 0):,.0f}",
            f"-{(1-summary.get('final_capital', 0)/summary.get('initial_capital', 1))*100:.1f}%"
        )
    
    with col2:
        st.metric(
            "📉 累计流失资金", 
            f"{summary.get('total_loss', 0):,.0f}"
        )
    
    with col3:
        st.metric(
            "🏭 工业技术等级", 
            f"{summary.get('final_industry_level', 0):,.0f}"
        )
    
    with col4:
        st.metric(
            "📈 平均漏损率", 
            f"{summary.get('final_avg_leakage', 0)*100:.2f}%"
        )
    
    st.markdown("---")
    
    # 图表区域
    st.subheader("📈 经济走势图")
    
    # 图表A: 本地总资金演变
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=df['day'],
        y=df['total_capital'],
        mode='lines',
        name='本地剩余资金',
        line=dict(color='#2ecc71', width=2)
    ))
    fig1.add_trace(go.Scatter(
        x=df['day'],
        y=df['external_loss'],
        mode='lines',
        name='累计流失资金',
        line=dict(color='#e74c3c', width=2)
    ))
    fig1.update_layout(
        title="💰 本地总资金与流失资金演变",
        xaxis_title="天数",
        yaxis_title="资金 (💰)",
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig1, use_container_width=True)
    
    # 图表B: 各行业产值堆叠面积图
    st.subheader("🏭 各行业产值分布")
    
    industry_cols = ['agriculture_revenue', 'industry_revenue', 'catering_revenue', 
                     'delivery_revenue', 'show_revenue']
    industry_names = ['农业 🌾', '工业 🏭', '餐饮 🍽️', '快递 📦', '演艺 🎭']
    
    fig2 = go.Figure()
    colors = ['#27ae60', '#3498db', '#e67e22', '#9b59b6', '#e74c3c']
    
    for col, name, color in zip(industry_cols, industry_names, colors):
        fig2.add_trace(go.Scatter(
            x=df['day'],
            y=df[col],
            mode='lines',
            name=name,
            stackgroup='one',
            fillcolor=color,
            line=dict(width=0.5, color=color)
        ))
    
    fig2.update_layout(
        title="📊 各行业日产值堆叠图",
        xaxis_title="天数",
        yaxis_title="日产值 (💰)",
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig2, use_container_width=True)
    
    # 详细数据表
    st.subheader("📋 每日详细数据")
    
    # 添加年份列
    df_display = df.copy()
    df_display['year'] = (df_display['day'] / 365).astype(int) + 1
    df_display['date'] = df_display.apply(lambda x: f"第{x['year']}年-第{x['day']%365 or 365}天", axis=1)
    
    # 重命名列
    df_display = df_display.rename(columns={
        'day': '天数',
        'total_capital': '本地剩余资金',
        'external_loss': '累计流失',
        'daily_transactions': '日交易额(GDP)',
        'daily_leakage': '日漏损',
        'industry_level': '工业等级',
        'avg_leakage_rate': '平均漏损率',
        'agriculture_revenue': '农业营收',
        'industry_revenue': '工业营收',
        'catering_revenue': '餐饮营收',
        'delivery_revenue': '快递营收',
        'show_revenue': '演艺营收',
    })
    
    # 显示最后30天
    st.dataframe(
        df_display[['date', '本地剩余资金', '日交易额(GDP)', '工业等级', '平均漏损率']].tail(30),
        use_container_width=True,
        height=400
    )
    
    # 导出按钮
    col1, col2 = st.columns([1, 5])
    with col1:
        with open("simulation_results.csv", "rb") as f:
            st.download_button(
                "⬇️ 下载CSV数据",
                f,
                file_name="simulation_results.csv",
                mime="text/csv"
            )

else:
    # 欢迎页面
    st.info("👈 点击侧边栏的『运行模拟』按钮开始10年经济模拟！")
    
    st.markdown("""
    ### 🎯 模拟说明
    
    这是一个**区域经济动态内循环模拟器**，模拟一个拥有100万初始资金的半封闭经济体：
    
    **五个行业：**
    - 🌾 **农业**：提供生存必需品，漏损率最低
    - 🏭 **工业**：利润50%转化为技术积累，带动整体效率提升
    - 🍽️ **餐饮**、📦 **快递**、🎭 **演艺**：高频服务业
    
    **核心机制：**
    1. 每日居民消费 → 扣除生存必需(农业) → 剩余分配给服务业
    2. 每笔交易有"漏损"流向外部市场
    3. 工业技术提升 → 全行业漏损率下降
    
    **观察指标：**
    - 本地资金何时停止流失？
    - 工业技术能否拯救本地经济？
    """)

# 页脚
st.markdown("---")
st.caption("LocalEconSim - EmergentMoney Project | 经济模拟器 v1.0")

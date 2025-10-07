"""
图表服务模块
提供健身数据可视化功能
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
from typing import Dict, List, Tuple
import tkinter as tk


class ChartService:
    """图表服务类，负责生成各种健身数据图表"""
    
    def __init__(self):
        self.chart_dir = "data/charts"
        if not os.path.exists(self.chart_dir):
            os.makedirs(self.chart_dir)
    
    def generate_mock_data(self, days: int = 5) -> Dict:
        """生成模拟健身数据"""
        # 生成最近5天的日期
        dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') 
                for i in range(days-1, -1, -1)]
        
        # 模拟体重数据（轻微波动）
        base_weight = 70.0
        weight_data = []
        for i in range(days):
            variation = np.random.normal(0, 0.3)
            weight_data.append(round(base_weight + variation, 1))
        
        # 模拟卡路里消耗数据
        calorie_data = []
        for i in range(days):
            base_calories = np.random.randint(200, 600)
            calorie_data.append(base_calories)
        
        # 模拟运动时长数据（分钟）
        duration_data = []
        for i in range(days):
            base_duration = np.random.randint(20, 90)
            duration_data.append(base_duration)
        
        return {
            'dates': dates,
            'weight': weight_data,
            'calories': calorie_data,
            'duration': duration_data
        }
    
    def create_weight_trend_chart(self, data: Dict) -> plt.Figure:
        """创建体重趋势折线图"""
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=80)
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        dates = [datetime.strptime(d, '%Y-%m-%d') for d in data['dates']]
        
        ax.plot(dates, data['weight'], marker='o', linewidth=2, markersize=6, 
                color='#3498db', markerfacecolor='#2980b9')
        
        ax.set_title('体重变化趋势 (最近5天)', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('体重 (kg)', fontsize=12)
        
        # 格式化x轴日期
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator())
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        # 添加网格
        ax.grid(True, alpha=0.3)
        
        # 设置y轴范围
        weight_min, weight_max = min(data['weight']), max(data['weight'])
        y_margin = (weight_max - weight_min) * 0.1
        ax.set_ylim(weight_min - y_margin, weight_max + y_margin)
        
        # 美化图表
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        return fig
    
    def create_calorie_bar_chart(self, data: Dict) -> plt.Figure:
        """创建卡路里消耗柱状图"""
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=80)
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        dates = [d.split('-')[1] + '-' + d.split('-')[2] for d in data['dates']]  # 显示月-日
        
        bars = ax.bar(dates, data['calories'], color='#e74c3c', alpha=0.8, 
                     edgecolor='#c0392b', linewidth=1)
        
        ax.set_title('每日卡路里消耗 (最近5天)', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('卡路里 (kcal)', fontsize=12)
        
        # 在柱子上显示数值
        for bar, value in zip(bars, data['calories']):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                   f'{value}', ha='center', va='bottom', fontweight='bold')
        
        # 美化图表
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        return fig
    
    def create_duration_bar_chart(self, data: Dict) -> plt.Figure:
        """创建运动时长柱状图"""
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=80)
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        dates = [d.split('-')[1] + '-' + d.split('-')[2] for d in data['dates']]  # 显示月-日
        
        bars = ax.bar(dates, data['duration'], color='#27ae60', alpha=0.8,
                     edgecolor='#229954', linewidth=1)
        
        ax.set_title('每日运动时长 (最近5天)', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('时长 (分钟)', fontsize=12)
        
        # 在柱子上显示数值
        for bar, value in zip(bars, data['duration']):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                   f'{value}分', ha='center', va='bottom', fontweight='bold')
        
        # 美化图表
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        return fig
    
    def embed_chart_in_tkinter(self, parent_frame: tk.Widget, chart_type: str) -> None:
        """将图表嵌入到Tkinter窗口中"""
        # 清除现有图表
        for widget in parent_frame.winfo_children():
            widget.destroy()
        
        # 生成模拟数据
        data = self.generate_mock_data(5)
        
        # 根据类型生成图表
        if chart_type == "weight":
            fig = self.create_weight_trend_chart(data)
        elif chart_type == "calories":
            fig = self.create_calorie_bar_chart(data)
        elif chart_type == "duration":
            fig = self.create_duration_bar_chart(data)
        else:
            return
        
        # 创建matplotlib画布
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        # 调整画布大小
        canvas.get_tk_widget().configure(width=650, height=400)
        
        # 保存图表引用防止垃圾回收
        parent_frame.chart_canvas = canvas
        parent_frame.chart_fig = fig

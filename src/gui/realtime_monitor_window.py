#coding:utf-8

import tkinter as tk
from tkinter import ttk
import threading
import time
import random
from datetime import datetime, timedelta

class RealtimeMonitorWindow:
    """实时健身数据监控窗口"""
    
    def __init__(self, parent, equipment_type, username, main_window=None):
        self.parent = parent
        self.equipment_type = equipment_type
        self.username = username
        self.main_window = main_window  # 主窗口引用
        self.is_running = False
        self.start_time = None
        self.thread = None
        
        # 创建新窗口
        self.window = tk.Toplevel(parent)
        self.window.title(f"{equipment_type} - 实时数据监控")
        self.window.geometry("500x400")
        self.window.configure(bg='#f8f9fa')
        self.window.resizable(False, False)
        
        # 设置窗口居中
        self.center_window()
        
        # 绑定关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 创建界面
        self.create_widgets()
        
        # 开始监控
        self.start_monitoring()
    
    def center_window(self):
        """窗口居中显示"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """创建界面组件"""
        # 主标题
        title_frame = tk.Frame(self.window, bg='#f8f9fa')
        title_frame.pack(fill='x', padx=20, pady=15)
        
        title_label = tk.Label(title_frame, text=f"{self.equipment_type} 实时监控", 
                              font=('Microsoft YaHei', 16, 'bold'),
                              fg='#2c3e50', bg='#f8f9fa')
        title_label.pack()
        
        # 用户信息
        user_label = tk.Label(title_frame, text=f"用户: {self.username}", 
                             font=('Microsoft YaHei', 10),
                             fg='#7f8c8d', bg='#f8f9fa')
        user_label.pack()
        
        # 数据展示区域
        data_frame = tk.Frame(self.window, bg='#f8f9fa')
        data_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # 运动时间（大显示）
        time_frame = tk.LabelFrame(data_frame, text="运动时间", 
                                  font=('Microsoft YaHei', 12, 'bold'),
                                  fg='#2c3e50', bg='#ffffff', 
                                  relief='raised', bd=2)
        time_frame.pack(fill='x', pady=10)
        
        self.time_display = tk.Label(time_frame, text="00:00:00", 
                                    font=('Microsoft YaHei', 24, 'bold'),
                                    fg='#e74c3c', bg='#ffffff')
        self.time_display.pack(pady=15)
        
        # 其他数据网格
        self.data_frame = tk.Frame(data_frame, bg='#f8f9fa')
        self.data_frame.pack(fill='both', expand=True)
        
        # 根据器材类型创建不同的数据显示
        self.create_equipment_specific_data()
        
        # 控制按钮
        control_frame = tk.Frame(self.window, bg='#f8f9fa')
        control_frame.pack(fill='x', padx=20, pady=15)
        
        self.pause_btn = tk.Button(control_frame, text="暂停监控", 
                                  command=self.toggle_pause,
                                  font=('Microsoft YaHei', 10),
                                  bg='#f39c12', fg='white',
                                  relief='raised', bd=2, padx=20)
        self.pause_btn.pack(side='left', padx=5)
        
        close_btn = tk.Button(control_frame, text="关闭监控", 
                             command=self.on_closing,
                             font=('Microsoft YaHei', 10),
                             bg='#e74c3c', fg='white',
                             relief='raised', bd=2, padx=20)
        close_btn.pack(side='right', padx=5)
        
        # 状态栏
        status_frame = tk.Frame(self.window, bg='#34495e', height=30)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="监控中...", 
                                    font=('Microsoft YaHei', 9),
                                    fg='white', bg='#34495e')
        self.status_label.pack(side='left', padx=10, pady=5)
        
        self.connection_label = tk.Label(status_frame, text="● 已连接", 
                                        font=('Microsoft YaHei', 9),
                                        fg='#27ae60', bg='#34495e')
        self.connection_label.pack(side='right', padx=10, pady=5)
    
    def create_equipment_specific_data(self):
        """根据器材类型创建专用数据显示"""
        if self.equipment_type == "跑步机":
            self.create_treadmill_data()
        elif self.equipment_type == "健身车":
            self.create_bike_data()
        elif self.equipment_type == "哑铃":
            self.create_dumbbell_data()
    
    def create_treadmill_data(self):
        """创建跑步机专用数据显示"""
        # 心率
        heart_frame = tk.LabelFrame(self.data_frame, text="心率", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg='#2c3e50', bg='#ffffff',
                                   relief='groove', bd=1)
        heart_frame.grid(row=0, column=0, padx=10, pady=5, sticky='ew')
        
        self.heart_rate_label = tk.Label(heart_frame, text="-- bpm", 
                                        font=('Microsoft YaHei', 14, 'bold'),
                                        fg='#e74c3c', bg='#ffffff')
        self.heart_rate_label.pack(pady=10)
        
        # 速度
        speed_frame = tk.LabelFrame(self.data_frame, text="速度", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg='#2c3e50', bg='#ffffff',
                                   relief='groove', bd=1)
        speed_frame.grid(row=0, column=1, padx=10, pady=5, sticky='ew')
        
        self.speed_label = tk.Label(speed_frame, text="-- km/h", 
                                   font=('Microsoft YaHei', 14, 'bold'),
                                   fg='#3498db', bg='#ffffff')
        self.speed_label.pack(pady=10)
        
        # 距离
        distance_frame = tk.LabelFrame(self.data_frame, text="距离", 
                                      font=('Microsoft YaHei', 10, 'bold'),
                                      fg='#2c3e50', bg='#ffffff',
                                      relief='groove', bd=1)
        distance_frame.grid(row=0, column=2, padx=10, pady=5, sticky='ew')
        
        self.distance_label = tk.Label(distance_frame, text="-- km", 
                                      font=('Microsoft YaHei', 14, 'bold'),
                                      fg='#27ae60', bg='#ffffff')
        self.distance_label.pack(pady=10)
        
        # 卡路里
        calorie_frame = tk.LabelFrame(self.data_frame, text="卡路里", 
                                     font=('Microsoft YaHei', 10, 'bold'),
                                     fg='#2c3e50', bg='#ffffff',
                                     relief='groove', bd=1)
        calorie_frame.grid(row=1, column=0, padx=10, pady=5, sticky='ew')
        
        self.calorie_label = tk.Label(calorie_frame, text="-- kcal", 
                                     font=('Microsoft YaHei', 14, 'bold'),
                                     fg='#f39c12', bg='#ffffff')
        self.calorie_label.pack(pady=10)
        
        # 配置网格权重
        self.data_frame.columnconfigure(0, weight=1)
        self.data_frame.columnconfigure(1, weight=1)
        self.data_frame.columnconfigure(2, weight=1)
    
    def create_bike_data(self):
        """创建健身车专用数据显示"""
        # 心率
        heart_frame = tk.LabelFrame(self.data_frame, text="心率", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg='#2c3e50', bg='#ffffff',
                                   relief='groove', bd=1)
        heart_frame.grid(row=0, column=0, padx=10, pady=5, sticky='ew')
        
        self.heart_rate_label = tk.Label(heart_frame, text="-- bpm", 
                                        font=('Microsoft YaHei', 14, 'bold'),
                                        fg='#e74c3c', bg='#ffffff')
        self.heart_rate_label.pack(pady=10)
        
        # 速度
        speed_frame = tk.LabelFrame(self.data_frame, text="速度", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg='#2c3e50', bg='#ffffff',
                                   relief='groove', bd=1)
        speed_frame.grid(row=0, column=1, padx=10, pady=5, sticky='ew')
        
        self.speed_label = tk.Label(speed_frame, text="-- km/h", 
                                   font=('Microsoft YaHei', 14, 'bold'),
                                   fg='#3498db', bg='#ffffff')
        self.speed_label.pack(pady=10)
        
        # 阻力等级
        resistance_frame = tk.LabelFrame(self.data_frame, text="阻力等级", 
                                        font=('Microsoft YaHei', 10, 'bold'),
                                        fg='#2c3e50', bg='#ffffff',
                                        relief='groove', bd=1)
        resistance_frame.grid(row=0, column=2, padx=10, pady=5, sticky='ew')
        
        self.resistance_label = tk.Label(resistance_frame, text="-- 级", 
                                        font=('Microsoft YaHei', 14, 'bold'),
                                        fg='#9b59b6', bg='#ffffff')
        self.resistance_label.pack(pady=10)
        
        # 卡路里
        calorie_frame = tk.LabelFrame(self.data_frame, text="卡路里", 
                                     font=('Microsoft YaHei', 10, 'bold'),
                                     fg='#2c3e50', bg='#ffffff',
                                     relief='groove', bd=1)
        calorie_frame.grid(row=1, column=0, padx=10, pady=5, sticky='ew')
        
        self.calorie_label = tk.Label(calorie_frame, text="-- kcal", 
                                     font=('Microsoft YaHei', 14, 'bold'),
                                     fg='#f39c12', bg='#ffffff')
        self.calorie_label.pack(pady=10)
        
        # 配置网格权重
        self.data_frame.columnconfigure(0, weight=1)
        self.data_frame.columnconfigure(1, weight=1)
        self.data_frame.columnconfigure(2, weight=1)
    
    def create_dumbbell_data(self):
        """创建哑铃专用数据显示"""
        # 心率
        heart_frame = tk.LabelFrame(self.data_frame, text="心率", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg='#2c3e50', bg='#ffffff',
                                   relief='groove', bd=1)
        heart_frame.grid(row=0, column=0, padx=10, pady=5, sticky='ew')
        
        self.heart_rate_label = tk.Label(heart_frame, text="-- bpm", 
                                        font=('Microsoft YaHei', 14, 'bold'),
                                        fg='#e74c3c', bg='#ffffff')
        self.heart_rate_label.pack(pady=10)
        
        # 重量等级
        weight_frame = tk.LabelFrame(self.data_frame, text="重量等级", 
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    fg='#2c3e50', bg='#ffffff',
                                    relief='groove', bd=1)
        weight_frame.grid(row=0, column=1, padx=10, pady=5, sticky='ew')
        
        self.weight_label = tk.Label(weight_frame, text="-- kg", 
                                    font=('Microsoft YaHei', 14, 'bold'),
                                    fg='#3498db', bg='#ffffff')
        self.weight_label.pack(pady=10)
        
        # 动作次数
        reps_frame = tk.LabelFrame(self.data_frame, text="动作次数", 
                                  font=('Microsoft YaHei', 10, 'bold'),
                                  fg='#2c3e50', bg='#ffffff',
                                  relief='groove', bd=1)
        reps_frame.grid(row=0, column=2, padx=10, pady=5, sticky='ew')
        
        self.reps_label = tk.Label(reps_frame, text="-- 次", 
                                  font=('Microsoft YaHei', 14, 'bold'),
                                  fg='#27ae60', bg='#ffffff')
        self.reps_label.pack(pady=10)
        
        # 卡路里
        calorie_frame = tk.LabelFrame(self.data_frame, text="卡路里", 
                                     font=('Microsoft YaHei', 10, 'bold'),
                                     fg='#2c3e50', bg='#ffffff',
                                     relief='groove', bd=1)
        calorie_frame.grid(row=1, column=0, padx=10, pady=5, sticky='ew')
        
        self.calorie_label = tk.Label(calorie_frame, text="-- kcal", 
                                     font=('Microsoft YaHei', 14, 'bold'),
                                     fg='#f39c12', bg='#ffffff')
        self.calorie_label.pack(pady=10)
        
        # 配置网格权重
        self.data_frame.columnconfigure(0, weight=1)
        self.data_frame.columnconfigure(1, weight=1)
        self.data_frame.columnconfigure(2, weight=1)
    
    def start_monitoring(self):
        """开始监控"""
        self.is_running = True
        # 如果主窗口有训练在进行，使用主窗口的开始时间
        if self.main_window and self.main_window.current_workout:
            self.start_time = self.main_window.current_workout['start_time']
        else:
            self.start_time = datetime.now()
        
        self.thread = threading.Thread(target=self.monitor_loop, daemon=True)
        self.thread.start()
    
    def stop_monitoring(self):
        """停止监控"""
        self.is_running = False
        self.status_label.config(text="训练已结束")
        self.connection_label.config(text="● 已断开")
    
    def monitor_loop(self):
        """监控循环"""
        while self.is_running:
            # 优先使用主窗口的训练开始时间
            if self.main_window and self.main_window.current_workout:
                start_time = self.main_window.current_workout['start_time']
                if self.main_window.current_workout.get('is_running', False):
                    # 计算运动时间
                    elapsed = datetime.now() - start_time
                    time_str = str(elapsed).split('.')[0]  # 精确到秒
                    
                    # 更新界面（需要在主线程中执行）
                    self.window.after(0, self.update_time_display, time_str)
                    
                    # 生成模拟数据
                    self.window.after(0, self.update_simulated_data, elapsed)
                else:
                    # 训练已结束，停止监控
                    self.window.after(0, self.stop_monitoring)
                    break
            elif self.start_time:
                # 使用监控窗口自己的开始时间（兼容模式）
                elapsed = datetime.now() - self.start_time
                time_str = str(elapsed).split('.')[0]  # 精确到秒
                
                # 更新界面（需要在主线程中执行）
                self.window.after(0, self.update_time_display, time_str)
                
                # 生成模拟数据
                self.window.after(0, self.update_simulated_data, elapsed)
            
            time.sleep(1)  # 每秒更新一次
    
    def update_time_display(self, time_str):
        """更新时间显示"""
        self.time_display.config(text=time_str)
    
    def update_simulated_data(self, elapsed):
        """更新模拟数据"""
        if not self.is_running:
            return
        
        elapsed_seconds = elapsed.total_seconds()
        
        # 心率模拟 (120-160 bpm)
        heart_rate = int(120 + random.randint(-10, 40) + (elapsed_seconds % 30) * 0.5)
        if hasattr(self, 'heart_rate_label'):
            self.heart_rate_label.config(text=f"{heart_rate} bpm")
        
        # 根据器材类型更新不同数据
        if self.equipment_type == "跑步机":
            self.update_treadmill_data(elapsed_seconds)
        elif self.equipment_type == "健身车":
            self.update_bike_data(elapsed_seconds)
        elif self.equipment_type == "哑铃":
            self.update_dumbbell_data(elapsed_seconds)
    
    def update_treadmill_data(self, elapsed_seconds):
        """更新跑步机数据"""
        # 速度模拟 (6-12 km/h)
        speed = round(6 + (elapsed_seconds % 60) * 0.1, 1)
        if hasattr(self, 'speed_label'):
            self.speed_label.config(text=f"{speed} km/h")
        
        # 距离计算
        distance = round(speed * elapsed_seconds / 3600, 2)
        if hasattr(self, 'distance_label'):
            self.distance_label.config(text=f"{distance} km")
        
        # 卡路里计算
        calories = int(distance * 60 + elapsed_seconds * 0.05)
        if hasattr(self, 'calorie_label'):
            self.calorie_label.config(text=f"{calories} kcal")
    
    def update_bike_data(self, elapsed_seconds):
        """更新健身车数据"""
        # 速度模拟 (15-25 km/h)
        speed = round(15 + (elapsed_seconds % 45) * 0.2, 1)
        if hasattr(self, 'speed_label'):
            self.speed_label.config(text=f"{speed} km/h")
        
        # 阻力等级模拟 (1-10级)
        resistance = int(1 + (elapsed_seconds % 30) * 0.3)
        if hasattr(self, 'resistance_label'):
            self.resistance_label.config(text=f"{resistance} 级")
        
        # 卡路里计算
        calories = int(speed * elapsed_seconds * 0.3)
        if hasattr(self, 'calorie_label'):
            self.calorie_label.config(text=f"{calories} kcal")
    
    def update_dumbbell_data(self, elapsed_seconds):
        """更新哑铃数据"""
        # 重量等级模拟 (5-25 kg)
        weight = int(5 + (elapsed_seconds % 20) * 1)
        if hasattr(self, 'weight_label'):
            self.weight_label.config(text=f"{weight} kg")
        
        # 动作次数模拟
        reps = int(elapsed_seconds / 3)  # 每3秒一次动作
        if hasattr(self, 'reps_label'):
            self.reps_label.config(text=f"{reps} 次")
        
        # 卡路里计算
        calories = int(weight * reps * 0.5)
        if hasattr(self, 'calorie_label'):
            self.calorie_label.config(text=f"{calories} kcal")
    
    def toggle_pause(self):
        """切换暂停状态"""
        if self.is_running:
            self.is_running = False
            self.pause_btn.config(text="继续监控")
            self.status_label.config(text="已暂停")
        else:
            self.is_running = True
            self.pause_btn.config(text="暂停监控")
            self.status_label.config(text="监控中...")
            # 重新开始监控线程
            if not self.thread or not self.thread.is_alive():
                self.thread = threading.Thread(target=self.monitor_loop, daemon=True)
                self.thread.start()
    
    def on_closing(self):
        """关闭窗口"""
        self.is_running = False
        self.window.destroy()


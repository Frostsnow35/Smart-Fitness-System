import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading
import os
from PIL import Image, ImageTk
from src.services.log_storage import log_storage
from src.services.chart_service import ChartService
from src.services.permission_service import PermissionService
from src.services.voice_service import VoiceService
import time

class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.current_user = None
        self.current_panel = None
        self.panels = {}
        self.title_photo = None
        self.chart_service = ChartService()
        self.current_workout = None
        self.voice_service = VoiceService()
        self.voice_enabled = True
        self.current_selected_plan = None  # 当前选中的计划
        self.setup_window()
        self.create_widgets()
        self.update_time()
        
    def setup_window(self):
        self.root.title("智能健身系统 v1.0")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # 设置窗口居中
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_widgets(self):
        # 顶部导航
        self.create_top_bar()
        
        # 左侧导航面板
        self.create_navigation_panel()
        
        # 底部状态栏
        self.create_status_bar()
        
        # 中央工作区域
        self.create_main_content()
        
    def create_top_bar(self):
        top_frame = tk.Frame(self.root, bg='#ffffff', height=60)
        top_frame.pack(fill='x', padx=0, pady=0)
        top_frame.pack_propagate(False)
        
        # 顶部栏左侧：标题图片（等比例缩小）
        self.title_photo = None
        self.title_img_label = tk.Label(top_frame, bg='#ffffff')
        self.title_img_label.pack(side='left', padx=20, pady=7)
        
        try:
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
            img_path = os.path.join(base_dir, 'assets', 'png', 'title.png')
            if os.path.exists(img_path):
                img = Image.open(img_path)
                max_w, max_h = 420, 100
                img.thumbnail((max_w, max_h), Image.LANCZOS)
                self.title_photo = ImageTk.PhotoImage(img)
                self.title_img_label.configure(image=self.title_photo)
                # 保持引用，避免被GC
                self.title_img_label.image = self.title_photo
            else:
                # 如果图片不存在，显示文字标题
                self.title_img_label.config(text="智能健身系统", font=('Microsoft YaHei', 16, 'bold'), fg='#2c3e50')
        except Exception as e:
            # 如果图片加载失败，显示文字标题
            self.title_img_label.config(text="智能健身系统", font=('Microsoft YaHei', 16, 'bold'), fg='#2c3e50')
        
        # 用户信息
        self.user_info_label = tk.Label(top_frame, text="未登录", 
                                       font=('Microsoft YaHei', 10),
                                       fg='#2c3e50', bg='#ffffff')
        self.user_info_label.pack(side='right', padx=20, pady=20)
        
        # 时间显示
        self.time_label = tk.Label(top_frame, text="", 
                                  font=('Microsoft YaHei', 10),
                                  fg='#2c3e50', bg='#ffffff')
        self.time_label.pack(side='right', padx=10, pady=20)
        
        # 语音控制按钮
        self.voice_button = tk.Button(top_frame, text="语音开", 
                                     font=('Microsoft YaHei', 9),
                                     bg='#3498db', fg='white',
                                     command=self.toggle_voice)
        self.voice_button.pack(side='right', padx=10, pady=15)
        
    def create_navigation_panel(self):
        """创建左侧导航面板"""
        self.nav_frame = tk.Frame(self.root, bg='#34495e', width=200)
        self.nav_frame.pack(side='left', fill='y', padx=0, pady=0)
        self.nav_frame.pack_propagate(False)
        
        # 根据用户权限创建导航按钮
        self.create_navigation_buttons()
    
    def create_navigation_buttons(self):
        """根据用户权限创建导航按钮"""
        # 清除现有的导航按钮
        
        for widget in self.nav_frame.winfo_children():
            widget.destroy()
        
        base_nav_buttons = [
            ("仪表盘", "dashboard", self.show_dashboard),
            ("器材", "equipment", self.show_equipment)
        ]
        
        if self.current_user and PermissionService.is_user(self.current_user):
            user_nav_buttons = [
                ("计划", "workout", self.show_workout_plan),
                ("分析", "analysis", self.show_data_analysis)
            ]
            nav_buttons = base_nav_buttons + user_nav_buttons
        else:
            # 访客用户只能看到基础功能
            nav_buttons = base_nav_buttons
        
        # 创建导航按钮
        for text, key, command in nav_buttons:
            btn = tk.Button(self.nav_frame, text=text, 
                           font=('Microsoft YaHei', 11),
                           bg='#34495e', fg='white',
                           relief='flat', anchor='w',
                           command=command,
                           padx=20, pady=10)
            btn.pack(fill='x', padx=0, pady=2)
            btn.bind('<Enter>', lambda e, b=btn: self.on_button_hover(b, True))
            btn.bind('<Leave>', lambda e, b=btn: self.on_button_hover(b, False))
            
    def create_main_content(self):
        """创建中央工作区域"""
        self.content_frame = tk.Frame(self.root, bg='#2c3e50')
        self.content_frame.pack(side='right', fill='both', expand=True, padx=0, pady=0)
        
        # 默认显示仪表盘
        self.show_dashboard()
        
    def create_status_bar(self):
        """创建底部状态栏"""
        status_frame = tk.Frame(self.root, bg='#95a5a6', height=30)
        status_frame.pack(fill='x', side='bottom', padx=0, pady=0)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="就绪", 
                                    font=('Microsoft YaHei', 9),
                                    fg='white', bg='#95a5a6')
        self.status_label.pack(side='left', padx=10, pady=5)
        
        self.voice_status_label = tk.Label(status_frame, text="语音: 开", 
                                          font=('Microsoft YaHei', 9),
                                          fg='white', bg='#95a5a6')
        self.voice_status_label.pack(side='right', padx=10, pady=5)
        
    def on_button_hover(self, button, enter):
        """按钮悬停效果"""
        if enter:
            button.configure(bg='#3498db')
        else:
            button.configure(bg='#34495e')
            
    def update_time(self):
        """更新时间显示"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
        
    def toggle_voice(self):
        """切换语音状态"""
        self.voice_enabled = not self.voice_enabled
        self.voice_service.set_enabled(self.voice_enabled)
        
        current_text = self.voice_button.cget('text')
        if "开" in current_text:
            self.voice_button.config(text="语音关")
            self.voice_status_label.config(text="语音: 关闭")
            self.voice_service.speak_system_guide('voice_disabled')
        else:
            self.voice_button.config(text="语音开")
            self.voice_status_label.config(text="语音: 开启")
            self.voice_service.speak_system_guide('voice_enabled')
            
    def set_user(self, user):
        """设置当前用户"""
        self.current_user = user
        if user:
            try:
                username = user.username  # 对象形式
            except Exception:
                username = user.get('username', '用户') if isinstance(user, dict) else '用户'
            
            # 根据用户角色显示不同的欢迎信息
            if PermissionService.is_guest(user):
                self.user_info_label.config(text=f"访客模式 - {username}")
            else:
                self.user_info_label.config(text=f"欢迎回来, {username}")
        else:
            self.user_info_label.config(text="未登录")
        
        # 重新创建导航按钮（根据用户权限）
        self.create_navigation_buttons()
        
        # 重新显示当前面板以更新内容
        if self.current_panel == "dashboard":
            self.show_dashboard()
        elif self.current_panel == "equipment":
            self.show_equipment()
            
    def update_status(self, message):
        """更新状态栏信息"""
        self.status_label.config(text=message)
        
    def show_dashboard(self):
        self.clear_content()
        self.current_panel = "dashboard"
        self.update_status("仪表盘：查看健身概览")
        
        dashboard_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        dashboard_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_refresh_frame = tk.Frame(dashboard_frame, bg='#ecf0f1')
        title_refresh_frame.pack(fill='x', pady=(0, 20))
        
        # 标题
        if PermissionService.is_guest(self.current_user):
            title_text = "访客模式 - 健身仪表盘"
            title_color = '#95a5a6'
        else:
            title_text = "健身仪表盘"
            title_color = '#2c3e50'
            
        title_label = tk.Label(title_refresh_frame, text=title_text, 
                              font=('Microsoft YaHei', 18, 'bold'),
                              bg='#ecf0f1', fg=title_color)
        title_label.pack(side='left')
        
        # 刷新按钮区域
        refresh_btn_frame = tk.Frame(title_refresh_frame, bg='#ecf0f1')
        refresh_btn_frame.pack(side='right')
        
        # 刷新按钮
        refresh_btn = tk.Button(refresh_btn_frame, text="刷新数据")
        refresh_btn.config(command=self.refresh_dashboard_data)
        refresh_btn.config(font=('Microsoft YaHei', 11, 'bold'))
        refresh_btn.config(bg='#FF6B35', fg='white')
        refresh_btn.config(relief='raised', bd=2)
        refresh_btn.config(padx=20, pady=8)
        refresh_btn.pack(side='right', padx=10)
        
        # 今日统计（从日志文件实时聚合）
        username = None
        if isinstance(self.current_user, dict):
            username = self.current_user.get('username')
        else:
            try:
                username = self.current_user.username
            except Exception:
                username = None
        stats = {'today_duration_min': 0, 'today_calories': 0.0}
        if username:
            try:
                # 强制刷新，不使用缓存
                stats = log_storage.get_today_stats(username, force_refresh=True)
            except Exception:
                stats = {'today_duration_min': 0, 'today_calories': 0.0}
        
        # 今日概览
        overview_frame = tk.LabelFrame(dashboard_frame, text="今日概览", 
                                      font=('Microsoft YaHei', 12, 'bold'),
                                      bg='#ecf0f1', fg='#2c3e50')
        overview_frame.pack(fill='x', pady=(0, 20))
        
        # 概览数据
        overview_data = [
            ("运动时长", f"{stats['today_duration_min']:.1f}分钟", "#3498db"),
            ("消耗卡路里", f"{int(stats['today_calories'])}", "#e74c3c"),
            ("BMI指数", "22.5 (正常)", "#27ae60"),
            ("健身天数", "12", "#f39c12")
        ]
        
        for i, (label, value, color) in enumerate(overview_data):
            frame = tk.Frame(overview_frame, bg='#ecf0f1')
            frame.pack(side='left', fill='x', expand=True, padx=10, pady=10)
            
            tk.Label(frame, text=label, font=('Microsoft YaHei', 10),
                    bg='#ecf0f1', fg='#7f8c8d').pack()
            tk.Label(frame, text=value, font=('Microsoft YaHei', 14, 'bold'),
                    bg='#ecf0f1', fg=color).pack()
        
        # 访客用户注册提示
        if PermissionService.is_guest(self.current_user):
            guest_prompt_frame = tk.LabelFrame(dashboard_frame, text="升级提示", 
                                              font=('Microsoft YaHei', 12, 'bold'),
                                              bg='#ecf0f1', fg='#f39c12')
            guest_prompt_frame.pack(fill='x', pady=(0, 20))
            
            prompt_text = ("您正在使用访客模式，功能有限。\n"
                          "注册成为正式用户可获得更多功能：\n"
                          "个性化健身计划\n"
                          "详细数据分析统计\n"
                          "训练记录永久保存")
            
            prompt_label = tk.Label(guest_prompt_frame, text=prompt_text,
                                   font=('Microsoft YaHei', 10),
                                   bg='#ecf0f1', fg='#2c3e50',
                                   justify='left')
            prompt_label.pack(pady=(10, 5))
            
            # 注册按钮区域
            button_frame = tk.Frame(guest_prompt_frame, bg='#ecf0f1')
            button_frame.pack(pady=(5, 10))
            
            # 注册按钮
            register_btn = tk.Button(button_frame, text="立即注册",
                                   font=('Microsoft YaHei', 11, 'bold'),
                                   bg='#27ae60', fg='white',
                                   relief='raised', bd=2, padx=20, pady=8,
                                   command=self.open_register_from_guest)
            register_btn.pack(side='left', padx=(0, 10))
            
            # 登录按钮
            login_btn = tk.Button(button_frame, text="已有账户登录",
                                font=('Microsoft YaHei', 11),
                                bg='#3498db', fg='white',
                                relief='raised', bd=2, padx=15, pady=8,
                                command=self.open_login_from_guest)
            login_btn.pack(side='left')
                    
        quick_start_frame = tk.LabelFrame(dashboard_frame, text="快速开始", 
                                         font=('Microsoft YaHei', 12, 'bold'),
                                         bg='#ecf0f1', fg='#2c3e50')
        quick_start_frame.pack(fill='x', pady=(0, 20))
        
        if PermissionService.is_guest(self.current_user):
            quick_buttons = [
                ("跑步机", "#e74c3c"),
                ("哑铃", "#3498db"),
                ("健身车", "#27ae60")
            ]
        else:
            quick_buttons = [
                ("跑步机", "#e74c3c"),
                ("哑铃", "#3498db"),
                ("健身车", "#27ae60"),
                ("制定计划", "#f39c12")
            ]
        
        for text, color in quick_buttons:
            btn = tk.Button(quick_start_frame, text=text,
                           font=('Microsoft YaHei', 11),
                           bg=color, fg='white',
                           relief='flat', padx=20, pady=10,
                           command=lambda t=text: self.quick_start_action(t))
            btn.pack(side='left', padx=10, pady=10)
            
    def show_equipment(self):
        """显示器材面板"""
        self.clear_content()
        self.current_panel = "equipment"
        self.update_status("器材选择 - 选择健身器材")
        
        # 创建器材面板内容
        equipment_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        equipment_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 标题
        title_label = tk.Label(equipment_frame, text="健身器材", 
                              font=('Microsoft YaHei', 18, 'bold'),
                              bg='#ecf0f1', fg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # 器材选择区域
        equipment_data = [
            ("跑步机", "距离、速度、时间、卡路里", "#e74c3c"),
            ("哑铃", "重量、次数、组数、时间", "#3498db"),
            ("健身车", "距离、速度、心率、卡路里", "#27ae60")
        ]
        
        for i, (name, features, color) in enumerate(equipment_data):
            eq_frame = tk.LabelFrame(equipment_frame, text=name,
                                   font=('Microsoft YaHei', 12, 'bold'),
                                   bg='#ecf0f1', fg='#2c3e50')
            eq_frame.pack(fill='x', pady=10)
            
            # 器材信息
            info_frame = tk.Frame(eq_frame, bg='#ecf0f1')
            info_frame.pack(fill='x', padx=10, pady=10)
            
            tk.Label(info_frame, text=f"功能: {features}", 
                    font=('Microsoft YaHei', 10),
                    bg='#ecf0f1', fg='#7f8c8d').pack(anchor='w')
            
            status_label = tk.Label(info_frame, text="状态：空闲", 
                                   font=('Microsoft YaHei', 10),
                                   bg='#ecf0f1', fg='#27ae60')
            status_label.pack(anchor='w')
            
            # 按钮框架
            button_frame = tk.Frame(eq_frame, bg='#ecf0f1')
            button_frame.pack(fill='x', padx=10, pady=(0, 10))
            
            start_btn = tk.Button(button_frame, text="开始训练",
                                 font=('Microsoft YaHei', 11),
                                 bg=("#FFF44F" if name == "跑步机" else color), fg='black',
                                 relief='flat', padx=15, pady=5,
                                 command=lambda eq=name: self.start_equipment(eq))
            start_btn.pack(side='left', padx=(0, 5))
            
            # 实时监控按钮
            monitor_btn = tk.Button(button_frame, text="实时监控",
                                   font=('Microsoft YaHei', 11),
                                   bg='#3498db', fg='white',
                                   relief='flat', padx=15, pady=5,
                                   command=lambda eq=name: self.open_realtime_monitor(eq))
            monitor_btn.pack(side='left', padx=(0, 5))
            
            # 结束训练按钮
            end_btn = tk.Button(button_frame, text="结束训练",
                               font=('Microsoft YaHei', 11),
                               bg='#e74c3c', fg='white',
                               relief='flat', padx=15, pady=5,
                               command=self.end_equipment)
            end_btn.pack(side='left')
            
    def show_workout_plan(self):
        """显示健身计划"""
        if not PermissionService.has_permission(self.current_user, 'plan_creation'):
            messagebox.showinfo("权限不足", 
                              "访客用户无法使用健身计划"
                              "请注册成为正式用户以获得完整功能：\n"
                              "个性化健身计划\n"
                              "训练数据分析")
            return
            
        self.clear_content()
        self.current_panel = "workout"
        self.update_status("健身计划")
        
        # 创建健身计划面板内容
        plan_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        plan_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 标题
        title_label = tk.Label(plan_frame, text="健身计划", 
                              font=('Microsoft YaHei', 18, 'bold'),
                              bg='#ecf0f1', fg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # 我的计划
        my_plans_frame = tk.LabelFrame(plan_frame, text="我的计划", 
                                      font=('Microsoft YaHei', 12, 'bold'),
                                      bg='#ecf0f1', fg='#2c3e50')
        my_plans_frame.pack(fill='x', pady=(0, 20))
        
        # 检查用户是否已有计划
        user_plans = self.get_user_plans()
        
        if not user_plans:
            # 用户没有计划，显示创建计划界面
            create_plan_frame = tk.LabelFrame(plan_frame, text="创建健身计划", 
                                             font=('Microsoft YaHei', 12, 'bold'),
                                             bg='#ecf0f1', fg='#2c3e50')
            create_plan_frame.pack(fill='x', pady=(0, 20))
            
            create_form_frame = tk.Frame(create_plan_frame, bg='#ecf0f1')
            create_form_frame.pack(fill='x', padx=10, pady=10)
            
            # 说明文字
            desc_label = tk.Label(create_form_frame, text="您还没有健身计划，点击下方按钮开始制定个性化健身计划", 
                                 font=('Microsoft YaHei', 11),
                                 bg='#ecf0f1', fg='#7f8c8d')
            desc_label.pack(pady=(0, 15))
            
            # 创建计划按钮
            create_btn = tk.Button(create_form_frame, text="制定个性化计划",
                                  font=('Microsoft YaHei', 12, 'bold'),
                                  bg='#3498db', fg='white',
                                  relief='flat', padx=30, pady=12,
                                  command=self.create_personalized_plan)
            create_btn.pack(pady=(10, 0))
        else:
            # 用户已有计划，显示当前计划和管理选项
            current_plan = user_plans[0]  # 用户只能有一个计划
            self.current_selected_plan = current_plan
            
            # 显示当前计划
            self.load_user_plans(my_plans_frame)
            
            # 计划管理选项
            management_frame = tk.LabelFrame(plan_frame, text="计划管理", 
                                           font=('Microsoft YaHei', 12, 'bold'),
                                           bg='#ecf0f1', fg='#2c3e50')
            management_frame.pack(fill='x', pady=(0, 20))
            
            management_buttons_frame = tk.Frame(management_frame, bg='#ecf0f1')
            management_buttons_frame.pack(fill='x', padx=10, pady=10)
            
            # 修改计划按钮
            modify_btn = tk.Button(management_buttons_frame, text="修改计划",
                                  font=('Microsoft YaHei', 11),
                                  bg='#f39c12', fg='white',
                                  relief='flat', padx=20, pady=8,
                                  command=self.modify_current_plan)
            modify_btn.pack(side='left', padx=(0, 10))
            
            # 删除计划按钮
            delete_btn = tk.Button(management_buttons_frame, text="删除计划",
                                  font=('Microsoft YaHei', 11),
                                  bg='#e74c3c', fg='white',
                                  relief='flat', padx=20, pady=8,
                                  command=self.delete_current_plan)
            delete_btn.pack(side='left')
        
    def show_data_analysis(self):
        """显示数据分析面板"""
        if not PermissionService.has_permission(self.current_user, 'data_analysis'):
            messagebox.showinfo("权限不足", 
                              "访客用户无法使用数据分析功能。\n\n"
                              "请注册成为正式用户以获得完整功能：\n"
                              "详细的健身数据分析\n"
                              "历史数据统计"
                              "进度跟踪图表")
            return
            
        self.clear_content()
        self.current_panel = "analysis"
        self.update_status("数据分析 - 查看健身数据统计")
        
        # 创建数据分析面板内容
        analysis_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        analysis_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 标题
        title_label = tk.Label(analysis_frame, text="数据分析", 
                              font=('Microsoft YaHei', 18, 'bold'),
                              bg='#ecf0f1', fg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # 数据概览
        overview_frame = tk.LabelFrame(analysis_frame, text="数据概览", 
                                      font=('Microsoft YaHei', 12, 'bold'),
                                      bg='#ecf0f1', fg='#2c3e50')
        overview_frame.pack(fill='x', pady=(0, 20))
        
        # 统计数据
        stats_data = [
            ("总运动时长", "15小时", "#3498db"),
            ("总消耗卡路里", "2400", "#e74c3c"),
            ("平均BMI", "22.5", "#27ae60"),
            ("健身天数", "12", "#f39c12")
        ]
        
        for i, (label, value, color) in enumerate(stats_data):
            frame = tk.Frame(overview_frame, bg='#ecf0f1')
            frame.pack(side='left', fill='x', expand=True, padx=10, pady=10)
            
            tk.Label(frame, text=label, font=('Microsoft YaHei', 10),
                    bg='#ecf0f1', fg='#7f8c8d').pack()
            tk.Label(frame, text=value, font=('Microsoft YaHei', 14, 'bold'),
                    bg='#ecf0f1', fg=color).pack()
                    
        # 图表选择区域
        chart_control_frame = tk.Frame(analysis_frame, bg='#ecf0f1')
        chart_control_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(chart_control_frame, text="选择图表类型:", 
                font=('Microsoft YaHei', 12, 'bold'),
                bg='#ecf0f1', fg='#2c3e50').pack(side='left', padx=(0, 10))
        
        # 图表类型选择按钮
        chart_buttons_frame = tk.Frame(chart_control_frame, bg='#ecf0f1')
        chart_buttons_frame.pack(side='left')
        
        weight_btn = tk.Button(chart_buttons_frame, text="体重趋势", 
                              command=lambda: self.show_chart("weight"),
                              font=('Microsoft YaHei', 10), bg='#3498db', fg='white',
                              relief='flat', padx=15, pady=5)
        weight_btn.pack(side='left', padx=5)
        
        calorie_btn = tk.Button(chart_buttons_frame, text="卡路里消耗", 
                               command=lambda: self.show_chart("calories"),
                               font=('Microsoft YaHei', 10), bg='#e74c3c', fg='white',
                               relief='flat', padx=15, pady=5)
        calorie_btn.pack(side='left', padx=5)
        
        duration_btn = tk.Button(chart_buttons_frame, text="运动时长", 
                                command=lambda: self.show_chart("duration"),
                                font=('Microsoft YaHei', 10), bg='#27ae60', fg='white',
                                relief='flat', padx=15, pady=5)
        duration_btn.pack(side='left', padx=5)
        
        # 图表区域
        chart_frame = tk.LabelFrame(analysis_frame, text="数据图表", 
                                   font=('Microsoft YaHei', 12, 'bold'),
                                   bg='#ecf0f1', fg='#2c3e50')
        chart_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        chart_frame.configure(height=500)
        
        # 初始化显示体重趋势图
        self.current_chart_frame = chart_frame
        self.show_chart("weight")
    
    def show_chart(self, chart_type: str):
        """显示指定类型的图表"""
        if hasattr(self, 'current_chart_frame'):
            self.chart_service.embed_chart_in_tkinter(self.current_chart_frame, chart_type)
        
    def clear_content(self):
        """清空内容区域"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def quick_start_action(self, action):
        """快速开始操作"""
        if "跑步机" in action:
            self.show_equipment()
        elif "哑铃" in action:
            self.show_equipment()
        elif "健身" in action:
            self.show_equipment()
        elif "制定计划" in action:
            self.show_workout_plan()
            
    def start_equipment(self, equipment):
        from datetime import datetime
        
        # 如果已有训练在进行中，先结束
        if self.current_workout:
            messagebox.showwarning("提示", "训练进行中，请先结束当前训练")
            return
        
        self.current_workout = {
            'equipment': equipment,
            'start_time': datetime.now(),
            'username': self.current_user.get('username', '') if isinstance(self.current_user, dict) else getattr(self.current_user, 'username', ''),
            'is_running': True
        }
        
        # 启动后台计时线程
        self.start_background_timer()
        
        # 语音提示
        self.voice_service.speak_training_start(equipment)
        
        messagebox.showinfo("开始训练", f"正在启动{equipment}训练...\n计时已开始！")
        self.update_status(f"正在使用{equipment}进行训练 - 计时中...")
        # 关闭提示框后立即打开实时监控窗口
        try:
            self.open_realtime_monitor(equipment)
        except Exception:
            pass
    
    def start_background_timer(self):
        """启动后台计时线程"""
        def timer_thread():
            while self.current_workout and self.current_workout.get('is_running', False):
                try:
                    # 计算经过的时间
                    elapsed = datetime.now() - self.current_workout['start_time']
                    elapsed_seconds = int(elapsed.total_seconds())
                    
                    # 更新状态栏显示计时
                    time_str = f"{elapsed_seconds//3600:02d}:{(elapsed_seconds%3600)//60:02d}:{elapsed_seconds%60:02d}"
                    self.root.after(0, lambda: self.update_timer_status(time_str))
                    
                    # 每秒更新一次
                    time.sleep(1)
                except Exception:
                    break
        
        # 启动计时线程
        timer_thread = threading.Thread(target=timer_thread, daemon=True)
        timer_thread.start()
    
    def update_timer_status(self, time_str):
        """更新状态栏计时显示"""
        if self.current_workout:
            equipment = self.current_workout['equipment']
            self.update_status(f"正在使用{equipment}进行训练 - {time_str}")
        
    def end_equipment(self):
        """结束器材训练"""
        if not hasattr(self, 'current_workout') or not self.current_workout:
            messagebox.showinfo("提示", "当前没有正在进行中的训练")
            return
        
        # 停止计时
        self.current_workout['is_running'] = False
        
        end_time = datetime.now()
        start_time = self.current_workout['start_time']
        duration_min = round((end_time - start_time).total_seconds() / 60 , 1)
        
        # 卡路里计算（根据器材类型和训练时长）
        calories_per_min = {'跑步机': 8.0, '哑铃': 4.0, '健身车': 6.0}
        calories = calories_per_min.get(self.current_workout['equipment'], 5.0) * duration_min
        
        # 写入日志文件
        try:
            log_storage.log_session_completed(
                username=self.current_workout['username'],
                equipment_type=self.current_workout['equipment'],
                start_time=start_time,
                end_time=end_time,
                duration_min=duration_min,
                calories=calories,
                metrics={'equipment': self.current_workout['equipment']}
            )
            messagebox.showinfo("训练完成", f"{self.current_workout['equipment']}训练完成！\n时长: {duration_min:.1f}分钟\n消耗: {int(calories)}卡路里")
            self.update_status(f"{self.current_workout['equipment']}训练完成")
            # 语音播报训练结果
            self.voice_service.speak_training_end(
                self.current_workout['equipment'], 
                duration_min, 
                calories
            )
        except Exception as e:
            messagebox.showerror("错误", f"保存训练数据失败: {e}")
        
        # 通知所有监控窗口训练已结束
        if hasattr(self, 'monitor_windows'):
            for monitor_window in self.monitor_windows:
                try:
                    if hasattr(monitor_window, 'stop_monitoring'):
                        monitor_window.stop_monitoring()
                except Exception:
                    pass
        
        # 清空当前训练记录
        self.current_workout = None
        self.voice_service = VoiceService()
        self.voice_enabled = True
        
        if self.current_panel == "dashboard":
            self.refresh_dashboard_data()
        
    def refresh_dashboard_data(self):
        """手动刷新仪表盘数据"""
        # 重新显示仪表盘（会自动强制刷新数据）
        self.show_dashboard()
        self.update_status("仪表盘数据已刷新")
        
    def create_plan(self, plan_type, plan_name):
        """创建健身计划"""
        if not plan_name:
            messagebox.showwarning("警告", "请输入计划名称")
            return
            
        try:
            # 创建计划数据
            plan_data = {
                'plan_name': plan_name,
                'plan_type': plan_type,
                'username': self.get_username(),
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
            
            # 保存到日志文件
            log_storage.log_plan_creation(plan_data)
            
            # 显示成功消息
            messagebox.showinfo("创建成功", f"已创建{plan_type}: {plan_name}")
            
            # 重新显示健身计划页面以更新列表
            self.show_workout_plan()
            
        except Exception as e:
            messagebox.showerror("错误", f"创建计划失败: {e}")
            
        self.update_status(f"已创建健身计划")
        
    def run(self):
        """运行主窗口"""
        self.root.mainloop()
        
    def close(self):
        """关闭窗口"""
        self.root.destroy()
    
    def load_user_plans(self, parent_frame):
        """加载用户计划列表"""
        try:
            # 从日志文件加载计划
            plans = self.get_user_plans()
            
            if not plans:
                # 没有计划时显示提示
                no_plans_label = tk.Label(parent_frame, text="暂无健身计划，点击下方按钮创建新计划", 
                                         font=('Microsoft YaHei', 11),
                                         bg='#ecf0f1', fg='#7f8c8d')
                no_plans_label.pack(pady=20)
                return
            
            # 显示当前计划（用户只能有一个计划）
            if plans:
                self.create_plan_item(parent_frame, plans[0])
                
        except Exception as e:
            error_label = tk.Label(parent_frame, text=f"加载计划失败: {e}", 
                                  font=('Microsoft YaHei', 10),
                                  bg='#ecf0f1', fg='#e74c3c')
            error_label.pack(pady=10)
    
    def get_user_plans(self):
        """获取用户计划列表"""
        try:
            import json
            import os
            
            plans_log = os.path.join('data', 'plans.log')
            if not os.path.exists(plans_log):
                return []
            
            plans = []
            with open(plans_log, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        if (entry.get('type') == 'plan_created' and 
                            entry.get('payload', {}).get('data', {}).get('username') == self.get_username()):
                            plans.append(entry['payload']['data'])
                    except json.JSONDecodeError:
                        continue
            
            # 用户只能有一个计划，返回最新的计划
            if plans:
                # 按创建时间排序，返回最新的
                plans.sort(key=lambda x: x.get('created_at', ''), reverse=True)
                return [plans[0]]  # 只返回最新的一个计划
            else:
                return []
        except Exception:
            return []
    
    def get_username(self):
        if isinstance(self.current_user, dict):
            return self.current_user.get('username')
        else:
            try:
                return self.current_user.username
            except Exception:
                return None
    
    def create_plan_item(self, parent_frame, plan):
        plan_frame = tk.Frame(parent_frame, bg='white', relief='solid', bd=1)
        plan_frame.pack(fill='x', pady=5)
        
        # 计划名称和状态
        status_text = '进行中' if plan.get('status') == 'active' else '已完成'
        status_color = '#27ae60' if plan.get('status') == 'active' else '#95a5a6'
        
        name_label = tk.Label(plan_frame, text=f"{plan.get('plan_name', '未知计划')} ({status_text})", 
                             font=('Microsoft YaHei', 12, 'bold'),
                             bg='white', fg='#2c3e50')
        name_label.pack(anchor='w', padx=10, pady=(8, 5))
        
        # 健身目标信息
        goal_info = self.extract_goal_info(plan)
        if goal_info:
            goal_label = tk.Label(plan_frame, text=f"健身目标: {goal_info}", 
                                 font=('Microsoft YaHei', 10),
                                 bg='white', fg='#3498db')
            goal_label.pack(anchor='w', padx=10, pady=2)
        
        # 时间安排信息
        schedule_info = self.extract_schedule_info(plan)
        if schedule_info:
            schedule_label = tk.Label(plan_frame, text=f"时间安排: {schedule_info}", 
                                    font=('Microsoft YaHei', 10),
                                    bg='white', fg='#e67e22')
            schedule_label.pack(anchor='w', padx=10, pady=2)
        
        # 计划详细信息
        plan_details = f"类型: {plan.get('plan_type', '未知')} | "
        plan_details += f"强度: {plan.get('intensity_level', '未知')} | "
        plan_details += f"周期: {plan.get('duration_weeks', 0)}周"
        
        details_label = tk.Label(plan_frame, text=plan_details, 
                               font=('Microsoft YaHei', 9),
                               bg='white', fg='#7f8c8d')
        details_label.pack(anchor='w', padx=10, pady=2)
        
        # 创建时间
        created_time = plan.get('created_time', '')
        if created_time:
            try:
                from datetime import datetime
                created_date = datetime.fromisoformat(created_time).strftime('%Y-%m-%d')
                time_label = tk.Label(plan_frame, text=f"创建时间: {created_date}", 
                                    font=('Microsoft YaHei', 9),
                                    bg='white', fg='#95a5a6')
                time_label.pack(anchor='w', padx=10, pady=(2, 8))
            except Exception:
                pass
        
        # 显示当前计划状态
        status_frame = tk.Frame(plan_frame, bg='white')
        status_frame.pack(fill='x', padx=10, pady=(0, 8))
        
        current_label = tk.Label(status_frame, text="✓ 当前健身计划", 
                               font=('Microsoft YaHei', 10, 'bold'),
                               bg='#27ae60', fg='white',
                               relief='flat', padx=15, pady=5)
        current_label.pack(side='left')
    
    def modify_current_plan(self):
        """修改当前计划"""
        try:
            if not self.current_selected_plan:
                messagebox.showwarning("警告", "没有可修改的计划")
                return
            
            # 确认修改操作
            result = messagebox.askyesno("修改计划", 
                                       f"确定要修改当前计划：{self.current_selected_plan.get('plan_name', '未知计划')}？\n\n"
                                       "修改计划将删除当前计划并创建新计划。")
            
            if result:
                # 删除当前计划
                self.delete_plan_from_log(self.current_selected_plan)
                
                # 打开计划创建窗口
                self.create_personalized_plan()
                
        except Exception as e:
            messagebox.showerror("错误", f"修改计划失败: {e}")
    
    def delete_current_plan(self):
        """删除当前计划"""
        try:
            if not self.current_selected_plan:
                messagebox.showwarning("警告", "没有可删除的计划")
                return
            
            # 确认删除操作
            result = messagebox.askyesno("删除计划", 
                                       f"确定要删除当前计划：{self.current_selected_plan.get('plan_name', '未知计划')}？\n\n"
                                       "删除后将无法恢复！")
            
            if result:
                # 删除计划
                self.delete_plan_from_log(self.current_selected_plan)
                
                # 清除当前计划引用
                self.current_selected_plan = None
                
                # 显示删除成功消息
                messagebox.showinfo("删除成功", "计划已删除")
                
                # 重新显示健身计划页面
                self.show_workout_plan()
                
        except Exception as e:
            messagebox.showerror("错误", f"删除计划失败: {e}")
    
    def delete_plan_from_log(self, plan):
        """从日志文件中删除计划"""
        try:
            import json
            import os
            
            plans_log = os.path.join('data', 'plans.log')
            if not os.path.exists(plans_log):
                return
            
            # 读取所有计划，过滤掉要删除的计划
            remaining_entries = []
            with open(plans_log, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        if (entry.get('type') == 'plan_created' and 
                            entry.get('payload', {}).get('data', {}).get('username') == self.get_username()):
                            
                            plan_data = entry['payload']['data']
                            # 如果不是要删除的计划，则保留
                            if plan_data.get('plan_id') != plan.get('plan_id'):
                                remaining_entries.append(entry)
                        else:
                            # 保留非计划创建的条目
                            remaining_entries.append(entry)
                    except json.JSONDecodeError:
                        continue
            
            # 写回文件
            with open(plans_log, 'w', encoding='utf-8') as f:
                for entry in remaining_entries:
                    f.write(json.dumps(entry, ensure_ascii=False) + '\n')
                    
        except Exception as e:
            print(f"删除计划失败: {e}")
    
    def extract_goal_info(self, plan):
        """提取健身目标信息"""
        try:
            # 从计划类型推断健身目标
            plan_type = plan.get('plan_type', '')
            if '减脂' in plan_type:
                return '减脂塑形'
            elif '增肌' in plan_type:
                return '增肌塑形'
            elif '塑形' in plan_type:
                return '塑形美体'
            elif '健康' in plan_type:
                return '健康维持'
            else:
                return '综合训练'
        except Exception:
            return None
    
    def extract_schedule_info(self, plan):
        """提取时间安排信息"""
        try:
            weekly_schedule = plan.get('weekly_schedule', [])
            if not weekly_schedule:
                return None
            
            # 统计训练天数
            training_days = len(weekly_schedule)
            
            # 扁平结构：直接读取第一个日程项
            first_item = weekly_schedule[0] if isinstance(weekly_schedule[0], dict) else {}
            duration = first_item.get('duration_min', 0)
            equipment = first_item.get('equipment', '未知')
            return f"每周{training_days}天，每次{duration}分钟，主要器材：{equipment}"
        except Exception:
            return None
    
    def create_personalized_plan(self):
        """创建个性化计划"""
        try:
            from .plan_creation_window import PlanCreationWindow
            username = self.get_username()
            if username:
                PlanCreationWindow(self, username)
            else:
                messagebox.showerror("错误", "无法获取用户信息")
        except Exception as e:
            messagebox.showerror("错误", f"打开计划创建窗口失败: {e}")
    
    def refresh_plan_list(self):
        """刷新计划"""
        try:
            # 如果当前在计划"workout":
                self.show_workout_plan()
        except Exception:
            pass
    
    def open_realtime_monitor(self, equipment_type):
        """打开实时监控窗口"""
        try:
            from .realtime_monitor_window import RealtimeMonitorWindow
            username = self.get_username()
            if not username:
                messagebox.showerror("错误", "无法获取用户信息")
                return
            # 检查是否有训练在进行中
            if not self.current_workout:
                messagebox.showinfo("提示", "请先点击“开始训练”按钮开始训练，然后再打开实时监控")
                return
            # 检查器材类型是否匹配
            if self.current_workout['equipment'] != equipment_type:
                messagebox.showinfo("提示", f"当前正在使用{self.current_workout['equipment']}训练，请选择对应的器材监控")
                return
            # 创建实时监控窗口，传递主窗口引用
            monitor_window = RealtimeMonitorWindow(self.root, equipment_type, username, self)
            # 将窗口引用保存到实例变量中，防止被垃圾回收
            if not hasattr(self, 'monitor_windows'):
                self.monitor_windows = []
            self.monitor_windows.append(monitor_window)
        except Exception as e:
            messagebox.showerror("错误", f"打开实时监控窗口失败: {e}")
    
    def open_register_from_guest(self):
        """从访客模式打开注册页面"""
        try:
            # 确认用户是否要退出访客模式
            result = messagebox.askyesno("注册新用户", 
                                       "您即将退出访客模式并进入注册页面。\n\n"
                                       "注册后您将获得完整功能：\n"
                                       "个性化健身计划"
                                       "数据分析统计"
                                       "训练记录保存\n\n"
                                       "是否继续注册")
            
            if result:
                # 关闭主窗口
                self.root.destroy()
                
                # 打开登录窗口（包含注册功能）
                from .login_window import LoginWindow
                login_window = LoginWindow()
                login_window.run()
        except Exception as e:
            messagebox.showerror("错误", f"打开注册页面失败: {e}")
    
    def open_login_from_guest(self):
        """从访客模式打开登录页面"""
        try:
            # 确认用户是否要退出访客模式
            result = messagebox.askyesno("用户登录", 
                                       "您即将退出访客模式并进入登录页面。\n\n"
                                       "登录后您将获得完整功能：\n"
                                       "个性化健身计划\n"
                                       "数据分析统计\n"
                                       "训练记录保存\n"
                                       "是否继续登录？")
            
            if result:
                # 关闭主窗口
                self.root.destroy()
                
                # 打开登录窗口
                from .login_window import LoginWindow
                login_window = LoginWindow()
                login_window.run()
        except Exception as e:
            messagebox.showerror("错误", f"打开登录页面失败: {e}")

if __name__ == "__main__":
    app = MainWindow()
    app.run()

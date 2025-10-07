import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
from datetime import datetime
from src.services.plan_generator import plan_generator
from src.services.log_storage import log_storage

class PlanCreationWindow:
    def __init__(self, parent, username):
        self.parent = parent
        self.username = username
        self.root = tk.Toplevel(parent.root)
        self.setup_window()
        self.create_widgets()
        
    def setup_window(self):
        """设置窗口"""
        self.root.title("制定健身计划")
        self.root.geometry("500x550")
        self.root.configure(bg='#ffffff')
        self.root.resizable(False, False)
        
        # 设置窗口居中
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # 设置模态
        self.root.transient(self.parent.root)
        self.root.grab_set()
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = tk.Frame(self.root, bg='#ffffff')
        main_frame.pack(fill='both', expand=True, padx=20, pady=15)
        
        # 标题
        self.create_title(main_frame)
        
        # 基础信息区域
        self.create_basic_info_section(main_frame)
        
        # 健身目标区域
        self.create_goal_section(main_frame)
        
        # 器材选择区域
        self.create_equipment_section(main_frame)
        
        # 时间安排区域
        self.create_schedule_section(main_frame)
        
        # 按钮区域
        self.create_button_section(main_frame)
        
        # 动态调整窗口高度
        self.adjust_window_height()
        
    def create_title(self, parent):
        """创建标题"""
        title_label = tk.Label(parent, text="制定个性化健身计划", 
                              font=('Microsoft YaHei', 18, 'bold'),
                              bg='#ffffff', fg='#2c3e50')
        title_label.pack(pady=(0, 15))
        
        # 说明文字
        desc_label = tk.Label(parent, text="请填写以下信息，系统将为您生成个性化健身计划", 
                              font=('Microsoft YaHei', 10),
                              bg='#ffffff', fg='#7f8c8d')
        desc_label.pack(pady=(0, 15))
        
    def create_basic_info_section(self, parent):
        """创建基础信息区域"""
        # 基础信息框架
        basic_frame = tk.LabelFrame(parent, text="基础信息", 
                                  font=('Microsoft YaHei', 12, 'bold'),
                                  bg='#ffffff', fg='#2c3e50')
        basic_frame.pack(fill='x', pady=(0, 10))
        
        # 创建三列布局
        basic_info_frame = tk.Frame(basic_frame, bg='#ffffff')
        basic_info_frame.pack(fill='x', padx=15, pady=10)
        
        # 年龄
        age_frame = tk.Frame(basic_info_frame, bg='#ffffff')
        age_frame.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        tk.Label(age_frame, text="年龄:", font=('Microsoft YaHei', 10),
                bg='#ffffff', fg='#2c3e50').pack(anchor='w')
        
        self.age_var = tk.StringVar(value="25")
        self.age_entry = tk.Entry(age_frame, textvariable=self.age_var, 
                                 font=('Microsoft YaHei', 10), width=8,
                                 bg='#e6f4ff', relief='solid', bd=1)
        self.age_entry.pack(fill='x', pady=(5, 0))
        
        # 身高
        height_frame = tk.Frame(basic_info_frame, bg='#ffffff')
        height_frame.pack(side='left', fill='x', expand=True, padx=5)
        
        tk.Label(height_frame, text="身高(cm):", font=('Microsoft YaHei', 10),
                bg='#ffffff', fg='#2c3e50').pack(anchor='w')
        
        self.height_var = tk.StringVar(value="170")
        self.height_entry = tk.Entry(height_frame, textvariable=self.height_var, 
                                    font=('Microsoft YaHei', 10), width=8,
                                    bg='#e6f4ff', relief='solid', bd=1)
        self.height_entry.pack(fill='x', pady=(5, 0))
        
        # 体重
        weight_frame = tk.Frame(basic_info_frame, bg='#ffffff')
        weight_frame.pack(side='right', fill='x', expand=True, padx=(5, 0))
        
        tk.Label(weight_frame, text="体重(kg):", font=('Microsoft YaHei', 10),
                bg='#ffffff', fg='#2c3e50').pack(anchor='w')
        
        self.weight_var = tk.StringVar(value="70")
        self.weight_entry = tk.Entry(weight_frame, textvariable=self.weight_var, 
                                    font=('Microsoft YaHei', 10), width=8,
                                    bg='#e6f4ff', relief='solid', bd=1)
        self.weight_entry.pack(fill='x', pady=(5, 0))
        
    def create_goal_section(self, parent):
        """创建健身目标区域"""
        # 目标框架
        goal_frame = tk.LabelFrame(parent, text="健身目标", 
                                 font=('Microsoft YaHei', 12, 'bold'),
                                 bg='#ffffff', fg='#2c3e50')
        goal_frame.pack(fill='x', pady=(0, 10))
        
        self.goal_var = tk.StringVar(value="减脂")
        
        goals = [
            ("减脂", "减脂"),
            ("增肌", "增肌"),
            ("塑形", "塑形"),
            ("健康", "健康")
        ]
        
        # 创建两列布局
        goals_frame = tk.Frame(goal_frame, bg='#ffffff')
        goals_frame.pack(fill='x', padx=15, pady=10)
        
        # 第一列
        col1_frame = tk.Frame(goals_frame, bg='#ffffff')
        col1_frame.pack(side='left', fill='x', expand=True)
        
        # 第二列
        col2_frame = tk.Frame(goals_frame, bg='#ffffff')
        col2_frame.pack(side='right', fill='x', expand=True)
        
        for i, (text, value) in enumerate(goals):
            if i % 2 == 0:
                parent_frame = col1_frame
            else:
                parent_frame = col2_frame
                
            rb = tk.Radiobutton(parent_frame, text=text, variable=self.goal_var, value=value,
                               font=('Microsoft YaHei', 10), bg='#ffffff', fg='#2c3e50',
                               selectcolor='#3498db')
            rb.pack(anchor='w', pady=3)
            
    def create_equipment_section(self, parent):
        """创建器材选择区域"""
        # 器材框架
        equipment_frame = tk.LabelFrame(parent, text="可用器材", 
                                      font=('Microsoft YaHei', 12, 'bold'),
                                      bg='#ffffff', fg='#2c3e50')
        equipment_frame.pack(fill='x', pady=(0, 10))
        
        # 器材选择变量
        self.equipment_vars = {
            '跑步机': tk.BooleanVar(),
            '健身车': tk.BooleanVar(),
            '哑铃': tk.BooleanVar(),
            '无器材': tk.BooleanVar(value=True)  # 默认选中无器材
        }
        
        # 器材选择框
        equipment_options = [
            ("跑步机", "跑步机"),
            ("健身车", "健身车"),
            ("哑铃", "哑铃"),
            ("无器材", "无器材")
        ]
        
        # 创建两列布局
        equipment_options_frame = tk.Frame(equipment_frame, bg='#ffffff')
        equipment_options_frame.pack(fill='x', padx=15, pady=10)
        
        # 第一列
        eq_col1_frame = tk.Frame(equipment_options_frame, bg='#ffffff')
        eq_col1_frame.pack(side='left', fill='x', expand=True)
        
        # 第二列
        eq_col2_frame = tk.Frame(equipment_options_frame, bg='#ffffff')
        eq_col2_frame.pack(side='right', fill='x', expand=True)
        
        for i, (text, key) in enumerate(equipment_options):
            if i % 2 == 0:
                parent_frame = eq_col1_frame
            else:
                parent_frame = eq_col2_frame
                
            cb = tk.Checkbutton(parent_frame, text=text, variable=self.equipment_vars[key],
                               font=('Microsoft YaHei', 10), bg='#ffffff', fg='#2c3e50',
                               selectcolor='#3498db')
            cb.pack(anchor='w', pady=3)
            
    def create_schedule_section(self, parent):
        """创建时间安排区域"""
        # 时间框架
        schedule_frame = tk.LabelFrame(parent, text="时间安排", 
                                     font=('Microsoft YaHei', 12, 'bold'),
                                     bg='#ffffff', fg='#2c3e50')
        schedule_frame.pack(fill='x', pady=(0, 10))
        
        # 创建两列布局
        schedule_options_frame = tk.Frame(schedule_frame, bg='#ffffff')
        schedule_options_frame.pack(fill='x', padx=15, pady=10)
        
        # 每周训练天数
        weekly_frame = tk.Frame(schedule_options_frame, bg='#ffffff')
        weekly_frame.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        tk.Label(weekly_frame, text="每周训练天数:", font=('Microsoft YaHei', 10),
                bg='#ffffff', fg='#2c3e50').pack(anchor='w')
        
        self.weekly_time_var = tk.StringVar(value="4")
        weekly_combo = ttk.Combobox(weekly_frame, textvariable=self.weekly_time_var,
                                  values=["3", "4", "5", "6"], width=6,
                                  font=('Microsoft YaHei', 10))
        weekly_combo.pack(fill='x', pady=(5, 0))
        
        # 每次训练时长
        duration_frame = tk.Frame(schedule_options_frame, bg='#ffffff')
        duration_frame.pack(side='right', fill='x', expand=True, padx=(10, 0))
        
        tk.Label(duration_frame, text="每次训练时长(分钟):", font=('Microsoft YaHei', 10),
                bg='#ffffff', fg='#2c3e50').pack(anchor='w')
        
        self.duration_var = tk.StringVar(value="45")
        duration_combo = ttk.Combobox(duration_frame, textvariable=self.duration_var,
                                    values=["30", "45", "60", "90"], width=6,
                                    font=('Microsoft YaHei', 10))
        duration_combo.pack(fill='x', pady=(5, 0))
        
    def create_button_section(self, parent):
        """创建按钮区域"""
        button_frame = tk.Frame(parent, bg='#ffffff')
        button_frame.pack(fill='x', pady=(15, 0))
        
        # 生成计划按钮
        generate_btn = tk.Button(button_frame, text="生成健身计划", 
                               font=('Microsoft YaHei', 12, 'bold'),
                               bg='#3498db', fg='white', relief='flat',
                               padx=20, pady=10, command=self.generate_plan)
        generate_btn.pack(side='left', padx=(0, 10))
        
        # 取消按钮
        cancel_btn = tk.Button(button_frame, text="取消", 
                             font=('Microsoft YaHei', 12),
                             bg='#95a5a6', fg='white', relief='flat',
                             padx=20, pady=10, command=self.cancel)
        cancel_btn.pack(side='right')
        
    def adjust_window_height(self):
        """动态调整窗口高度"""
        try:
            self.root.update_idletasks()
            req_h = self.root.winfo_reqheight()
            win_h = self.root.winfo_height()
            if req_h > win_h:
                new_h = req_h + 20
                self.root.geometry(f"{self.root.winfo_width()}x{new_h}")
        except Exception:
            pass
            
    def generate_plan(self):
        """生成健身计划"""
        try:
            # 验证输入
            age = int(self.age_var.get())
            height = float(self.height_var.get())
            weight = float(self.weight_var.get())
            fitness_goal = self.goal_var.get()
            weekly_time = int(self.weekly_time_var.get())
            session_duration = int(self.duration_var.get())
            
            # 验证数据范围
            if not (18 <= age <= 70):
                messagebox.showerror("错误", "年龄必须在18-70岁之间")
                return
                
            if not (120 <= height <= 220):
                messagebox.showerror("错误", "身高必须在120-220cm之间")
                return
                
            if not (30 <= weight <= 200):
                messagebox.showerror("错误", "体重必须在30-200kg之间")
                return
                
            if not (3 <= weekly_time <= 6):
                messagebox.showerror("错误", "每周训练天数必须在3-6天之间")
                return
                
            if not (30 <= session_duration <= 90):
                messagebox.showerror("错误", "每次训练时长必须在30-90分钟之间")
                return
            
            # 获取可用器材
            available_equipment = [eq for eq, var in self.equipment_vars.items() if var.get()]
            
            if not available_equipment:
                messagebox.showerror("错误", "请至少选择一种器材")
                return
            
            # 准备用户数据
            user_data = {
                'username': self.username,
                'age': age,
                'height': height,
                'weight': weight,
                'fitness_goal': fitness_goal,
                'available_equipment': available_equipment,
                'weekly_time': weekly_time,
                'session_duration': session_duration
            }
            
            # 生成计划
            plan = plan_generator.generate_plan(user_data)
            
            # 保存计划到日志
            log_storage.log_plan_event('plan_created', plan['plan_id'], plan)
            
            # 通知主窗口刷新计划列表
            self.notify_parent_refresh()
            
            # 显示计划结果
            self.show_plan_result(plan)
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
        except Exception as e:
            messagebox.showerror("错误", f"生成计划失败: {e}")
    
    def notify_parent_refresh(self):
        """通知父窗口刷新计划列表"""
        try:
            if hasattr(self.parent, 'refresh_plan_list'):
                self.parent.refresh_plan_list()
        except Exception:
            pass
            
    def show_plan_result(self, plan):
        """显示计划结果"""
        # 创建结果窗口
        result_window = tk.Toplevel(self.root)
        result_window.title("健身计划生成结果")
        result_window.geometry("500x600")
        result_window.configure(bg='#ffffff')
        result_window.resizable(False, False)
        
        # 设置窗口居中
        result_window.update_idletasks()
        width = result_window.winfo_width()
        height = result_window.winfo_height()
        x = (result_window.winfo_screenwidth() // 2) - (width // 2)
        y = (result_window.winfo_screenheight() // 2) - (height // 2)
        result_window.geometry(f'{width}x{height}+{x}+{y}')
        
        # 主框架
        main_frame = tk.Frame(result_window, bg='#ffffff')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 标题
        title_label = tk.Label(main_frame, text="您的个性化健身计划", 
                              font=('Microsoft YaHei', 16, 'bold'),
                              bg='#ffffff', fg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # 计划信息
        plan_info = f"""
计划名称: {plan['plan_name']}
计划类型: {plan['plan_type']}
训练强度: {plan['intensity_level']}
目标体重: {plan['target_weight']:.1f}kg
计划周期: {plan['duration_weeks']}周
每周训练: {len(plan['weekly_schedule'])}天
        """
        
        info_label = tk.Label(main_frame, text=plan_info, 
                             font=('Microsoft YaHei', 11),
                             bg='#ffffff', fg='#2c3e50', justify='left')
        info_label.pack(pady=(0, 20))
        
        # 周计划
        schedule_label = tk.Label(main_frame, text="周计划安排:", 
                                font=('Microsoft YaHei', 12, 'bold'),
                                bg='#ffffff', fg='#2c3e50')
        schedule_label.pack(anchor='w', pady=(0, 10))
        
        # 创建滚动文本框显示详细计划
        text_frame = tk.Frame(main_frame, bg='#ffffff')
        text_frame.pack(fill='both', expand=True)
        
        text_widget = tk.Text(text_frame, font=('Microsoft YaHei', 10),
                             bg='#f8f9fa', fg='#2c3e50', wrap='word')
        scrollbar = tk.Scrollbar(text_frame, orient='vertical', command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        # 插入计划详情
        plan_details = ""
        for day_plan in plan['weekly_schedule']:
            plan_details += f"{day_plan.get('day', '-')}: {day_plan.get('equipment', '未知')} "
            plan_details += f"({day_plan.get('type', '训练')}) {day_plan.get('duration_min', 0)}分钟 "
            plan_details += f"目标{float(day_plan.get('target_calories', 0)):.0f}卡路里\n"
        
        plan_details += f"\n目标指标:\n"
        plan_details += f"每周训练时长: {plan['target_metrics']['weekly_duration_min']}分钟\n"
        plan_details += f"每周消耗卡路里: {plan['target_metrics']['weekly_calories']:.0f}卡\n"
        plan_details += f"月度目标: {plan['target_metrics']['monthly_target']}\n"
        
        text_widget.insert('1.0', plan_details)
        text_widget.config(state='disabled')
        
        text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # 按钮
        button_frame = tk.Frame(main_frame, bg='#ffffff')
        button_frame.pack(fill='x', pady=(20, 0))
        
        ok_btn = tk.Button(button_frame, text="确定", 
                          font=('Microsoft YaHei', 12),
                          bg='#27ae60', fg='white', relief='flat',
                          padx=20, pady=8, command=lambda: [result_window.destroy(), self.root.destroy()])
        ok_btn.pack(side='right')
        
    def cancel(self):
        """取消"""
        self.root.destroy()

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import hashlib
import json
import os
from datetime import datetime

class RegisterWindow:
    def __init__(self, parent):
        self.parent = parent
        self.root = tk.Toplevel(parent.root)
        self.setup_window()
        self.create_widgets()
        
    def setup_window(self):
        """设置注册窗口"""
        self.root.title("用户注册")
        self.root.geometry("450x450")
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
        main_frame.pack(fill='both', expand=True, padx=30, pady=20)

        # 标题图片（与登录页一致）
        self.title_photo = None
        try:
            base_dir = os.path.abspath(os.path.dirname(__file__))
            img_path = os.path.normpath(os.path.join(base_dir, '..', '..', 'assets', 'png', 'title.png'))
            if os.path.exists(img_path):
                img = Image.open(img_path)
                # 等比例缩小：限制在最大宽高内（放大占位）
                max_w, max_h = 540, 160
                img.thumbnail((max_w, max_h), Image.LANCZOS)
                self.title_photo = ImageTk.PhotoImage(img)
                title_img_label = tk.Label(main_frame, image=self.title_photo, bg='#ffffff')
                title_img_label.pack(pady=(0, 20))
                # 若图片仍超出窗口宽度，自动扩大窗口
                self.root.update_idletasks()
                img_w = title_img_label.winfo_width()
                win_w = self.root.winfo_width()
                if img_w + 60 > win_w:
                    new_w = img_w + 60
                    self.root.geometry(f"{new_w}x{self.root.winfo_height()}")
        except Exception:
            pass
        
        # 注册表单框架
        form_frame = tk.Frame(main_frame, bg='#ffffff')
        form_frame.pack(fill='x', pady=(0, 20))
        
        # 用户名输入
        username_label = tk.Label(form_frame, text="用户名:", 
                                 font=('Microsoft YaHei', 11),
                                 bg='#ffffff', fg='#2c3e50')
        username_label.pack(anchor='w', pady=(0, 5))
        
        self.username_entry = tk.Entry(form_frame, font=('Microsoft YaHei', 10),
                                      relief='solid', bd=1, width=35, bg='#e6f4ff')
        self.username_entry.pack(fill='x', pady=(0, 10))
        
        # 密码输入
        password_label = tk.Label(form_frame, text="密码:", 
                                 font=('Microsoft YaHei', 11),
                                 bg='#ffffff', fg='#2c3e50')
        password_label.pack(anchor='w', pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame, font=('Microsoft YaHei', 10),
                                      relief='solid', bd=1, width=35, show='*', bg='#e6f4ff')
        self.password_entry.pack(fill='x', pady=(0, 10))
        
        # 确认密码输入
        confirm_password_label = tk.Label(form_frame, text="确认密码:", 
                                         font=('Microsoft YaHei', 11),
                                         bg='#ffffff', fg='#2c3e50')
        confirm_password_label.pack(anchor='w', pady=(0, 5))
        
        self.confirm_password_entry = tk.Entry(form_frame, font=('Microsoft YaHei', 10),
                                              relief='solid', bd=1, width=35, show='*', bg='#e6f4ff')
        self.confirm_password_entry.pack(fill='x', pady=(0, 10))
        
        # 邮箱输入
        email_label = tk.Label(form_frame, text="邮箱 (可选):", 
                              font=('Microsoft YaHei', 11),
                              bg='#ffffff', fg='#2c3e50')
        email_label.pack(anchor='w', pady=(0, 5))
        
        self.email_entry = tk.Entry(form_frame, font=('Microsoft YaHei', 10),
                                   relief='solid', bd=1, width=35, bg='#e6f4ff')
        self.email_entry.pack(fill='x', pady=(0, 20))
        
        # 按钮框架
        button_frame = tk.Frame(main_frame, bg='#ffffff')
        button_frame.pack(fill='x', pady=(10, 0))
        
        # 注册按钮
        register_btn = tk.Button(button_frame, text="注册", 
                                font=('Microsoft YaHei', 12, 'bold'),
                                bg='#27ae60', fg='white',
                                relief='flat', padx=30, pady=10,
                                command=self.register)
        register_btn.pack(side='left', padx=(0, 10))
        
        # 取消按钮
        cancel_btn = tk.Button(button_frame, text="取消", 
                              font=('Microsoft YaHei', 12),
                              bg='#95a5a6', fg='white',
                              relief='flat', padx=30, pady=10,
                              command=self.cancel)
        cancel_btn.pack(side='left', padx=(10, 0))
        
        # 绑定回车键
        self.root.bind('<Return>', lambda e: self.register())

        # 内容放置完成后，若底部被遮挡则自适应增高窗口
        try:
            self.root.update_idletasks()
            req_h = self.root.winfo_reqheight()
            win_h = self.root.winfo_height()
            if req_h > win_h:
                new_h = req_h + 20
                self.root.geometry(f"{self.root.winfo_width()}x{new_h}")
        except Exception:
            pass
        
    def register(self):
        """用户注册"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        email = self.email_entry.get().strip()
        
        # 验证输入
        if not username or not password:
            messagebox.showwarning("警告", "用户名和密码不能为空")
            return
            
        if password != confirm_password:
            messagebox.showwarning("警告", "两次输入的密码不一致")
            return
            
        if len(password) < 6:
            messagebox.showwarning("警告", "密码长度至少6位")
            return
            
        if len(username) < 3:
            messagebox.showwarning("警告", "用户名长度至少3位")
            return
            
        if username in self.parent.users:
            messagebox.showerror("注册失败", "用户名已存在")
            return
            
        # 创建用户数据
        user_data = {
            'username': username,
            'password_hash': self.parent.hash_password(password),
            'email': email,
            'age': 0,
            'weight': 0.0,
            'height': 0.0,
            'fitness_goal': '减脂',  # 默认健身目标
            'role': 'user',  # 默认为普通用户
            'created_at': self.get_current_time(),
            'last_login': None
        }
        
        # 保存用户
        self.parent.users[username] = user_data
        if self.parent.save_users():
            messagebox.showinfo("注册成功", f"用户 {username} 注册成功!\n请返回登录界面登录。")
            self.root.destroy()
        else:
            messagebox.showerror("注册失败", "保存用户数据失败")
            
    def cancel(self):
        """取消注册"""
        self.root.destroy()
        
    def get_current_time(self):
        """获取当前时间"""
        return datetime.now().isoformat()

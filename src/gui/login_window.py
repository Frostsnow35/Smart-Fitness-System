import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import hashlib
import json
import os
from src.services.permission_service import PermissionService

class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.main_window = None
        self.setup_window()
        self.create_widgets()
        self.load_users()
        
    def setup_window(self):
        """设置登录窗口"""
        self.root.title("智能健身系统 - 用户登录")
        self.root.geometry("400x500")
        self.root.configure(bg='#ffffff')
        self.root.resizable(False, False)
        
        # 设置窗口居中
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = tk.Frame(self.root, bg='#ffffff')
        main_frame.pack(fill='both', expand=True, padx=40, pady=40)

        # 标题图片（替代文字标题）
        self.title_photo = None
        try:
            # 使用绝对路径
            base_dir = os.path.abspath(os.path.dirname(__file__))
            img_path = os.path.join(base_dir, '..', '..', 'assets', 'png', 'title.png')
            img_path = os.path.normpath(img_path)  # 规范化路径
            
            if os.path.exists(img_path):
                img = Image.open(img_path)
                # 等比例缩小：限制在最大宽高内（放大占位）
                max_w, max_h = 600, 180
                img.thumbnail((max_w, max_h), Image.LANCZOS)
                self.title_photo = ImageTk.PhotoImage(img)
                title_img_label = tk.Label(main_frame, image=self.title_photo, bg='#ffffff')
                title_img_label.pack(pady=(0, 20))
                # 保持引用，避免被GC
                title_img_label.image = self.title_photo
                # 若图片仍超出窗口宽度，自动扩大窗口
                self.root.update_idletasks()
                img_w = title_img_label.winfo_width()
                win_w = self.root.winfo_width()
                if img_w + 80 > win_w:
                    new_w = img_w + 80
                    self.root.geometry(f"{new_w}x{self.root.winfo_height()}")
            else:
                # 回退到文字标题（如果图片不存在）
                title_label = tk.Label(main_frame, text="智能健身系统", 
                                     font=('Microsoft YaHei', 16, 'bold'), 
                                     bg='#ffffff', fg='#2c3e50')
                title_label.pack(pady=(0, 20))
        except Exception as e:
            # 显示错误信息并回退到文字标题
            print(f"图片加载失败: {e}")  # 调试信息
            title_label = tk.Label(main_frame, text="智能健身系统", 
                                 font=('Microsoft YaHei', 16, 'bold'), 
                                 bg='#ffffff', fg='#2c3e50')
            title_label.pack(pady=(0, 20))
        
        # 登录表单框架
        form_frame = tk.Frame(main_frame, bg='#ffffff')
        form_frame.pack(fill='x', pady=(0, 20))
        
        # 用户名输入
        username_label = tk.Label(form_frame, text="用户名:", 
                                 font=('Microsoft YaHei', 12),
                                 bg='#ffffff', fg='#2c3e50')
        username_label.pack(anchor='w', pady=(0, 5))
        
        self.username_entry = tk.Entry(form_frame, font=('Microsoft YaHei', 11),
                                      relief='solid', bd=1, width=30, bg='#e6f4ff')
        self.username_entry.pack(fill='x', pady=(0, 15))
        
        # 密码输入
        password_label = tk.Label(form_frame, text="密码:", 
                                 font=('Microsoft YaHei', 12),
                                 bg='#ffffff', fg='#2c3e50')
        password_label.pack(anchor='w', pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame, font=('Microsoft YaHei', 11),
                                      relief='solid', bd=1, width=30, show='*', bg='#e6f4ff')
        self.password_entry.pack(fill='x', pady=(0, 20))
        
        # 按钮框架
        button_frame = tk.Frame(main_frame, bg='#ffffff')
        button_frame.pack(fill='x', pady=(0, 20))
        
        # 登录按钮
        login_btn = tk.Button(button_frame, text="登录", 
                             font=('Microsoft YaHei', 12, 'bold'),
                             bg='#3498db', fg='white',
                             relief='flat', padx=30, pady=10,
                             command=self.login)
        login_btn.pack(side='left', padx=(0, 5))
        
        # 访客模式按钮
        guest_btn = tk.Button(button_frame, text="访客模式", 
                             font=('Microsoft YaHei', 12),
                             bg='#95a5a6', fg='white',
                             relief='flat', padx=20, pady=10,
                             command=self.guest_login)
        guest_btn.pack(side='left', padx=(0, 5))
        
        # 注册按钮
        register_btn = tk.Button(button_frame, text="注册", 
                                font=('Microsoft YaHei', 12),
                                bg='#27ae60', fg='white',
                                relief='flat', padx=30, pady=10,
                                command=self.show_register)
        register_btn.pack(side='left', padx=(0, 0))
        
        # 忘记密码按钮
        forgot_btn = tk.Button(main_frame, text="忘记密码?", 
                              font=('Microsoft YaHei', 10),
                              bg='#ffffff', fg='#7f8c8d',
                              relief='flat', command=self.forgot_password)
        forgot_btn.pack(pady=(0, 20))
        
        # 提示信息
        tip_label = tk.Label(main_frame, text="提示: 首次使用请先注册新用户", 
                            font=('Microsoft YaHei', 11, 'bold'),
                            bg='#ffffff', fg='#2c3e50')
        tip_label.pack(pady=(10, 0))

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
        
        # 绑定回车键
        self.root.bind('<Return>', lambda e: self.login())
        
    def load_users(self):
        """加载用户数据"""
        self.users_file = 'data/users.json'
        self.users = {}
        
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    users_data = json.load(f)
                    for user_data in users_data:
                        self.users[user_data['username']] = user_data
            except Exception as e:
                print(f"加载用户数据失败: {e}")
                self.users = {}
        else:
            # 创建数据目录
            os.makedirs('data', exist_ok=True)
            self.users = {}
            
    def save_users(self):
        """保存用户数据"""
        try:
            users_list = list(self.users.values())
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(users_list, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存用户数据失败: {e}")
            return False
            
    def hash_password(self, password):
        """密码哈希"""
        return hashlib.sha256(password.encode()).hexdigest()
        
    def login(self):
        """用户登录"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("警告", "请输入用户名和密码")
            return
            
        if username in self.users:
            user_data = self.users[username]
            if user_data['password_hash'] == self.hash_password(password):
                # 登录成功
                messagebox.showinfo("登录成功", f"欢迎回来, {username}!")
                self.open_main_window(user_data)
            else:
                messagebox.showerror("登录失败", "密码错误")
        else:
            messagebox.showerror("登录失败", "用户不存在")
            
    def show_register(self):
        """显示注册窗口"""
        from .register_window import RegisterWindow
        register_window = RegisterWindow(self)
        
    def forgot_password(self):
        """忘记密码"""
        messagebox.showinfo("忘记密码", "请联系管理员重置密码")
    
    def guest_login(self):
        """访客模式登录"""
        try:
            # 创建访客用户数据
            guest_user = PermissionService.create_guest_user()
            
            # 显示访客模式提示
            messagebox.showinfo("访客模式", 
                              "欢迎使用访客模式！\n\n"
                              "您可以体验以下功能：\n"
                              "• 健身器材使用\n"
                              "• 实时数据监控\n"
                              "• 语音提示\n\n"
                              "注册成为正式用户可获得更多功能：\n"
                              "• 个性化健身计划\n"
                              "• 数据统计分析\n"
                              "• 训练记录保存")
            
            # 打开主窗口
            self.open_main_window(guest_user)
            
        except Exception as e:
            messagebox.showerror("错误", f"访客模式启动失败: {e}")
        
    def open_main_window(self, user_data):
        """打开主窗口"""
        # 先销毁当前Tk，避免存在多个Tk实例导致的图像资源错误
        try:
            self.root.destroy()
            self.root.update()  # 确保销毁完成
        except Exception:
            pass
        
        # 导入并启动主窗口（新的Tk实例）
        from .main_window import MainWindow
        self.main_window = MainWindow()
        self.main_window.set_user(user_data)
        self.main_window.run()
        
    def run(self):
        """运行登录窗口"""
        self.root.mainloop()

# RegisterWindow类已移动到register_window.py文件中

if __name__ == "__main__":
    app = LoginWindow()
    app.run()


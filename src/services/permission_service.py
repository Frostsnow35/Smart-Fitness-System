#coding:utf-8

class PermissionService:
    """简化权限管理服务"""
    
    ROLES = {
        'user': '普通用户',
        'guest': '访客'
    }
    
    PERMISSIONS = {
        'register_login': ['user'],
        'profile_management': ['user'],
        'plan_creation': ['user'],
        'data_analysis': ['user'],
        'data_export': ['user'],
        'equipment_use': ['user', 'guest'],
        'realtime_monitor': ['user', 'guest'],
        'voice_prompt': ['user', 'guest']
    }
    
    @staticmethod
    def get_user_role(user_data):
        """获取用户角色"""
        if not user_data:
            return 'guest'
        
        # 如果是字典格式的用户数据
        if isinstance(user_data, dict):
            return user_data.get('role', 'user')
        
        # 如果是对象格式的用户数据
        return getattr(user_data, 'role', 'user')
    
    @staticmethod
    def has_permission(user_data, permission_name):
        """检查用户是否有指定权限"""
        user_role = PermissionService.get_user_role(user_data)
        allowed_roles = PermissionService.PERMISSIONS.get(permission_name, [])
        return user_role in allowed_roles
    
    @staticmethod
    def get_available_permissions(user_data):
        """获取用户可用的权限列表"""
        user_role = PermissionService.get_user_role(user_data)
        available = []
        
        for permission, roles in PermissionService.PERMISSIONS.items():
            if user_role in roles:
                available.append(permission)
        
        return available
    
    @staticmethod
    def is_guest(user_data):
        """判断是否为访客"""
        return PermissionService.get_user_role(user_data) == 'guest'
    
    @staticmethod
    def is_user(user_data):
        """判断是否为普通用户"""
        return PermissionService.get_user_role(user_data) == 'user'
    
    @staticmethod
    def create_guest_user():
        """创建访客用户数据"""
        return {
            'username': 'guest',
            'role': 'guest',
            'display_name': '访客用户'
        }
    
    @staticmethod
    def create_user_data(username, password_hash, role='user'):
        """创建用户数据"""
        return {
            'username': username,
            'password_hash': password_hash,
            'role': role,
            'created_at': None,  # 将在注册时设置
            'last_login': None
        }


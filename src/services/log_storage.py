import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional

class LogStorage:
    """JSON Lines格式的日志存储服务"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        
        # 日志文件路径
        self.fitness_log = os.path.join(data_dir, "fitness.log")
        self.users_log = os.path.join(data_dir, "users.log")
        self.plans_log = os.path.join(data_dir, "plans.log")
        self.cache_file = os.path.join(data_dir, "today_cache.json")
    
    def _write_log_entry(self, log_file: str, entry_type: str, payload: Dict[str, Any]) -> None:
        """写入单条日志记录"""
        entry = {
            "ts": datetime.now().isoformat(),
            "type": entry_type,
            "payload": payload
        }
        
        # 清理换行符和控制字符，确保每行一个JSON
        entry_str = json.dumps(entry, ensure_ascii=False)
        entry_str = entry_str.replace('\n', '\\n').replace('\r', '\\r')
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(entry_str + '\n')
            f.flush()  # 立即刷新到磁盘
    
    def log_session_completed(self, username: str, equipment_type: str, 
                            start_time: datetime, end_time: datetime, 
                            duration_min: int, calories: float, metrics: Dict[str, Any]) -> None:
        """记录训练完成事件"""
        payload = {
            "username": username,
            "equipment": equipment_type,
            "start": start_time.isoformat(),
            "end": end_time.isoformat(),
            "duration_min": duration_min,
            "calories": calories,
            "metrics": metrics
        }
        self._write_log_entry(self.fitness_log, "session_completed", payload)
    
    def log_user_event(self, event_type: str, username: str, user_data: Dict[str, Any]) -> None:
        """记录用户事件（创建/更新）"""
        payload = {
            "username": username,
            "data": user_data
        }
        self._write_log_entry(self.users_log, event_type, payload)
    
    def log_plan_event(self, event_type: str, plan_id: str, plan_data: Dict[str, Any]) -> None:
        """记录计划事件（创建/更新）"""
        payload = {
            "plan_id": plan_id,
            "data": plan_data
        }
        self._write_log_entry(self.plans_log, event_type, payload)
    
    def get_today_stats(self, username: str, force_refresh: bool = False) -> Dict[str, Any]:
        """从fitness.log获取今日统计数据"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        # 检查缓存（除非强制刷新）
        if not force_refresh:
            cache_data = self._load_cache()
            if cache_data and cache_data.get('date') == today and cache_data.get('username') == username:
                return {
                    'today_duration_min': cache_data.get('duration_min', 0),
                    'today_calories': cache_data.get('calories', 0.0)
                }
        
        # 扫描fitness.log
        duration_min = 0
        calories = 0.0
        
        if os.path.exists(self.fitness_log):
            # 从文件末尾向前扫描，提高效率
            with open(self.fitness_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # 只处理最近1000行，避免扫描整个文件
            recent_lines = lines[-1000:] if len(lines) > 1000 else lines
            
            for line in recent_lines:
                try:
                    entry = json.loads(line.strip())
                    if (entry.get('type') == 'session_completed' and 
                        entry.get('payload', {}).get('username') == username):
                        
                        start_time = entry['payload']['start']
                        if start_time.startswith(today):
                            duration_min += entry['payload']['duration_min']
                            calories += entry['payload']['calories']
                            
                except (json.JSONDecodeError, KeyError):
                    continue
        
        # 更新缓存
        self._save_cache({
            'date': today,
            'username': username,
            'duration_min': duration_min,
            'calories': calories
        })
        
        return {
            'today_duration_min': duration_min,
            'today_calories': calories
        }
    
    def _load_cache(self) -> Optional[Dict[str, Any]]:
        """加载今日缓存"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return None
        return None
    
    def _save_cache(self, cache_data: Dict[str, Any]) -> None:
        """保存今日缓存"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False)
        except IOError:
            pass  # 缓存失败不影响主功能
    
    def clear_today_cache(self, username: str) -> None:
        """清除指定用户的今日缓存（当前缓存为单对象结构）"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                # 仅当缓存对象中的用户名匹配时清空
                if isinstance(cache_data, dict) and cache_data.get('username') == username:
                    with open(self.cache_file, 'w', encoding='utf-8') as f:
                        json.dump({}, f, ensure_ascii=False)
        except IOError:
            pass  # 缓存失败不影响主功能
    
    def log_plan_creation(self, plan_data: Dict[str, Any]) -> None:
        """记录计划创建事件"""
        payload = {
            "data": plan_data
        }
        self._write_log_entry(self.plans_log, "plan_created", payload)
    
    # 删除重复定义的 log_plan_event（已在上方提供通用版本）

# 全局实例
log_storage = LogStorage()

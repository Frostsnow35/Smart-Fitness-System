import json
import math
from datetime import datetime
from typing import Dict, Any, List

class SimplePlanGenerator:
    
    def __init__(self):
        # 器材效果矩阵 - 基于实际可用器材
        self.equipment_effectiveness = {
            '减脂': {'跑步机': 0.9, '健身车': 0.8, '哑铃': 0.6, '无器材': 0.4},
            '增肌': {'哑铃': 0.9, '跑步机': 0.5, '健身车': 0.4, '无器材': 0.3},
            '塑形': {'哑铃': 0.8, '跑步机': 0.7, '健身车': 0.6, '无器材': 0.5},
            '健康': {'跑步机': 0.8, '健身车': 0.8, '哑铃': 0.6, '无器材': 0.7}
        }
        
        # 训练强度等级（RPE/心率区间仅作UI提示，不作为硬阈值）
        self.intensity_levels = {
            '低强度': {'heart_rate': (50, 60), 'rpe': (1, 4)},
            '中等强度': {'heart_rate': (60, 70), 'rpe': (5, 6)},
            '高强度': {'heart_rate': (70, 85), 'rpe': (7, 8)}
        }
        
        # 依据 Ainsworth 等人的 Compendium of Physical Activities（METs）取中位参考值
        # 公式：千卡 ≈ MET × 3.5 × 体重(kg) / 200 × 分钟
        self.met_reference = {
            '跑步机': 7.0,
            '健身车': 6.0,
            '哑铃': 4.5,
            '无器材': 3.5
        }

    def generate_plan(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        
        #确定计划类型
        plan_type = self._determine_plan_type(user_data)
        
        #计算训练强度
        intensity = self._calculate_intensity(user_data, plan_type)
        
        #选择最佳器材
        best_equipment = self._select_best_equipment(plan_type, user_data['available_equipment'])
        
        #生成周计划
        weekly_schedule = self._create_weekly_schedule(user_data, plan_type, best_equipment)
        
        # 计算目标指标
        target_metrics = self._calculate_target_metrics(user_data, plan_type)
        
        #生成最终计划
        plan = {
            'plan_id': f"plan_{user_data['username']}_{datetime.now().strftime('%Y%m%d_%H%M')}",
            'plan_name': f"个性化{plan_type}",
            'plan_type': plan_type,
            'username': user_data['username'],
            'duration_weeks': 8,
            'intensity_level': intensity,
            'target_weight': self._calculate_target_weight(user_data, plan_type),
            'weekly_schedule': weekly_schedule,
            'target_metrics': target_metrics,
            'created_time': datetime.now().isoformat(),
            'status': 'active',
            'algorithm_version': '3.1_cn_met_hr_guided'
        }
        
        return plan
    
    def _determine_plan_type(self, user_data: Dict[str, Any]) -> str:
        """确定计划类型"""
        fitness_goal = user_data['fitness_goal']
        age = user_data['age']
        height = user_data['height']
        weight = user_data['weight']
        
        # 计算BMI
        bmi = weight / ((height / 100) ** 2)
        
        # 采用中国成人 BMI 分类（WS/T 428-2013）：
        # 过低 <18.5；正常 18.5-23.9；超重 24.0-27.9；肥胖 ≥28.0
        # 基于BMI和用户目标确定计划类型
        if fitness_goal == '减脂':
            if bmi >= 24.0:  # 超重或肥胖（中国标准）
                return '减脂计划'
            else:
                return '塑形计划'  # BMI正常但想减脂，转为塑形
        elif fitness_goal == '增肌':
            if bmi < 18.5:  # 偏瘦
                return '增肌计划'
            else:
                return '塑形计划'  # BMI正常或偏高，转为塑形
        elif fitness_goal == '塑形':
            return '塑形计划'
        else:  # 健康
            return '健康计划'
    
    def _calculate_intensity(self, user_data: Dict[str, Any], plan_type: str) -> str:
        """计算训练强度"""
        age = user_data['age']
        
        # 基于年龄和计划类型确定强度（提示用）
        if plan_type == '减脂计划':
            if age < 30:
                return '中等-高强度'
            elif age < 50:
                return '中等强度'
            else:
                return '中等强度'
        elif plan_type == '增肌计划':
            if age < 40:
                return '高强度'
            else:
                return '中等强度'
        else:  # 塑形或健康计划
            if age < 50:
                return '中等强度'
            else:
                return '低-中等强度'
    
    def _select_best_equipment(self, plan_type: str, available_equipment: List[str]) -> str:
        """选择最佳器材"""
        if not available_equipment:
            return '无器材'
        
        # 获取计划类型对应的器材效果
        effectiveness = self.equipment_effectiveness[plan_type.replace('计划', '')]
        
        # 找到可用器材中效果最好的
        best_equipment = None
        best_score = 0
        
        for equipment in available_equipment:
            if equipment in effectiveness and effectiveness[equipment] > best_score:
                best_score = effectiveness[equipment]
                best_equipment = equipment
        
        return best_equipment or '无器材'
    
    def _create_weekly_schedule(self, user_data: Dict[str, Any], plan_type: str, equipment: str) -> List[Dict[str, Any]]:
        """创建周训练计划"""
        weekly_time = user_data['weekly_time']
        session_duration = user_data['session_duration']
        
        # 训练日安排
        training_days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        
        # 根据训练天数选择训练日
        if weekly_time <= 3:
            selected_days = ['周一', '周三', '周五']
        elif weekly_time == 4:
            selected_days = ['周一', '周二', '周四', '周五']
        else:  # 5天或更多
            selected_days = ['周一', '周二', '周三', '周四', '周五']
        
        # 生成训练计划
        schedule = []
        for day in selected_days:
            workout = {
                'day': day,
                'equipment': equipment,
                'type': self._get_workout_type(plan_type, equipment),
                'duration_min': session_duration,
                'target_calories': self._estimate_calories_with_met(equipment, session_duration, user_data.get('weight'))
            }
            schedule.append(workout)
        
        return schedule
    
    def _get_workout_type(self, plan_type: str, equipment: str) -> str:
        """获取训练类型"""
        if equipment == '无器材':
            return '自重训练'
        elif equipment in ['跑步机', '健身车']:
            return '有氧训练'
        elif equipment == '哑铃':
            return '力量训练'
        else:
            return '综合训练'
    
    def _estimate_calories_with_met(self, equipment: str, duration_min: int, weight_kg: float) -> float:
        """基于 MET 的卡路里估算
        参考公式：千卡 ≈ MET × 3.5 × 体重(kg) / 200 × 分钟
        参考：Ainsworth BE. et al., Compendium of Physical Activities
        """
        if not weight_kg:
            weight_kg = 65.0  # 缺体重时采用保守默认
        met = self.met_reference.get(equipment, 5.0)
        kcal = met * 3.5 * weight_kg / 200.0 * max(0, duration_min)
        return round(kcal, 1)
    
    def _calculate_target_weight(self, user_data: Dict[str, Any], plan_type: str) -> float:
        """计算目标体重"""
        current_weight = user_data['weight']
        height = user_data['height']
        
        if plan_type == '减脂计划':
            # 目标BMI设为22（健康范围）
            target_bmi = 22.0
            target_weight = target_bmi * ((height / 100) ** 2)
            return max(target_weight, current_weight * 0.85)  # 最多减重15%
        elif plan_type == '增肌计划':
            # 目标BMI设为24（健康范围上限）
            target_bmi = 24.0
            target_weight = target_bmi * ((height / 100) ** 2)
            return min(target_weight, current_weight * 1.15)  # 最多增重15%
        else:
            return current_weight  # 塑形和健康计划保持当前体重
    
    def _calculate_target_metrics(self, user_data: Dict[str, Any], plan_type: str) -> Dict[str, Any]:
        """计算目标指标"""
        session_duration = user_data['session_duration']
        weekly_time = user_data['weekly_time']
        weight = user_data['weight']
        
        weekly_duration = session_duration * weekly_time
        
        # 根据计划类型设定目标
        if plan_type == '减脂计划':
            # 以跑步机中等强度估计本周热量消耗
            weekly_calories = self._estimate_calories_with_met('跑步机', weekly_duration, weight)
            monthly_target = f"减重{max(2, int(weight * 0.05))}kg"
        elif plan_type == '增肌计划':
            weekly_calories = self._estimate_calories_with_met('哑铃', weekly_duration, weight)
            monthly_target = f"增肌{max(1, int(weight * 0.02))}kg"
        else:  # 塑形或健康计划
            weekly_calories = self._estimate_calories_with_met('无器材', weekly_duration, weight)
            monthly_target = "改善身体比例和线条"
        
        return {
            'weekly_duration_min': weekly_duration,
            'weekly_calories': round(weekly_calories, 1),
            'monthly_target': monthly_target,
            'recovery_days': 7 - weekly_time
        }

# 全局实例
plan_generator = SimplePlanGenerator()
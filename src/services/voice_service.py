# -*- coding: utf-8 -*-

import pyttsx3
import threading
import time

class VoiceService:
    def __init__(self):
        self.engine = None
        self.is_enabled = True
        self.is_speaking = False
        self.last_speak_time = 0
        self.min_speak_interval = 2.0
        self.init_engine()
    
    def init_engine(self):
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.setup_voice()
            print("语音服务初始化成功")
        except Exception as e:
            print(f"语音服务初始化失败: {e}")
            self.engine = None
    
    def setup_voice(self):
        if not self.engine:
            return
            
        try:
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 0.8)
            
            voices = self.engine.getProperty('voices')
            if voices:
                for voice in voices:
                    voice_name = voice.name.lower()
                    if any(keyword in voice_name for keyword in ['chinese', 'zh', 'mandarin']):
                        self.engine.setProperty('voice', voice.id)
                        break
                else:
                    if voices:
                        self.engine.setProperty('voice', voices[0].id)
        except Exception as e:
            print(f"语音设置失败: {e}")
    
    def speak(self, text, async_mode=True, force=False):
        if not self.is_enabled or not self.engine or not text:
            return
            
        current_time = time.time()
        if not force and (current_time - self.last_speak_time) < self.min_speak_interval:
            return
            
        self.last_speak_time = current_time
        
        if async_mode:
            thread = threading.Thread(target=self._speak_sync, args=(text,))
            thread.daemon = True
            thread.start()
        else:
            self._speak_sync(text)
    
    def _speak_sync(self, text):
        try:
            self.is_speaking = True
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"语音播放失败: {e}")
        finally:
            self.is_speaking = False
    
    def set_enabled(self, enabled):
        self.is_enabled = enabled
    
    def is_available(self):
        return self.engine is not None
    
    def speak_training_start(self, equipment):
        message = f"{equipment}训练开始，计时开始！"
        self.speak(message, force=True)
    
    def speak_training_process(self, equipment, elapsed_minutes):
        if elapsed_minutes > 0 and elapsed_minutes % 5 == 0:
            message = f"训练已进行{elapsed_minutes}分钟，请继续加油！"
            self.speak(message)
    
    def speak_training_end(self, equipment, duration_min, calories):
        duration_str = f"{duration_min:.1f}分钟"
        calories_str = f"{int(calories)}卡路里"
        
        message = f"训练完成，训练时长{duration_str}，消耗{calories_str}。"
        
        if calories >= 50:
            message += "训练效果很好！"
        else:
            message += "训练完成，请继续努力！"
        
        self.speak(message, force=True)
    
    def speak_system_guide(self, message_type):
        messages = {
            'start_training_first': "请先开始训练，然后打开实时监控。",
            'equipment_mismatch': "器材类型不匹配，请选择正确的器材。",
            'no_training': "请先开始训练。",
            'permission_denied': "此功能需要注册用户权限。",
            'voice_enabled': "语音提示已开启。",
            'voice_disabled': "语音提示已关闭。"
        }
        
        message = messages.get(message_type, message_type)
        self.speak(message)
    
    def cleanup(self):
        try:
            if self.engine:
                self.engine.stop()
                self.engine = None
        except Exception as e:
            print(f"语音服务清理失败: {e}")
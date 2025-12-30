"""
设置管理模型
"""

import json
import os
from typing import Dict, Any


class Settings:
    """设置管理类"""

    DEFAULT_SETTINGS = {
        'theme': 'cyberpunk_neon',
        'glass_opacity': 0.85,
        'font_size': 14,
        'font_family': 'Consolas',
        'window_opacity': 0.95,
        'animations_enabled': True,
        'shell_type': 'cmd',  # cmd or powershell
        'auto_save_history': True,
        'history_limit': 1000,
        'window_width': 1200,
        'window_height': 800,
        'colors': {
            'primary': '#00D4FF',
            'background': '#0A0E17',
            'secondary': '#1A1F2E',
            'text': '#E8EAF6',
            'secondary_text': '#B0B8C6',
            'success': '#2ED573',
            'warning': '#FFA502',
            'error': '#FF4757'
        }
    }

    def __init__(self, settings_path: str = None):
        """初始化设置"""
        if settings_path is None:
            config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
            os.makedirs(config_dir, exist_ok=True)
            settings_path = os.path.join(config_dir, 'settings.json')
        
        self.settings_path = settings_path
        self.settings = self.DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        """从文件加载设置"""
        if os.path.exists(self.settings_path):
            try:
                with open(self.settings_path, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # 合并设置，保留默认设置中不存在的键
                    self._merge_settings(loaded_settings)
            except Exception as e:
                print(f"加载设置失败: {e}")

    def save(self):
        """保存设置到文件"""
        try:
            with open(self.settings_path, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存设置失败: {e}")

    def _merge_settings(self, loaded: Dict[str, Any]):
        """合并加载的设置和默认设置"""
        for key, value in loaded.items():
            if key in self.settings and isinstance(self.settings[key], dict):
                if isinstance(value, dict):
                    self.settings[key].update(value)
                else:
                    self.settings[key] = value
            else:
                self.settings[key] = value

    def get(self, key: str, default=None):
        """获取设置值"""
        keys = key.split('.')
        value = self.settings
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

    def set(self, key: str, value: Any):
        """设置值"""
        keys = key.split('.')
        settings = self.settings
        for k in keys[:-1]:
            if k not in settings:
                settings[k] = {}
            settings = settings[k]
        settings[keys[-1]] = value
        self.save()

    def reset(self):
        """重置为默认设置"""
        self.settings = self.DEFAULT_SETTINGS.copy()
        self.save()

    def to_dict(self) -> Dict[str, Any]:
        """返回所有设置的字典"""
        return self.settings.copy()

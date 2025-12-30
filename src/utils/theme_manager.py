"""
主题管理器
Theme Manager
"""

import json
import os
from typing import Dict, Any


class ThemeManager:
    """主题管理类"""

    def __init__(self, theme_dir: str = None):
        """初始化主题管理器"""
        if theme_dir is None:
            theme_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                    'resources', 'themes')
        
        self.theme_dir = theme_dir
        self.current_theme = 'cyberpunk_neon'
        self.themes = {}
        self._load_all_themes()

    def _load_all_themes(self):
        """加载所有主题"""
        if not os.path.exists(self.theme_dir):
            return
        
        for filename in os.listdir(self.theme_dir):
            if filename.endswith('.json'):
                theme_path = os.path.join(self.theme_dir, filename)
                try:
                    with open(theme_path, 'r', encoding='utf-8') as f:
                        theme_data = json.load(f)
                        theme_name = theme_data.get('theme', filename[:-5])
                        self.themes[theme_name] = theme_data
                except Exception as e:
                    print(f"加载主题 {filename} 失败: {e}")

    def get_theme(self, theme_name: str = None) -> Dict[str, Any]:
        """获取主题配置"""
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, {})

    def set_theme(self, theme_name: str):
        """设置当前主题"""
        if theme_name in self.themes:
            self.current_theme = theme_name

    def get_available_themes(self) -> list:
        """获取可用主题列表"""
        return list(self.themes.keys())

    def save_theme(self, theme_name: str, theme_data: Dict[str, Any]):
        """保存主题配置"""
        theme_data['theme'] = theme_name
        theme_path = os.path.join(self.theme_dir, f"{theme_name}.json")
        
        try:
            with open(theme_path, 'w', encoding='utf-8') as f:
                json.dump(theme_data, f, indent=2, ensure_ascii=False)
            self.themes[theme_name] = theme_data
            return True
        except Exception as e:
            print(f"保存主题失败: {e}")
            return False

    def export_theme(self, theme_name: str, export_path: str) -> bool:
        """导出主题到指定路径"""
        if theme_name not in self.themes:
            return False
        
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(self.themes[theme_name], f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"导出主题失败: {e}")
            return False

    def import_theme(self, import_path: str) -> bool:
        """从指定路径导入主题"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                theme_data = json.load(f)
                theme_name = theme_data.get('theme', 'custom_theme')
                return self.save_theme(theme_name, theme_data)
        except Exception as e:
            print(f"导入主题失败: {e}")
            return False

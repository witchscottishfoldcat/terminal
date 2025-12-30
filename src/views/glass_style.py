"""
玻璃拟态样式系统
Glassmorphism Style System

实现半透明、毛玻璃模糊、渐变边框等视觉效果
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Tuple


class GlassStyle:
    """玻璃拟态样式管理器"""

    def __init__(self, settings=None):
        """初始化样式管理器"""
        self.settings = settings
        
        # Apple-Style Minimalist Palette
        self.colors = {
            'primary': '#FFFFFF',      # Ultra Clean White for key accents
            'secondary': '#8A8A8E',    # SF Pro Gray
            'accent': '#0A84FF',       # SF Pro Blue (Subtle)
            'background': '#000000',   # True Black for OLED/Glass feel
            'secondary_bg': '#1C1C1E', # Elevated Gray
            'text': '#F5F5F7',         # Off-white for reading comfort
            'secondary_text': '#86868B',
            'success': '#30D158',
            'warning': '#FFD60A',
            'error': '#FF453A',
            'cursor': '#0A84FF',        # Terminal cursor color (matches accent)
            'bold_foreground': '#FFFFFF',
            'bold_background': '#1C1C1E',
            'glass_bg': 'rgba(28, 28, 30, 0.60)', # More transparent, subtle
            'glass_border': '#333333'  # Almost invisible
        }
        
        # 极简玻璃配置
        self.glass_config = {
            'opacity': 0.92,
            'blur_radius': 30,
            'border_alpha': 0.0, # No visible heavy borders
            'border_width': 0    # Borderless design
        }

    def configure_styles(self, style: ttk.Style):
        """配置所有玻璃拟态样式"""
        self._configure_frame_styles(style)
        self._configure_button_styles(style)
        self._configure_label_styles(style)
        self._configure_entry_styles(style)
        self._configure_text_styles(style)
        self._configure_scrollbar_styles(style)

    def _configure_frame_styles(self, style: ttk.Style):
        """配置框架样式"""
        # 主容器
        style.configure('Glass.TFrame',
                       background=self.colors['background'],
                       relief='flat',
                       borderwidth=0)
        
        # 玻璃面板
        style.configure('GlassPanel.TFrame',
                       background=self.colors['background'], # Force background match
                       relief='flat',
                       borderwidth=0)
        
        # 导航栏
        style.configure('Nav.TFrame',
                       background=self.colors['background'], # Match main bg
                       relief='flat',
                       borderwidth=0)
        
        # 侧边栏
        style.configure('Sidebar.TFrame',
                       background=self.colors['background'],
                       relief='flat',
                       borderwidth=0)

    def _configure_button_styles(self, style: ttk.Style):
        """配置按钮样式"""
        # 一般设置所有按钮无边框
        style.layout('Primary.TButton', [('Button.focus', {'children': [('Button.padding', {'children': [('Button.label', {'side': 'left', 'expand': 1})], 'sticky': 'nswe'})], 'sticky': 'nswe'})])
        style.configure('Primary.TButton',
                       background=self.colors['primary'],
                       foreground=self.colors['background'],
                       borderwidth=0,
                       focuscolor=self.colors['background'], # No focus ring
                       padding=(20, 10),
                       font=('Segoe UI', 10, 'bold'))
        
        style.map('Primary.TButton',
                  background=[('active', self.colors['primary']), ('pressed', self.colors['accent'])],
                  foreground=[('active', self.colors['background'])],
                  relief=[('pressed', 'sunken')])
        
        # 次要按钮
        style.configure('Secondary.TButton',
                       background=self.colors['secondary'],
                       foreground=self.colors['text'],
                       borderwidth=0,
                       focuscolor='none',
                       padding=(15, 8),
                       font=('Segoe UI', 10))
        
        style.map('Secondary.TButton',
                  background=[('active', self.colors['secondary']), ('pressed', self.colors['accent'])])
        
        # 玻璃按钮
        style.configure('Glass.TButton',
                       background=self.colors['glass_bg'],
                       foreground=self.colors['text'],
                       borderwidth=self.glass_config['border_width'],
                       focuscolor='none',
                       padding=(15, 8),
                       font=('Segoe UI', 10))
        
        style.map('Glass.TButton',
                 background=[('active', self.colors['secondary_bg']), ('pressed', self.colors['background'])],
                 foreground=[('active', self.colors['primary'])])
        
        # 导航按钮
        style.configure('Nav.TButton',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['secondary_text'],
                       borderwidth=0,
                       focuscolor='none',
                       padding=(12, 8),
                       font=('Segoe UI', 9))
        
        style.map('Nav.TButton',
                 foreground=[('active', self.colors['text']), ('pressed', self.colors['primary'])],
                 background=[('active', self.colors['secondary_bg'])])
        
        # 选中状态的导航按钮
        style.configure('NavActive.TButton',
                       background=self.colors['primary'],
                       foreground=self.colors['background'],
                       borderwidth=0,
                       focuscolor='none',
                       padding=(12, 8),
                       font=('Segoe UI', 9, 'bold'))

    def _configure_label_styles(self, style: ttk.Style):
        """配置标签样式"""
        # 主标题
        style.configure('Title.TLabel',
                       background=self.colors['background'],
                       foreground=self.colors['primary'],
                       font=('Segoe UI', 18, 'bold'))
        
        # 副标题
        style.configure('Subtitle.TLabel',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['text'],
                       font=('Segoe UI', 13, 'bold'))
        
        # 正文
        style.configure('Body.TLabel',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['secondary_text'],
                       font=('Segoe UI', 10))
        
        # 小标签
        style.configure('Small.TLabel',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['secondary_text'],
                       font=('Segoe UI', 9))
        
        # 状态标签
        style.configure('Success.TLabel',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['success'],
                       font=('Segoe UI', 9))
        
        style.configure('Warning.TLabel',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['warning'],
                       font=('Segoe UI', 9))
        
        style.configure('Error.TLabel',
                       background=self.colors['secondary_bg'],
                       foreground=self.colors['error'],
                       font=('Segoe UI', 9))

    def _configure_entry_styles(self, style: ttk.Style):
        """配置输入框样式"""
        # 主输入框
        style.configure('Glass.TEntry',
                       fieldbackground=self.colors['background'],
                       foreground=self.colors['text'],
                       borderwidth=0,
                       relief='flat',
                       insertbackground=self.colors['primary'],
                       font=('Consolas', 11))
        
        # 搜索框
        style.configure('Search.TEntry',
                       fieldbackground=self.colors['background'],
                       foreground=self.colors['text'],
                       borderwidth=0,
                       relief='flat',
                       insertbackground=self.colors['primary'],
                       font=('Segoe UI', 10))

    def _configure_text_styles(self, style: ttk.Style):
        """配置文本框样式"""
        # 终端输出
        style.configure('Terminal.TText',
                       background=self.colors['background'],
                       foreground=self.colors['text'],
                       borderwidth=0,
                       relief='flat',
                       font=('Consolas', 11),
                       tabstyle='wordprocessor',
                       wrap='none')

    def _configure_scrollbar_styles(self, style: ttk.Style):
        """配置滚动条样式"""
        style.configure('Glass.Vertical.TScrollbar',
                       background=self.colors['secondary_bg'],
                       troughcolor=self.colors['background'],
                       borderwidth=0,
                       arrowsize=14)
        
        style.configure('Glass.Horizontal.TScrollbar',
                       background=self.colors['secondary_bg'],
                       troughcolor=self.colors['background'],
                       borderwidth=0,
                       arrowsize=14)


class GlassFrame(ttk.Frame):
    """玻璃拟态框架"""

    def __init__(self, master, **kwargs):
        """初始化玻璃框架"""
        style = kwargs.pop('style', 'GlassPanel.TFrame')
        super().__init__(master, style=style, **kwargs)
        self.style = style


class GlassButton(ttk.Button):
    """玻璃拟态按钮"""

    def __init__(self, master, **kwargs):
        """初始化玻璃按钮"""
        style = kwargs.pop('style', 'Glass.TButton')
        super().__init__(master, style=style, **kwargs)


class GlassLabel(ttk.Label):
    """玻璃拟态标签"""

    def __init__(self, master, **kwargs):
        """初始化玻璃标签"""
        style = kwargs.pop('style', 'Body.TLabel')
        super().__init__(master, style=style, **kwargs)


class GradientBackground:
    """渐变背景效果"""
    
    @staticmethod
    def create_gradient_frame(master, colors: list, height: int = 2):
        """创建渐变效果的框架"""
        gradient_frame = tk.Frame(master, height=height, bg=colors[0])
        gradient_frame.pack(fill='x')
        return gradient_frame


class AnimationEffect:
    """动画效果管理"""
    
    @staticmethod
    def fade_in(widget, duration: int = 300):
        """淡入效果"""
        # Tkinter不支持真正的透明度动画，这里用颜色模拟
        pass
    
    @staticmethod
    def slide_in(widget, from_direction: str = 'left', distance: int = 50):
        """滑入效果"""
        # Tkinter的动画有限，这里保留接口
        pass

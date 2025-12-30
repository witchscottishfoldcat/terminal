"""
设置视图
Settings View

提供主题配置、字体设置、透明度调节等功能
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional
from .glass_style import GlassStyle, GlassFrame, GlassButton, GlassLabel


class SettingsView(ttk.Frame):
    """设置视图"""

    def __init__(self, master, glass_style: GlassStyle,
                 on_save: Optional[callable] = None,
                 on_reset: Optional[callable] = None,
                 on_nav_terminal: Optional[callable] = None,
                 on_nav_history: Optional[callable] = None,
                 on_nav_settings: Optional[callable] = None,
                 **kwargs):
        """
        初始化设置视图
        
        Args:
            master: 父容器
            glass_style: 玻璃样式对象
            on_save: 保存回调
            on_reset: 重置回调
            on_nav_*: 导航回调
        """
        super().__init__(master, **kwargs)
        self.glass_style = glass_style
        self.on_save = on_save
        self.on_reset = on_reset
        self.on_nav_terminal = on_nav_terminal
        self.on_nav_history = on_nav_history
        self.on_nav_settings = on_nav_settings
        
        # 设置变量
        self._init_variables()
        
        # 设置UI
        self._setup_ui()

    def _init_variables(self):
        """初始化变量"""
        # 主题设置
        self.theme_var = tk.StringVar(value='cyberpunk_neon')
        
        # 字体设置
        self.font_family_var = tk.StringVar(value='Consolas')
        self.font_size_var = tk.IntVar(value=14)
        
        # 透明度设置
        self.glass_opacity_var = tk.DoubleVar(value=0.85)
        self.window_opacity_var = tk.DoubleVar(value=0.95)
        
        # 动画设置
        self.animations_enabled_var = tk.BooleanVar(value=True)
        
        # Shell设置
        self.shell_type_var = tk.StringVar(value='cmd')

    def _setup_ui(self):
        """设置UI界面"""
        # 创建主容器
        self.main_container = tk.Frame(self, bg=self.glass_style.colors['background'])
        self.main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建滚动容器
        canvas = tk.Canvas(self.main_container, 
                           bg=self.glass_style.colors['background'],
                           highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_container, 
                                  orient='vertical',
                                  command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.glass_style.colors['background'])
        
        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # 创建设置区块
        self._create_theme_section(scroll_frame)
        self._create_font_section(scroll_frame)
        self._create_opacity_section(scroll_frame)
        self._create_animation_section(scroll_frame)
        self._create_shell_section(scroll_frame)
        self._create_button_section(scroll_frame)
        
        # 创建迭你导航栏
        self._create_status_indicator()
    
    def _create_status_indicator(self):
        """创建右下角迭你导航栏"""
        status_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        status_frame.place(relx=1.0, rely=1.0, anchor='se', x=-5, y=-5)
        
        # Shell状态指示器
        shell_label = tk.Label(status_frame, text='● CMD', font=('Segoe UI', 8),
                              bg=self.glass_style.colors['background'], fg='#30D158')
        shell_label.pack(side='right', padx=(10, 0))
        
        # Settings (当前活跃)
        settings_btn = tk.Label(status_frame, text='Settings', font=('Segoe UI', 8),
                               bg=self.glass_style.colors['background'], fg='#0A84FF', cursor='hand2')
        settings_btn.pack(side='right', padx=8)
        settings_btn.bind('<Button-1>', lambda e: self.on_nav_settings() if self.on_nav_settings else None)
        
        # History
        history_btn = tk.Label(status_frame, text='History', font=('Segoe UI', 8),
                              bg=self.glass_style.colors['background'], fg='#8E8E93', cursor='hand2')
        history_btn.pack(side='right', padx=8)
        history_btn.bind('<Button-1>', lambda e: self.on_nav_history() if self.on_nav_history else None)
        history_btn.bind('<Enter>', lambda e: history_btn.configure(fg='#0A84FF'))
        history_btn.bind('<Leave>', lambda e: history_btn.configure(fg='#8E8E93'))
        
        # Terminal
        terminal_btn = tk.Label(status_frame, text='Terminal', font=('Segoe UI', 8),
                               bg=self.glass_style.colors['background'], fg='#8E8E93', cursor='hand2')
        terminal_btn.pack(side='right', padx=8)
        terminal_btn.bind('<Button-1>', lambda e: self.on_nav_terminal() if self.on_nav_terminal else None)
        terminal_btn.bind('<Enter>', lambda e: terminal_btn.configure(fg='#0A84FF'))
        terminal_btn.bind('<Leave>', lambda e: terminal_btn.configure(fg='#8E8E93'))

    def _create_theme_section(self, parent):
        """创建主题设置区块"""
        section = self._create_section(parent, '🎨 主题设置')
        
        # 主题选择
        row1 = GlassFrame(section)
        row1.pack(fill='x', pady=5)
        
        GlassLabel(row1, text='主题:').pack(side='left', padx=5)
        
        theme_combo = ttk.Combobox(
            row1,
            textvariable=self.theme_var,
            values=['cyberpunk_neon', 'dark_glass', 'light_crystal'],
            state='readonly',
            width=20,
            style='Glass.TEntry'
        )
        theme_combo.pack(side='left', padx=5)
        
        # 预览
        preview_frame = GlassFrame(section)
        preview_frame.pack(fill='x', pady=10)
        
        GlassLabel(preview_frame, text='主题预览:').pack(anchor='w', padx=5)
        
        preview_box = tk.Frame(preview_frame, 
                              bg=self.glass_style.colors['primary'],
                              height=100)
        preview_box.pack(fill='x', padx=5, pady=5)

    def _create_font_section(self, parent):
        """创建字体设置区块"""
        section = self._create_section(parent, '📝 字体设置')
        
        # 字体家族
        row1 = GlassFrame(section)
        row1.pack(fill='x', pady=5)
        
        GlassLabel(row1, text='字体:').pack(side='left', padx=5)
        
        font_combo = ttk.Combobox(
            row1,
            textvariable=self.font_family_var,
            values=['Consolas', 'JetBrains Mono', 'Fira Code', 'Courier New'],
            state='readonly',
            width=20,
            style='Glass.TEntry'
        )
        font_combo.pack(side='left', padx=5)
        
        # 字体大小
        row2 = GlassFrame(section)
        row2.pack(fill='x', pady=5)
        
        GlassLabel(row2, text='字号:').pack(side='left', padx=5)
        
        size_scale = ttk.Scale(
            row2,
            from_=10,
            to=20,
            variable=self.font_size_var,
            orient='horizontal',
            length=200
        )
        size_scale.pack(side='left', padx=5)
        
        size_label = GlassLabel(row2, text='14px')
        size_label.pack(side='left', padx=5)
        
        # 绑定事件更新标签
        def update_size_label(val):
            size_label.config(text=f'{int(float(val))}px')
        
        size_scale.configure(command=update_size_label)

    def _create_opacity_section(self, parent):
        """创建透明度设置区块"""
        section = self._create_section(parent, '💎 透明度设置')
        
        # 玻璃面板透明度
        row1 = GlassFrame(section)
        row1.pack(fill='x', pady=5)
        
        GlassLabel(row1, text='玻璃面板透明度:').pack(side='left', padx=5)
        
        glass_scale = ttk.Scale(
            row1,
            from_=0.5,
            to=1.0,
            variable=self.glass_opacity_var,
            orient='horizontal',
            length=200
        )
        glass_scale.pack(side='left', padx=5)
        
        glass_label = GlassLabel(row1, text='85%')
        glass_label.pack(side='left', padx=5)
        
        def update_glass_label(val):
            glass_label.config(text=f'{int(float(val)*100)}%')
        
        glass_scale.configure(command=update_glass_label)
        
        # 窗口透明度
        row2 = GlassFrame(section)
        row2.pack(fill='x', pady=5)
        
        GlassLabel(row2, text='窗口透明度:').pack(side='left', padx=5)
        
        window_scale = ttk.Scale(
            row2,
            from_=0.7,
            to=1.0,
            variable=self.window_opacity_var,
            orient='horizontal',
            length=200
        )
        window_scale.pack(side='left', padx=5)
        
        window_label = GlassLabel(row2, text='95%')
        window_label.pack(side='left', padx=5)
        
        def update_window_label(val):
            window_label.config(text=f'{int(float(val)*100)}%')
        
        window_scale.configure(command=update_window_label)

    def _create_animation_section(self, parent):
        """创建动画设置区块"""
        section = self._create_section(parent, '✨ 动画效果')
        
        row = GlassFrame(section)
        row.pack(fill='x', pady=5)
        
        anim_check = ttk.Checkbutton(
            row,
            text='启用动画效果',
            variable=self.animations_enabled_var,
            style='Glass.TButton'
        )
        anim_check.pack(side='left', padx=5)

    def _create_shell_section(self, parent):
        """创建Shell设置区块"""
        section = self._create_section(parent, '🖥️ Shell配置')
        
        row = GlassFrame(section)
        row.pack(fill='x', pady=5)
        
        GlassLabel(row, text='默认Shell:').pack(side='left', padx=5)
        
        shell_combo = ttk.Combobox(
            row,
            textvariable=self.shell_type_var,
            values=['cmd', 'powershell'],
            state='readonly',
            width=15,
            style='Glass.TEntry'
        )
        shell_combo.pack(side='left', padx=5)

    def _create_button_section(self, parent):
        """创建按钮区块"""
        button_frame = GlassFrame(parent)
        button_frame.pack(fill='x', pady=20)
        
        # 保存按钮
        save_btn = GlassButton(button_frame, text='💾 保存设置',
                               command=self._on_save_click)
        save_btn.pack(side='left', padx=5)
        
        # 重置按钮
        reset_btn = GlassButton(button_frame, text='🔄 重置默认',
                               command=self._on_reset_click)
        reset_btn.pack(side='left', padx=5)

    def _create_section(self, parent, title: str) -> GlassFrame:
        """创建设置区块"""
        section = GlassFrame(parent)
        section.pack(fill='x', pady=10)
        
        # 标题
        title_label = GlassLabel(section, text=title, 
                                style='Subtitle.TLabel')
        title_label.pack(anchor='w', padx=5, pady=(5, 10))
        
        # 分隔线
        separator = ttk.Separator(section, orient='horizontal')
        separator.pack(fill='x', padx=5, pady=(0, 5))
        
        return section

    def _on_save_click(self):
        """保存按钮点击"""
        settings = self.get_settings()
        if self.on_save:
            self.on_save(settings)

    def _on_reset_click(self):
        """重置按钮点击"""
        if self.on_reset:
            self.on_reset()

    def get_settings(self) -> dict:
        """获取当前设置"""
        return {
            'theme': self.theme_var.get(),
            'font_family': self.font_family_var.get(),
            'font_size': self.font_size_var.get(),
            'glass_opacity': self.glass_opacity_var.get(),
            'window_opacity': self.window_opacity_var.get(),
            'animations_enabled': self.animations_enabled_var.get(),
            'shell_type': self.shell_type_var.get()
        }

    def load_settings(self, settings: dict):
        """加载设置"""
        self.theme_var.set(settings.get('theme', 'cyberpunk_neon'))
        self.font_family_var.set(settings.get('font_family', 'Consolas'))
        self.font_size_var.set(settings.get('font_size', 14))
        self.glass_opacity_var.set(settings.get('glass_opacity', 0.85))
        self.window_opacity_var.set(settings.get('window_opacity', 0.95))
        self.animations_enabled_var.set(settings.get('animations_enabled', True))
        self.shell_type_var.set(settings.get('shell_type', 'cmd'))

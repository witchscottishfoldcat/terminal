"""
应用主控制器
Application Controller

管理整个应用的生命周期和模块协调
"""

import tkinter as tk
from tkinter import ttk
import os
from typing import Optional

from ..database import Database
from ..models.history import CommandHistory
from ..models.settings import Settings
from ..models.bookmark import ProjectBookmark
from ..controllers.command_controller import CommandExecutor, CommandResult
from ..views.glass_style import GlassStyle
from ..views.terminal_view import TerminalView
from ..views.history_view import HistoryView
from ..views.settings_view import SettingsView
from ..utils.window_effect import WindowEffect


class AppController:
    """应用控制器"""

    def __init__(self):
        """初始化应用控制器"""
        self.root = tk.Tk()
        self.root.title('玻璃拟态终端 - Glass Terminal')
        
        # 初始化数据库
        self.db = Database()
        
        # 初始化模型
        self.history_model = CommandHistory(self.db)
        self.settings_model = Settings()
        self.bookmark_model = ProjectBookmark(self.db)
        
        # 初始化命令执行器
        shell_type = self.settings_model.get('shell_type', 'cmd')
        self.executor = CommandExecutor(shell_type=shell_type)
        
        # 初始化样式
        self.glass_style = GlassStyle(self.settings_model)
        
        # 配置窗口
        self._configure_window()
        
        # 创建UI
        self._setup_ui()
        
        # 加载历史记录
        self._load_history()
        
        # 当前命令ID（用于更新历史记录）
        self.current_command_id: Optional[int] = None

    def _configure_window(self):
        """配置窗口属性"""
        # 获取窗口设置 - 更宽更矮的比例
        width = self.settings_model.get('window_width', 1400)
        height = self.settings_model.get('window_height', 500)
        opacity = self.settings_model.get('window_opacity', 0.95)
        
        # 设置窗口大小
        self.root.geometry(f'{width}x{height}')
        
        # 设置窗口最小大小
        self.root.minsize(800, 300)
        
        # 设置窗口透明度
        # 设置窗口透明度 (Base transparency for Tkinter)
        # Note: Acrylic effect handles actual background blur
        self.root.attributes('-alpha', opacity)
        
        # 开启无边框模式
        self.root.overrideredirect(True)
        # 必须设置背景色为纯黑或其他颜色以防止透明穿透成白色
        self.root.config(bg='#000000')
        
        # 设置窗口居中
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # 配置样式
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.glass_style.configure_styles(self.style)

    def _setup_ui(self):
        """设置UI界面"""
        # 创建主容器 - 不再创建导航栏
        # Ensure 0 padding to avoid "ghost borders"
        self.main_container = ttk.Frame(self.root, style='Glass.TFrame')
        self.main_container.pack(fill='both', expand=True, padx=0, pady=0)
        
        # 创建内容区域 - Apply Glass Style!
        self.content_frame = ttk.Frame(self.main_container, style='Glass.TFrame')
        self.content_frame.pack(fill='both', expand=True)
        
        # 创建各个视图
        self._create_views()
        
        # 默认显示终端视图
        self.show_terminal()
        
        # 绑定拖动到主容器和内容区域
        self.main_container.bind('<Button-1>', self.start_move)
        self.main_container.bind('<B1-Motion>', self.do_move)
        self.content_frame.bind('<Button-1>', self.start_move)
        self.content_frame.bind('<B1-Motion>', self.do_move)
        self.root.bind('<Button-1>', self.start_move)
        self.root.bind('<B1-Motion>', self.do_move)
        
        # 窗口控制按钮 - 移到右上角简化版
        from ..views.glass_style import GlassLabel
        controls_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        controls_frame.place(relx=1.0, rely=0, anchor='ne', x=-10, y=10)
        
        # 关闭按钮
        close_btn = tk.Label(controls_frame, text='×', font=('Segoe UI', 14), 
                            bg=self.glass_style.colors['background'], fg='#8E8E93', cursor='hand2')
        close_btn.pack(side='right', padx=5)
        close_btn.bind('<Button-1>', lambda e: self.root.quit())
        close_btn.bind('<Enter>', lambda e: close_btn.configure(fg='#FF453A'))
        close_btn.bind('<Leave>', lambda e: close_btn.configure(fg='#8E8E93'))
        
        # 最小化按钮
        min_btn = tk.Label(controls_frame, text='―', font=('Segoe UI', 10),
                          bg=self.glass_style.colors['background'], fg='#8E8E93', cursor='hand2')
        min_btn.pack(side='right', padx=5)
        min_btn.bind('<Button-1>', lambda e: self.minimize_window())
        min_btn.bind('<Enter>', lambda e: min_btn.configure(fg='white'))
        min_btn.bind('<Leave>', lambda e: min_btn.configure(fg='#8E8E93'))

    def _create_navbar(self):
        """创建导航栏"""
        navbar = ttk.Frame(self.main_container, style='Nav.TFrame')
        navbar.pack(fill='x', padx=0, pady=0)
        
        # Logo/标题
        title_label = ttk.Label(
            navbar,
            text='🔮 Glass Terminal',
            font=('Segoe UI', 12, 'bold'),
            background=self.glass_style.colors['secondary_bg'],
            foreground=self.glass_style.colors['primary']
        )
        title_label.pack(side='left', padx=20, pady=10)
        
        # 导航按钮容器
        nav_buttons = ttk.Frame(navbar, style='Nav.TFrame')
        nav_buttons.pack(side='left', padx=20)
        
        # 使用 GlassLabel 代替 Button 以获得绝对的无边框效果
        # 终端按钮
        from ..views.glass_style import GlassLabel
        
        self.terminal_btn = GlassLabel(
            nav_buttons,
            text='Terminal',
            style='Subtitle.TLabel'
        )
        self.terminal_btn.pack(side='left', padx=15)
        self.terminal_btn.bind('<Button-1>', lambda e: self.show_terminal())
        self.terminal_btn.bind('<Enter>', lambda e: self.terminal_btn.configure(foreground='white'))
        self.terminal_btn.bind('<Leave>', lambda e: self._update_nav_hover('terminal'))
        
        # 历史记录按钮
        self.history_btn = GlassLabel(
            nav_buttons,
            text='History',
            style='Body.TLabel'
        )
        self.history_btn.pack(side='left', padx=15)
        self.history_btn.bind('<Button-1>', lambda e: self.show_history())
        self.history_btn.bind('<Enter>', lambda e: self.history_btn.configure(foreground='white'))
        self.history_btn.bind('<Leave>', lambda e: self._update_nav_hover('history'))
        
        # 设置按钮
        self.settings_btn = GlassLabel(
            nav_buttons,
            text='Settings',
            style='Body.TLabel'
        )
        self.settings_btn.pack(side='left', padx=15)
        self.settings_btn.bind('<Button-1>', lambda e: self.show_settings())
        self.settings_btn.bind('<Enter>', lambda e: self.settings_btn.configure(foreground='white'))
        self.settings_btn.bind('<Leave>', lambda e: self._update_nav_hover('settings'))
        
        # 工作目录显示 - Minimalist
        self.working_dir_label = GlassLabel(
            navbar,
            text=f'{os.getcwd()}', # Clean text
            style='Small.TLabel'
        )
        self.working_dir_label.pack(side='right', padx=10, pady=10)
        
        # Window Controls (Close/Minimize)
        controls_frame = ttk.Frame(navbar, style='Nav.TFrame')
        controls_frame.pack(side='right', padx=5)
        
        # Close Button (X)
        self.close_btn = GlassLabel(controls_frame, text='✕', style='Body.TLabel')
        self.close_btn.pack(side='right', padx=8)
        self.close_btn.bind('<Button-1>', lambda e: self.root.quit())
        self.close_btn.bind('<Enter>', lambda e: self.close_btn.configure(foreground='#FF453A')) # Red hover
        self.close_btn.bind('<Leave>', lambda e: self.close_btn.configure(foreground=self.glass_style.colors['secondary_text']))
        
        # Minimize Button (-)
        self.min_btn = GlassLabel(controls_frame, text='―', style='Body.TLabel')
        self.min_btn.pack(side='right', padx=8)
        self.min_btn.bind('<Button-1>', lambda e: self.minimize_window())
        self.min_btn.bind('<Enter>', lambda e: self.min_btn.configure(foreground='white'))
        self.min_btn.bind('<Leave>', lambda e: self.min_btn.configure(foreground=self.glass_style.colors['secondary_text']))

        # Bind Dragging to Navbar
        navbar.bind('<Button-1>', self.start_move)
        navbar.bind('<B1-Motion>', self.do_move)
        title_label.bind('<Button-1>', self.start_move)
        title_label.bind('<B1-Motion>', self.do_move)

    def _create_views(self):
        """创建各个视图"""
        # 终端视图
        self.terminal_view = TerminalView(
            self.content_frame,
            self.glass_style,
            on_command=self._on_command,
            on_nav_terminal=self.show_terminal,
            on_nav_history=self.show_history,
            on_nav_settings=self.show_settings
        )
        
        # 历史记录视图
        self.history_view = HistoryView(
            self.content_frame,
            self.glass_style,
            on_select=self._on_history_select,
            on_run=self._run_history_command,
            on_nav_terminal=self.show_terminal,
            on_nav_history=self.show_history,
            on_nav_settings=self.show_settings
        )
        
        # 设置视图
        self.settings_view = SettingsView(
            self.content_frame,
            self.glass_style,
            on_save=self._on_settings_save,
            on_reset=self._on_settings_reset,
            on_nav_terminal=self.show_terminal,
            on_nav_history=self.show_history,
            on_nav_settings=self.show_settings
        )

    def show_terminal(self):
        """显示终端视图"""
        self._hide_all_views()
        self.terminal_view.pack(fill='both', expand=True)
        self._update_nav_button('terminal')
        self.terminal_view.set_focus()

    def show_history(self):
        """显示历史记录视图"""
        self._hide_all_views()
        self.history_view.pack(fill='both', expand=True)
        self._update_nav_button('history')
        self._refresh_history()

    def show_settings(self):
        """显示设置视图"""
        self._hide_all_views()
        self.settings_view.pack(fill='both', expand=True)
        self._update_nav_button('settings')
        # 加载当前设置
        settings = self.settings_model.to_dict()
        self.settings_view.load_settings(settings)

    def _hide_all_views(self):
        """隐藏所有视图"""
        self.terminal_view.pack_forget()
        self.history_view.pack_forget()
        self.settings_view.pack_forget()

    def _update_nav_button(self, active_view: str):
        """更新导航按钮状态 - 现在是无操作，因为移除了导航栏"""
        pass

    def _update_nav_hover(self, view: str):
        """Restore style after hover leaves - 现在是无操作"""
        pass

    def _on_command(self, command: str):
        """处理命令输入"""
        # 显示命令
        self.terminal_view.append_command(command)
        
        # 添加到历史记录
        self.current_command_id = self.history_model.add(
            command,
            self.executor.current_dir
        )
        
        # 执行命令
        self.executor.execute(
            command,
            on_output=self._on_output,
            on_error=self._on_error,
            on_complete=self._on_complete
        )

    def _on_output(self, text: str):
        """处理标准输出"""
        self.terminal_view.append_output(text, 'output')

    def _on_error(self, text: str):
        """处理错误输出"""
        self.terminal_view.append_output(text, 'error')

    def _on_complete(self, result: CommandResult):
        """处理命令完成"""
        # 显示结果
        self.terminal_view.append_result(result)
        
        # 更新历史记录
        if self.current_command_id:
            self.history_model.update_result(
                self.current_command_id,
                result.exit_code,
                result.stdout + result.stderr,
                result.duration
            )

    def _load_history(self):
        """加载历史记录"""
        pass  # 在显示历史视图时加载

    def _refresh_history(self):
        """刷新历史记录"""
        # 获取搜索和过滤条件
        keyword = self.history_view.get_search_keyword()
        status_filter = self.history_view.get_status_filter()
        favorite_only = self.history_view.get_favorite_only()
        
        # 搜索历史记录
        if keyword:
            records = self.history_model.search(keyword, limit=100)
        else:
            records = self.history_model.get_recent(limit=100)
        
        # 应用过滤
        if status_filter:
            records = [r for r in records if r.get('status') == status_filter]
        
        if favorite_only:
            records = [r for r in records if r.get('is_favorite')]
        
        # 更新视图
        self.history_view.update_history(records)

    def _on_history_select(self, record: dict):
        """选择历史记录"""
        # 显示记录详情（可以弹出对话框）
        pass

    def _run_history_command(self, command: str):
        """从历史记录运行命令"""
        # 切换到终端视图
        self.show_terminal()
        
        # 执行命令
        self._on_command(command)

    def _on_settings_save(self, settings: dict):
        """保存设置"""
        # 更新设置
        for key, value in settings.items():
            self.settings_model.set(key, value)
        
        # 应用窗口透明度
        self.root.attributes('-alpha', settings.get('window_opacity', 0.95))
        
        # 更新shell类型
        self.executor.shell_type = settings.get('shell_type', 'cmd')
        
        # 显示保存成功提示
        print('设置已保存')

    def _on_settings_reset(self):
        """重置设置"""
        self.settings_model.reset()
        settings = self.settings_model.to_dict()
        self.settings_view.load_settings(settings)
        print('设置已重置')

    def start_move(self, event):
        """Start window drag"""
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        """Perform window drag"""
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")

    def minimize_window(self):
        """Minimize window (hack for overrideredirect)"""
        # Overrideredirect windows cannot be minimized normally.
        # We need to withdraw it and create a dummy window or use other tricks.
        # For simplicity in this iteration, we use iconify which might not work perfectly with overrideredirect
        # Alternatively, we temporarily disable overrideredirect
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.bind('<FocusIn>', self._on_focus_in)
        
    def _on_focus_in(self, event):
        """Restore frameless state when restored"""
        if self.root.state() == 'normal':
             self.root.overrideredirect(True)
             self.root.unbind('<FocusIn>')

    def run(self):
        """运行应用"""
        # Apply Acrylic Effect after window is ready
        self.root.update_idletasks()
        try:
            hwnd = self.root.winfo_id()
            effect = WindowEffect()
            # Gradient color: Deep dark tint (AARRGGBB format is handled by utility)
            # Use #000000 or a very dark gray
            effect.set_acrylic_effect(hwnd, gradient_color="000000", opacity=0.6) 
        except Exception as e:
            print(f"Failed to apply acrylic effect: {e}")
            
        self.root.mainloop()

    def __del__(self):
        """析构函数"""
        if hasattr(self, 'db'):
            self.db.close()

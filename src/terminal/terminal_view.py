"""
Terminal View with ANSI Support
支持 ANSI 转义序列渲染的终端视图组件
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, List, Dict, Any
import time

from ..views.glass_style import GlassStyle
from .ansi_parser import ANSIParser


class ANSITerminalView(ttk.Frame):
    """支持 ANSI 渲染的终端视图"""

    def __init__(self, master, glass_style: GlassStyle,
                 cols: int = 120, rows: int = 30,
                 on_command: Optional[Callable[[str], None]] = None,
                 on_resize: Optional[Callable[[int, int], None]] = None,
                 on_nav_terminal: Optional[Callable[[], None]] = None,
                 on_nav_history: Optional[Callable[[], None]] = None,
                 on_nav_settings: Optional[Callable[[], None]] = None,
                 **kwargs):
        """
        初始化 ANSI 终端视图

        Args:
            master: 父容器
            glass_style: 玻璃样式对象
            cols: 终端列数
            rows: 终端行数
            on_command: 命令回调函数
            on_resize: 调整大小时的回调
            on_nav_terminal/history/settings: 导航回调
        """
        super().__init__(master, **kwargs)
        self.glass_style = glass_style
        self.cols = cols
        self.rows = rows
        self.on_command = on_command
        self.on_resize = on_resize
        self.on_nav_terminal = on_nav_terminal
        self.on_nav_history = on_nav_history
        self.on_nav_settings = on_nav_settings

        # ANSI 解析器
        self.ansi_parser = ANSIParser(cols, rows, colors=glass_style.colors)

        # 字符尺寸（根据字体计算）
        self.char_width = 9   # Consolas 11pt 的平均宽度
        self.char_height = 16  # Consolas 11pt 的高度

        # 光标状态
        self.cursor_x = 0
        self.cursor_y = 0
        self.cursor_visible = True
        self.cursor_blink = True

        # 输入缓冲区（用于暂存用户输入，回车时才发送）
        self.input_buffer = []

        # 设置 UI
        self._setup_ui()

        # 启动光标闪烁
        self._start_cursor_blink()

    def _setup_ui(self):
        """设置 UI 界面"""
        # 主容器
        self.main_container = tk.Frame(self, bg=self.glass_style.colors['background'])
        self.main_container.pack(fill='both', expand=True, padx=0, pady=0)

        # 创建终端 Canvas
        self._create_terminal_canvas()

        # 创建右下角迷你导航栏和状态指示器
        self._create_status_indicator()

    def _create_terminal_canvas(self):
        """创建终端 Canvas（用于 ANSI 渲染）"""
        # Canvas 框架
        canvas_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        canvas_frame.pack(fill='both', expand=True, padx=15, pady=(5, 5))

        # 创建 Canvas（不设置固定尺寸，让它自适应）
        self.terminal_canvas = tk.Canvas(
            canvas_frame,
            background=self.glass_style.colors['background'],
            highlightthickness=0,
            borderwidth=0
        )
        self.terminal_canvas.pack(fill='both', expand=True)

        # 点击 Canvas 时聚焦到隐藏输入框
        self.terminal_canvas.bind('<Button-1>', self._on_canvas_click)

        # 创建隐藏的输入框用于接收键盘输入
        self.hidden_entry = tk.Entry(
            canvas_frame,
            width=1,
            highlightthickness=0,
            borderwidth=0
        )
        # 不显示这个输入框
        self.hidden_entry.place(x=-100, y=-100)
        # 绑定键盘事件
        self.hidden_entry.bind('<Key>', self._on_hidden_entry_key)
        # 绑定焦点事件
        self.hidden_entry.bind('<FocusOut>', self._on_focus_out)

        # 初始化字符缓存（用于优化渲染）
        self._char_cache: Dict[str, int] = {}

    def feed_ansi(self, data: bytes) -> None:
        """
        喂入 ANSI 数据并更新显示

        Args:
            data: 来自 PTY 的原始字节流
        """
        # 喂入 ANSI 解析器
        self.ansi_parser.feed(data)

        # 更新光标位置
        self.cursor_x, self.cursor_y = self.ansi_parser.get_cursor_position()

        # 渲染屏幕
        self._render_screen()

    def _render_screen(self):
        """渲染整个屏幕"""
        # 清空 Canvas
        self.terminal_canvas.delete('all')

        # 获取格式化后的行数据
        lines = self.ansi_parser.get_lines()

        # 使用 PTY 的光标位置（PTY 会处理回显，所以我们不需要自己渲染输入）
        self.cursor_x, self.cursor_y = self.ansi_parser.get_cursor_position()

        # 渲染每一行
        for y, line_chars in enumerate(lines):
            for x, char_dict in enumerate(line_chars):
                char = char_dict['char']

                # 计算 Canvas 坐标（减少偏移量）
                canvas_x = 2 + x * self.char_width
                canvas_y = 2 + y * self.char_height

                # 绘制字符背景（如果与默认背景不同）
                bg_color = char_dict['bg']
                if bg_color != self.glass_style.colors['background']:
                    self.terminal_canvas.create_rectangle(
                        canvas_x, canvas_y,
                        canvas_x + self.char_width,
                        canvas_y + self.char_height,
                        fill=bg_color,
                        outline=''
                    )

                # 绘制字符（空格也绘制，保持位置正确）
                fg_color = char_dict['fg']
                font = self._get_font(char_dict)

                self.terminal_canvas.create_text(
                    canvas_x + self.char_width // 2,
                    canvas_y + self.char_height // 2,
                    text=char,
                    fill=fg_color,
                    font=font,
                    anchor='center'
                )

                # 绘制下划线
                if char_dict['underline']:
                    self.terminal_canvas.create_line(
                        canvas_x, canvas_y + self.char_height - 2,
                        canvas_x + self.char_width, canvas_y + self.char_height - 2,
                        fill=fg_color,
                        width=1
                    )

        # 绘制光标（下划线样式，更像真实终端）
        if self.cursor_blink:
            self._render_cursor()

    def _render_cursor(self):
        """渲染光标（下划线样式）"""
        # 计算光标位置（使用与字符渲染相同的偏移）
        cursor_canvas_x = 2 + self.cursor_x * self.char_width
        cursor_canvas_y = 2 + self.cursor_y * self.char_height

        # 绘制光标下划线（2像素高）
        self.terminal_canvas.create_rectangle(
            cursor_canvas_x,
            cursor_canvas_y + self.char_height - 3,
            cursor_canvas_x + self.char_width,
            cursor_canvas_y + self.char_height - 1,
            fill=self.glass_style.colors['cursor'],
            outline=''
        )

    def _get_font(self, char_dict: Dict[str, Any]) -> str:
        """
        根据字符样式获取字体

        Args:
            char_dict: 字符样式字典

        Returns:
            Tkinter 字体字符串
        """
        font_spec = ['Consolas', 10]

        if char_dict['bold']:
            font_spec.append('bold')

        return ' '.join(str(x) for x in font_spec)

    def _start_cursor_blink(self):
        """启动光标闪烁动画"""
        self._blink_cursor()

    def _blink_cursor(self):
        """光标闪烁回调"""
        self.cursor_blink = not self.cursor_blink
        if self.cursor_visible:
            self._render_cursor()
        self.after(500, self._blink_cursor)

    def _on_hidden_entry_key(self, event):
        """隐藏输入框的键盘事件（用于 PTY 模式）"""
        # 直接发送所有按键到 PTY，让 PTY 处理回显
        if self.on_command:
            if event.keysym == 'Return':
                self.on_command('\r')
            elif event.keysym == 'BackSpace':
                self.on_command('\b')
            elif event.keysym == 'Tab':
                self.on_command('\t')
            elif event.keysym == 'Escape':
                self.on_command('\x1b')
            elif event.keysym in ['Up', 'Down', 'Left', 'Right']:
                # 方向键 - 发送 ANSI 转义序列
                arrows = {
                    'Up': '\x1b[A',
                    'Down': '\x1b[B',
                    'Right': '\x1b[C',
                    'Left': '\x1b[D'
                }
                self.on_command(arrows[event.keysym])
            elif event.keysym in ['Home', 'End']:
                # Home/End 键
                if event.keysym == 'Home':
                    self.on_command('\x1b[H')
                else:
                    self.on_command('\x1b[F')
            elif event.keysym in ['Delete']:
                self.on_command('\x1b[3~')
            elif event.keysym in ['Prior', 'Next']:
                # Page Up/Down
                if event.keysym == 'Prior':
                    self.on_command('\x1b[5~')
                else:
                    self.on_command('\x1b[6~')
            elif event.keysym in ['Control_L', 'Control_R', 'Shift_L', 'Shift_R', 'Alt_L', 'Alt_R']:
                # 修饰键，忽略
                pass
            elif event.keysym.startswith('F') and event.keysym[1:].isdigit():
                # 功能键 F1-F12
                f_keys = {
                    'F1': '\x1bOP', 'F2': '\x1bOQ', 'F3': '\x1bOR', 'F4': '\x1bOS',
                    'F5': '\x1b[15~', 'F6': '\x1b[17~', 'F7': '\x1b[18~', 'F8': '\x1b[19~',
                    'F9': '\x1b[20~', 'F10': '\x1b[21~', 'F11': '\x1b[23~', 'F12': '\x1b[24~'
                }
                if event.keysym in f_keys:
                    self.on_command(f_keys[event.keysym])
            elif len(event.char) == 1:
                # 普通字符直接发送
                self.on_command(event.char)

        return 'break'

    def _on_canvas_click(self, event):
        """Canvas 点击事件 - 获取焦点到隐藏输入框"""
        self.hidden_entry.focus_set()

    def _on_focus_out(self, event):
        """失去焦点时（可选处理）"""
        pass

    def resize(self, cols: int, rows: int) -> None:
        """
        调整终端大小

        Args:
            cols: 新的列数
            rows: 新的行数
        """
        self.cols = cols
        self.rows = rows

        # 调整 ANSI 解析器
        self.ansi_parser.resize(cols, rows)

        # 通知回调
        if self.on_resize:
            self.on_resize(cols, rows)

    def set_focus(self):
        """设置焦点到隐藏输入框"""
        self.after(100, self._do_focus)

    def _do_focus(self):
        """实际设置焦点"""
        self.hidden_entry.focus_set()

    def append_output(self, text: str):
        """
        添加输出文本（用于兼容旧接口）

        Args:
            text: 要添加的文本
        """
        # 喂入 ANSI 数据
        self.ansi_parser.feed(text.encode('utf-8'))
        self._render_screen()

    def append_command(self, command: str):
        """添加命令显示"""
        # 在 PTY 模式下，命令会通过 PTY 输出
        pass

    def _create_status_indicator(self):
        """创建右下角状态指示器和迷你导航栏"""
        status_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        status_frame.place(relx=1.0, rely=1.0, anchor='se', x=-15, y=-8)

        # Shell状态指示器
        shell_label = tk.Label(
            status_frame,
            text='● PTY',
            font=('Segoe UI', 8),
            bg=self.glass_style.colors['background'],
            fg='#30D158'
        )
        shell_label.pack(side='right', padx=(10, 0))

        # 迷你导航栏 - Settings
        settings_btn = tk.Label(
            status_frame,
            text='Settings',
            font=('Segoe UI', 8),
            bg=self.glass_style.colors['background'],
            fg='#8E8E93',
            cursor='hand2'
        )
        settings_btn.pack(side='right', padx=8)
        settings_btn.bind('<Button-1>', lambda e: self.on_nav_settings() if self.on_nav_settings else None)
        settings_btn.bind('<Enter>', lambda e: settings_btn.configure(fg='#0A84FF'))
        settings_btn.bind('<Leave>', lambda e: settings_btn.configure(fg='#8E8E93'))

        # 迷你导航栏 - History
        history_btn = tk.Label(
            status_frame,
            text='History',
            font=('Segoe UI', 8),
            bg=self.glass_style.colors['background'],
            fg='#8E8E93',
            cursor='hand2'
        )
        history_btn.pack(side='right', padx=8)
        history_btn.bind('<Button-1>', lambda e: self.on_nav_history() if self.on_nav_history else None)
        history_btn.bind('<Enter>', lambda e: history_btn.configure(fg='#0A84FF'))
        history_btn.bind('<Leave>', lambda e: history_btn.configure(fg='#8E8E93'))

        # 迷你导航栏 - Terminal (当前活跃)
        terminal_btn = tk.Label(
            status_frame,
            text='Terminal',
            font=('Segoe UI', 8),
            bg=self.glass_style.colors['background'],
            fg='#0A84FF',  # 活跃状态
            cursor='hand2'
        )
        terminal_btn.pack(side='right', padx=8)
        terminal_btn.bind('<Button-1>', lambda e: self.on_nav_terminal() if self.on_nav_terminal else None)

"""
终端主界面
Terminal Main View

显示命令输入和输出区域
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import Optional, Callable
from .glass_style import GlassStyle, GlassFrame, GlassButton, GlassLabel
from ..controllers.command_controller import CommandResult


class TerminalView(ttk.Frame):
    """终端主视图"""

    def __init__(self, master, glass_style: GlassStyle, 
                 on_command: Optional[Callable[[str], None]] = None,
                 on_nav_terminal: Optional[Callable[[], None]] = None,
                 on_nav_history: Optional[Callable[[], None]] = None,
                 on_nav_settings: Optional[Callable[[], None]] = None,
                 **kwargs):
        """
        初始化终端视图
        
        Args:
            master: 父容器
            glass_style: 玻璃样式对象
            on_command: 命令回调函数
            on_nav_terminal/history/settings: 导航回调
        """
        super().__init__(master, **kwargs)
        self.glass_style = glass_style
        self.on_command = on_command
        self.on_nav_terminal = on_nav_terminal
        self.on_nav_history = on_nav_history
        self.on_nav_settings = on_nav_settings
        self.history_index = -1
        self.command_history = []
        
        self._setup_ui()

    def _setup_ui(self):
        """设置UI界面"""
        # 玻璃边缘框架 - 1px 微妙边框增加质感
        border_frame = tk.Frame(self, bg='#2A2A2E', padx=1, pady=1)
        border_frame.pack(fill='both', expand=True)
        
        # 主容器
        self.main_container = tk.Frame(border_frame, bg=self.glass_style.colors['background'])
        self.main_container.pack(fill='both', expand=True, padx=0, pady=0)
        
        # 创建输出区域
        self._create_output_area()

        # 创建输入区域
        self._create_input_area()
        
        # 右下角状态指示器
        self._create_status_indicator()

        # 设置初始焦点和光标
        self._initialize_cursor()
    
    def _create_status_indicator(self):
        """创建右下角状态指示器和迫你导航栏"""
        status_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        status_frame.place(relx=1.0, rely=1.0, anchor='se', x=-15, y=-8)
        
        # Shell状态指示器
        shell_label = tk.Label(
            status_frame, 
            text='● CMD',
            font=('Segoe UI', 8),
            bg=self.glass_style.colors['background'],
            fg='#30D158'
        )
        shell_label.pack(side='right', padx=(10, 0))
        
        # 迭你导航栏 - Settings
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
        
        # 迭你导航栏 - History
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
        
        # 迭你导航栏 - Terminal (当前活跃)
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


    def _create_output_area(self):
        """创建输出区域"""
        # 使用原生tk.Frame
        output_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        output_frame.pack(fill='both', expand=True, padx=15, pady=0)
        
        # 创建输出文本框
        self.output_text = tk.Text(
            output_frame,
            background=self.glass_style.colors['background'],
            foreground=self.glass_style.colors['text'],
            font=('Consolas', 11),
            wrap='none',
            borderwidth=0,
            relief='flat',
            highlightthickness=0,
            padx=5,
            pady=5
        )
        self.output_text.pack(fill='both', expand=True)
        
        # 配置颜色标签
        self._configure_text_tags()
        
        # 绑定滚动事件
        self.output_text.bind('<Button-1>', self._on_output_click)

    def _configure_text_tags(self):
        """配置文本标签颜色"""
        self.output_text.tag_config('command', 
                                   foreground=self.glass_style.colors['primary'],
                                   font=('Consolas', 11, 'bold'))
        self.output_text.tag_config('output',
                                   foreground=self.glass_style.colors['text'],
                                   font=('Consolas', 10))
        self.output_text.tag_config('error',
                                   foreground=self.glass_style.colors['error'],
                                   font=('Consolas', 10))
        self.output_text.tag_config('success',
                                   foreground=self.glass_style.colors['success'],
                                   font=('Consolas', 10))
        self.output_text.tag_config('warning',
                                   foreground=self.glass_style.colors['warning'],
                                   font=('Consolas', 10))
        self.output_text.tag_config('prompt',
                                   foreground=self.glass_style.colors['accent'],
                                   font=('Consolas', 10, 'bold'))

    def _create_input_area(self):
        """创建输入区域"""
        # 使用原生tk.Frame
        input_frame = tk.Frame(self.main_container, bg=self.glass_style.colors['background'])
        input_frame.pack(fill='x', padx=15, pady=(5, 12))
        
        # 提示符标签 - 缩小版
        prompt_label = tk.Label(
            input_frame, 
            text='❯',
            font=('Consolas', 12, 'bold'),
            bg=self.glass_style.colors['background'],
            fg='#0A84FF'
        )
        prompt_label.pack(side='left', padx=(0, 8))
        
        # 命令输入框
        self.command_entry = tk.Entry(
            input_frame,
            font=('Consolas', 11), 
            insertbackground='#0A84FF',
            insertwidth=2,
            relief='flat', 
            borderwidth=0,
            bg=self.glass_style.colors['background'],
            fg='#E5E5E7',
            selectbackground='#0A84FF',
            selectforeground='white',
            highlightthickness=0
        )
        self.command_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        # 绑定事件
        self.command_entry.bind('<Return>', self._on_command_submit)
        self.command_entry.bind('<Up>', self._on_history_up)
        self.command_entry.bind('<Down>', self._on_history_down)
        self.command_entry.bind('<Tab>', self._on_tab_complete)
        
        # 执行按钮 - 缩小版
        execute_btn = tk.Label(
            input_frame, 
            text='▶',
            font=('Segoe UI', 9),
            bg=self.glass_style.colors['background'],
            fg='#8E8E93',
            cursor='hand2'
        )
        execute_btn.pack(side='right', padx=(5, 0))
        execute_btn.bind('<Button-1>', lambda e: self._submit_command())
        execute_btn.bind('<Enter>', lambda e: execute_btn.configure(fg='#0A84FF'))
        execute_btn.bind('<Leave>', lambda e: execute_btn.configure(fg='#8E8E93'))

    def _on_command_submit(self, event=None):
        """命令提交事件"""
        self._submit_command()

    def _submit_command(self):
        """提交命令"""
        command = self.command_entry.get().strip()
        if command:
            # 添加到历史记录
            self.command_history.append(command)
            self.history_index = len(self.command_history)
            
            # 清空输入框
            self.command_entry.delete(0, 'end')
            
            # 回调命令
            if self.on_command:
                self.on_command(command)

    def _on_history_up(self, event):
        """向上浏览历史命令"""
        if self.command_history:
            if self.history_index > 0:
                self.history_index -= 1
                self.command_entry.delete(0, 'end')
                self.command_entry.insert(0, self.command_history[self.history_index])
        return 'break'

    def _on_history_down(self, event):
        """向下浏览历史命令"""
        if self.command_history:
            if self.history_index < len(self.command_history) - 1:
                self.history_index += 1
                self.command_entry.delete(0, 'end')
                self.command_entry.insert(0, self.command_history[self.history_index])
            else:
                self.history_index = len(self.command_history)
                self.command_entry.delete(0, 'end')
        return 'break'

    def _on_tab_complete(self, event):
        """Tab自动补全（预留接口）"""
        return 'break'

    def _on_output_click(self, event):
        """输出区域点击事件"""
        pass

    def append_output(self, text: str, tag: str = 'output'):
        """
        添加输出文本
        
        Args:
            text: 要添加的文本
            tag: 文本标签
        """
        self.output_text.configure(state='normal')
        self.output_text.insert('end', text, tag)
        self.output_text.insert('end', '\n')
        self.output_text.configure(state='disabled')
        self.output_text.see('end')

    def append_command(self, command: str):
        """添加命令显示"""
        self.output_text.configure(state='normal')
        self.output_text.insert('end', '\n> ', 'prompt')
        self.output_text.insert('end', command + '\n', 'command')
        self.output_text.configure(state='disabled')
        self.output_text.see('end')

    def append_result(self, result: CommandResult):
        """添加命令执行结果"""
        # 输出标准输出
        if result.stdout:
            self.append_output(result.stdout, 'output')
        
        # 输出错误信息
        if result.stderr:
            self.append_output(result.stderr, 'error')
        
        # 显示执行状态
        status_text = f'[退出码: {result.exit_code} 耗时: {result.duration:.2f}s]\n'
        if result.exit_code == 0:
            self.append_output(status_text, 'success')
        else:
            self.append_output(status_text, 'error')

    def clear_output(self):
        """清空输出"""
        self.output_text.configure(state='normal')
        self.output_text.delete(1.0, 'end')
        self.output_text.configure(state='disabled')

    def copy_output(self):
        """复制输出内容"""
        text = self.output_text.get(1.0, 'end')
        self.clipboard_clear()
        self.clipboard_append(text)

    def set_focus(self):
        """设置焦点到输入框"""
        self.command_entry.focus_set()

    def get_command(self) -> str:
        """获取当前输入的命令"""
        return self.command_entry.get()

    def clear_input(self):
        """清空输入框"""
        self.command_entry.delete(0, 'end')

    def _initialize_cursor(self):
        """初始化光标和焦点，类似CMD的效果"""
        # 设置焦点到输入框，使光标开始闪烁
        self.command_entry.focus_set()

        # 绑定输出区域点击事件，点击输出区域时聚焦到输入框
        self.output_text.bind('<Button-1>', lambda e: self.command_entry.focus_set())

        # 设置初始提示文字
        self.command_entry.insert(0, '')

        # 确保光标在末尾
        self.command_entry.icursor('end')

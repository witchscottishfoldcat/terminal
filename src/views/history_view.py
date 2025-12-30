"""
历史记录视图
History View

显示和搜索命令历史记录
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, List, Dict
from datetime import datetime
from .glass_style import GlassStyle, GlassFrame, GlassButton, GlassLabel


class HistoryView(ttk.Frame):
    """历史记录视图"""

    def __init__(self, master, glass_style: GlassStyle,
                 on_select: Optional[Callable[[dict], None]] = None,
                 on_run: Optional[Callable[[str], None]] = None,
                 on_nav_terminal: Optional[Callable[[], None]] = None,
                 on_nav_history: Optional[Callable[[], None]] = None,
                 on_nav_settings: Optional[Callable[[], None]] = None,
                 **kwargs):
        """
        初始化历史记录视图
        
        Args:
            master: 父容器
            glass_style: 玻璃样式对象
            on_select: 选择记录回调
            on_run: 运行命令回调
            on_nav_*: 导航回调
        """
        super().__init__(master, **kwargs)
        self.glass_style = glass_style
        self.on_select = on_select
        self.on_run = on_run
        self.on_nav_terminal = on_nav_terminal
        self.on_nav_history = on_nav_history
        self.on_nav_settings = on_nav_settings
        self.history_records: List[Dict] = []
        self.current_record_id: Optional[int] = None
        
        self._setup_ui()

    def _setup_ui(self):
        """设置UI界面"""
        # 创建主容器
        self.main_container = tk.Frame(self, bg=self.glass_style.colors['background'])
        self.main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建搜索栏
        self._create_search_bar()
        
        # 创建过滤栏
        self._create_filter_bar()
        
        # 创建历史列表
        self._create_history_list()
        
        # 创建操作栏
        self._create_action_bar()
        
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
        
        # Settings
        settings_btn = tk.Label(status_frame, text='Settings', font=('Segoe UI', 8),
                               bg=self.glass_style.colors['background'], fg='#8E8E93', cursor='hand2')
        settings_btn.pack(side='right', padx=8)
        settings_btn.bind('<Button-1>', lambda e: self.on_nav_settings() if self.on_nav_settings else None)
        settings_btn.bind('<Enter>', lambda e: settings_btn.configure(fg='#0A84FF'))
        settings_btn.bind('<Leave>', lambda e: settings_btn.configure(fg='#8E8E93'))
        
        # History (当前活跃)
        history_btn = tk.Label(status_frame, text='History', font=('Segoe UI', 8),
                              bg=self.glass_style.colors['background'], fg='#0A84FF', cursor='hand2')
        history_btn.pack(side='right', padx=8)
        history_btn.bind('<Button-1>', lambda e: self.on_nav_history() if self.on_nav_history else None)
        
        # Terminal
        terminal_btn = tk.Label(status_frame, text='Terminal', font=('Segoe UI', 8),
                               bg=self.glass_style.colors['background'], fg='#8E8E93', cursor='hand2')
        terminal_btn.pack(side='right', padx=8)
        terminal_btn.bind('<Button-1>', lambda e: self.on_nav_terminal() if self.on_nav_terminal else None)
        terminal_btn.bind('<Enter>', lambda e: terminal_btn.configure(fg='#0A84FF'))
        terminal_btn.bind('<Leave>', lambda e: terminal_btn.configure(fg='#8E8E93'))

    def _create_search_bar(self):
        """创建搜索栏"""
        search_frame = GlassFrame(self.main_container)
        search_frame.pack(fill='x', pady=(0, 10))
        
        # 搜索标签
        search_label = GlassLabel(search_frame, text='搜索:')
        search_label.pack(side='left', padx=(0, 5))
        
        # 搜索输入框
        self.search_entry = ttk.Entry(
            search_frame,
            style='Search.TEntry',
            width=40
        )
        self.search_entry.pack(side='left', fill='x', expand=True)
        self.search_entry.bind('<KeyRelease>', self._on_search)
        
        # 搜索按钮
        search_btn = GlassButton(search_frame, text='搜索',
                                 command=self._perform_search)
        search_btn.pack(side='left', padx=(5, 0))

    def _create_filter_bar(self):
        """创建过滤栏"""
        filter_frame = GlassFrame(self.main_container)
        filter_frame.pack(fill='x', pady=(0, 10))
        
        # 状态过滤标签
        status_label = GlassLabel(filter_frame, text='状态:')
        status_label.pack(side='left', padx=(0, 5))
        
        # 状态组合框
        self.status_var = tk.StringVar(value='全部')
        self.status_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.status_var,
            values=['全部', '成功', '失败'],
            state='readonly',
            width=10,
            style='Glass.TEntry'
        )
        self.status_combo.pack(side='left', padx=(0, 10))
        self.status_combo.bind('<<ComboboxSelected>>', self._on_filter)
        
        # 收藏过滤复选框
        self.favorite_var = tk.BooleanVar(value=False)
        favorite_check = ttk.Checkbutton(
            filter_frame,
            text='仅显示收藏',
            variable=self.favorite_var,
            command=self._on_filter,
            style='Glass.TButton'
        )
        favorite_check.pack(side='left')

    def _create_history_list(self):
        """创建历史列表"""
        list_frame = GlassFrame(self.main_container)
        list_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # 创建Treeview
        columns = ('command', 'timestamp', 'status')
        self.history_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            selectmode='browse'
        )
        
        # 配置列
        self.history_tree.heading('command', text='命令')
        self.history_tree.heading('timestamp', text='时间')
        self.history_tree.heading('status', text='状态')
        
        self.history_tree.column('command', width=400)
        self.history_tree.column('timestamp', width=180)
        self.history_tree.column('status', width=80)
        
        # 创建滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical',
                                  command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        # 打包
        self.history_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # 绑定选择事件
        self.history_tree.bind('<<TreeviewSelect>>', self._on_select)
        # 绑定双击事件
        self.history_tree.bind('<Double-1>', self._on_double_click)

    def _create_action_bar(self):
        """创建操作栏"""
        action_frame = GlassFrame(self.main_container)
        action_frame.pack(fill='x', pady=(0, 0))
        
        # 运行按钮
        run_btn = GlassButton(action_frame, text='运行',
                             command=self._run_selected)
        run_btn.pack(side='left', padx=5)
        
        # 收藏按钮
        self.favorite_btn = GlassButton(action_frame, text='收藏',
                                        command=self._toggle_favorite)
        self.favorite_btn.pack(side='left', padx=5)
        
        # 复制按钮
        copy_btn = GlassButton(action_frame, text='复制',
                              command=self._copy_command)
        copy_btn.pack(side='left', padx=5)
        
        # 清空按钮
        clear_btn = GlassButton(action_frame, text='清空历史',
                               command=self._clear_history)
        clear_btn.pack(side='right', padx=5)

    def _on_search(self, event=None):
        """搜索事件"""
        self._perform_search()

    def _perform_search(self):
        """执行搜索"""
        keyword = self.search_entry.get().strip()
        # 触发搜索回调，需要外部实现
        pass

    def _on_filter(self, event=None):
        """过滤事件"""
        # 触发过滤回调，需要外部实现
        pass

    def _on_select(self, event=None):
        """选择事件"""
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            record_id = item['tags'][0] if item['tags'] else None
            self.current_record_id = record_id
            
            if self.on_select and record_id:
                # 从records中查找
                for record in self.history_records:
                    if record.get('id') == record_id:
                        self.on_select(record)
                        break

    def _on_double_click(self, event):
        """双击事件 - 运行命令"""
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            command = item['values'][0] if item['values'] else None
            if command and self.on_run:
                self.on_run(command)

    def _run_selected(self):
        """运行选中的命令"""
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            command = item['values'][0] if item['values'] else None
            if command and self.on_run:
                self.on_run(command)

    def _toggle_favorite(self):
        """切换收藏状态"""
        if self.current_record_id:
            # 触发收藏切换回调
            pass

    def _copy_command(self):
        """复制命令"""
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            command = item['values'][0] if item['values'] else None
            if command:
                self.clipboard_clear()
                self.clipboard_append(command)

    def _clear_history(self):
        """清空历史"""
        # 触发清空回调
        pass

    def update_history(self, records: List[Dict]):
        """
        更新历史记录
        
        Args:
            records: 历史记录列表
        """
        # 清空当前列表
        self.history_tree.delete(*self.history_tree.get_children())
        self.history_records = records
        
        # 添加新记录
        for record in records:
            # 格式化时间
            timestamp = record.get('timestamp', '')
            if isinstance(timestamp, datetime):
                timestamp = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            
            # 状态文本和标签
            status = record.get('status', '')
            if status == 'success':
                status_text = '成功'
                status_tag = 'success'
            elif status == 'failed':
                status_text = '失败'
                status_tag = 'failed'
            else:
                status_text = status
                status_tag = status
            
            # 截取命令文本（显示前60个字符）
            command = record.get('command', '')
            display_command = command[:60] + '...' if len(command) > 60 else command
            
            # 插入记录
            item_id = self.history_tree.insert('', 'end', values=(
                display_command,
                timestamp,
                status_text
            ), tags=(record.get('id'), status_tag))

    def get_search_keyword(self) -> str:
        """获取搜索关键词"""
        return self.search_entry.get().strip()

    def get_status_filter(self) -> str:
        """获取状态过滤"""
        status = self.status_var.get()
        if status == '全部':
            return ''
        elif status == '成功':
            return 'success'
        elif status == '失败':
            return 'failed'
        return ''

    def get_favorite_only(self) -> bool:
        """获取是否仅显示收藏"""
        return self.favorite_var.get()

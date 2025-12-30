"""
Terminal Controller
协调 PTY、ANSI 解析器和视图的终端控制器
"""

import tkinter as tk
from typing import Optional, Callable

from ..controllers.pty_controller import PtyController
from ..views.glass_style import GlassStyle
from .ansi_parser import ANSIParser
from .terminal_view import ANSITerminalView


class TerminalController:
    """终端控制器，协调 PTY、ANSI 解析器和视图"""

    def __init__(self, master, glass_style: GlassStyle,
                 cols: int = 120, rows: int = 30,
                 shell: str = 'cmd.exe',
                 on_nav_terminal: Optional[Callable[[], None]] = None,
                 on_nav_history: Optional[Callable[[], None]] = None,
                 on_nav_settings: Optional[Callable[[], None]] = None):
        """
        初始化终端控制器

        Args:
            master: 父容器
            glass_style: 玻璃样式对象
            cols: 终端列数
            rows: 终端行数
            shell: Shell 命令（cmd.exe 或 powershell.exe）
            on_nav_terminal/history/settings: 导航回调
        """
        self.master = master
        self.glass_style = glass_style
        self.cols = cols
        self.rows = rows
        self.shell = shell

        # 创建 PTY 控制器
        self.pty_controller = PtyController()

        # 创建 ANSI 终端视图
        self.terminal_view = ANSITerminalView(
            master,
            glass_style,
            cols=cols,
            rows=rows,
            on_command=self._on_command,
            on_resize=self._on_resize,
            on_nav_terminal=on_nav_terminal,
            on_nav_history=on_nav_history,
            on_nav_settings=on_nav_settings
        )

        # 命令历史
        self.command_history: list = []
        self.history_index: int = -1

        # PTY 状态
        self.pty_started = False

        # 启动 PTY
        self._start_pty()

    def _start_pty(self):
        """启动 PTY 会话"""
        if self.pty_started:
            return

        # 构建带 ANSI 支持的 shell 命令
        shell_cmd = self.shell
        if 'powershell' in shell_cmd.lower():
            # PowerShell 需要设置 TERM 环境变量和启用虚拟终端
            shell_cmd = f'powershell.exe -NoProfile -NoExit -Command "$env:TERM=\'xterm-256color\'; [Console]::OutputEncoding = [System.Text.Encoding]::UTF8"'

        # 启动 PTY 进程
        success = self.pty_controller.spawn(
            shell_cmd,
            cols=self.cols,
            rows=self.rows,
            on_output=self._on_pty_output,
            on_exit=self._on_pty_exit
        )

        if success:
            self.pty_started = True
            print(f"[PTY] 已启动 {shell_cmd} (尺寸: {self.cols}x{self.rows})")
        else:
            print(f"[PTY] 启动失败")

    def _on_pty_output(self, data: bytes) -> None:
        """
        PTY 输出回调

        Args:
            data: 来自 PTY 的原始字节流
        """
        # 喂给视图进行 ANSI 解析和渲染
        self.terminal_view.feed_ansi(data)

    def _on_pty_exit(self, exit_code: int) -> None:
        """
        PTY 退出回调

        Args:
            exit_code: 退出码
        """
        print(f"[PTY] PTY 已退出 (退出码: {exit_code})")
        self.pty_started = False

    def _on_command(self, command: str) -> None:
        """
        用户命令回调

        Args:
            command: 用户输入的命令
        """
        # 特殊控制字符
        if command == '\x03':  # Ctrl+C
            self.pty_controller.send_ctrl_c()
            return
        elif command == '\x04':  # Ctrl+D
            self.pty_controller.send_ctrl_d()
            return

        # 添加到历史记录
        if command.strip():
            self.command_history.append(command)
            self.history_index = len(self.command_history)

        # 写入 PTY
        if self.pty_controller.is_alive():
            # 发送命令 + 回车
            self.pty_controller.write(command + '\r\n')

    def _on_resize(self, cols: int, rows: int) -> None:
        """
        终端调整大小回调

        Args:
            cols: 新的列数
            rows: 新的行数
        """
        self.cols = cols
        self.rows = rows

        # 调整 PTY 大小
        self.pty_controller.resize(cols, rows)

        print(f"[PTY] 终端已调整大小: {cols}x{rows}")

    def send_ctrl_c(self):
        """发送 Ctrl+C"""
        self.pty_controller.send_ctrl_c()

    def send_ctrl_d(self):
        """发送 Ctrl+D"""
        self.pty_controller.send_ctrl_d()

    def execute_command(self, command: str) -> None:
        """
        执行命令（供外部调用）

        Args:
            command: 要执行的命令
        """
        self._on_command(command)

    def is_pty_alive(self) -> bool:
        """检查 PTY 是否存活"""
        return self.pty_controller.is_alive()

    def terminate(self):
        """终止 PTY 会话"""
        if self.pty_started:
            self.pty_controller.terminate()
            self.pty_started = False
            print("[PTY] PTY 已终止")

    def get_terminal_view(self) -> ANSITerminalView:
        """获取终端视图组件"""
        return self.terminal_view

    def set_focus(self):
        """设置焦点到终端"""
        self.terminal_view.set_focus()

    def get_history(self) -> list:
        """获取命令历史"""
        return self.command_history.copy()

    def clear_history(self):
        """清空命令历史"""
        self.command_history.clear()
        self.history_index = -1

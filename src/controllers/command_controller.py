"""
命令执行控制器
Command Execution Controller

负责命令的执行、结果捕获和输出管理
"""

import subprocess
import threading
import os
import sys
from typing import Optional, Callable
from dataclasses import dataclass
from datetime import datetime


@dataclass
class CommandResult:
    """命令执行结果"""
    command: str
    exit_code: int
    stdout: str
    stderr: str
    duration: float
    timestamp: datetime
    status: str = 'success'


class CommandExecutor:
    """命令执行器"""

    def __init__(self, shell_type: str = 'cmd'):
        """
        初始化命令执行器
        
        Args:
            shell_type: shell类型，'cmd' 或 'powershell'
        """
        self.shell_type = shell_type.lower()
        self.current_dir = os.getcwd()

    def set_working_directory(self, path: str):
        """设置工作目录"""
        if os.path.isdir(path):
            self.current_dir = os.path.abspath(path)
            return True
        return False

    def execute(self, command: str, 
                on_output: Optional[Callable[[str], None]] = None,
                on_error: Optional[Callable[[str], None]] = None,
                on_complete: Optional[Callable[[CommandResult], None]] = None) -> threading.Thread:
        """
        异步执行命令
        
        Args:
            command: 要执行的命令
            on_output: 输出回调函数
            on_error: 错误回调函数
            on_complete: 完成回调函数
            
        Returns:
            执行线程
        """
        thread = threading.Thread(
            target=self._execute_command,
            args=(command, on_output, on_error, on_complete),
            daemon=True
        )
        thread.start()
        return thread

    def execute_sync(self, command: str) -> CommandResult:
        """
        同步执行命令
        
        Args:
            command: 要执行的命令
            
        Returns:
            命令执行结果
        """
        start_time = datetime.now()
        
        try:
            if self.shell_type == 'powershell':
                # PowerShell命令执行
                result = subprocess.run(
                    ['powershell', '-Command', command],
                    cwd=self.current_dir,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    timeout=300
                )
            else:
                # CMD命令执行
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=self.current_dir,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    timeout=300
                )
            
            duration = (datetime.now() - start_time).total_seconds()
            
            return CommandResult(
                command=command,
                exit_code=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                duration=duration,
                timestamp=start_time,
                status='success' if result.returncode == 0 else 'failed'
            )
            
        except subprocess.TimeoutExpired:
            return CommandResult(
                command=command,
                exit_code=-1,
                stdout='',
                stderr='Command timeout',
                duration=(datetime.now() - start_time).total_seconds(),
                timestamp=start_time,
                status='failed'
            )
        except Exception as e:
            return CommandResult(
                command=command,
                exit_code=-1,
                stdout='',
                stderr=str(e),
                duration=(datetime.now() - start_time).total_seconds(),
                timestamp=start_time,
                status='failed'
            )

    def _execute_command(self, command: str, 
                        on_output: Optional[Callable[[str], None]],
                        on_error: Optional[Callable[[str], None]],
                        on_complete: Optional[Callable[[CommandResult], None]]):
        """
        执行命令（内部方法）
        
        Args:
            command: 要执行的命令
            on_output: 输出回调
            on_error: 错误回调
            on_complete: 完成回调
        """
        start_time = datetime.now()
        stdout_lines = []
        stderr_lines = []
        exit_code = 0
        
        try:
            if self.shell_type == 'powershell':
                process = subprocess.Popen(
                    ['powershell', '-Command', command],
                    cwd=self.current_dir,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    bufsize=1,
                    universal_newlines=True
                )
            else:
                # 获取系统默认编码
                default_encoding = sys.getdefaultencoding() if sys.platform != 'win32' else 'gbk'

                process = subprocess.Popen(
                    command,
                    shell=True,
                    cwd=self.current_dir,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding=default_encoding,
                    errors='replace',
                    bufsize=1,
                    universal_newlines=True
                )
            
            # 实时读取输出
            def read_output(pipe, callback, output_list):
                for line in iter(pipe.readline, ''):
                    if line:
                        output_list.append(line)
                        if callback:
                            callback(line.rstrip())
                pipe.close()
            
            # 启动输出和错误读取线程
            stdout_thread = threading.Thread(
                target=read_output,
                args=(process.stdout, on_output, stdout_lines),
                daemon=True
            )
            stderr_thread = threading.Thread(
                target=read_output,
                args=(process.stderr, on_error, stderr_lines),
                daemon=True
            )
            
            stdout_thread.start()
            stderr_thread.start()
            
            # 等待进程完成
            exit_code = process.wait()
            
            stdout_thread.join()
            stderr_thread.join()
            
        except Exception as e:
            stderr_lines.append(str(e))
            exit_code = -1
        
        duration = (datetime.now() - start_time).total_seconds()
        
        result = CommandResult(
            command=command,
            exit_code=exit_code,
            stdout=''.join(stdout_lines),
            stderr=''.join(stderr_lines),
            duration=duration,
            timestamp=start_time,
            status='success' if exit_code == 0 else 'failed'
        )
        
        if on_complete:
            on_complete(result)

    def execute_git(self, git_command: str, **kwargs) -> threading.Thread:
        """执行Git命令"""
        full_command = f'git {git_command}'
        return self.execute(full_command, **kwargs)

    def execute_npm(self, npm_command: str, **kwargs) -> threading.Thread:
        """执行npm命令"""
        full_command = f'npm {npm_command}'
        return self.execute(full_command, **kwargs)

    def execute_pip(self, pip_command: str, **kwargs) -> threading.Thread:
        """执行pip命令"""
        full_command = f'pip {pip_command}'
        return self.execute(full_command, **kwargs)

    def execute_python(self, python_code: str, **kwargs) -> threading.Thread:
        """执行Python代码"""
        full_command = f'python -c "{python_code}"'
        return self.execute(full_command, **kwargs)

    def is_command_available(self, command: str) -> bool:
        """检查命令是否可用"""
        try:
            subprocess.run(
                ['where', command] if self.shell_type == 'cmd' else ['which', command],
                capture_output=True,
                shell=True,
                timeout=5
            )
            return True
        except:
            return False

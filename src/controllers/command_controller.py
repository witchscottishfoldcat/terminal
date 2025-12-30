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
        self.interactive_process = None  # 交互式进程
        self.is_interactive = False  # 是否处于交互模式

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
            # 获取系统环境变量，确保PATH等关键环境变量被传递
            import os
            env = os.environ.copy()

            # 检测是否是特殊交互式命令（claude需要在新窗口中）
            interactive_apps = ['claude', 'code', 'npm run', 'npx', 'python -i']
            is_special_interactive = any(command.lower().startswith(app) for app in interactive_apps)

            # 添加调试信息
            if on_output:
                on_output(f'[执行命令: {command}]')
                on_output(f'[工作目录: {self.current_dir}]')
                on_output(f'[Shell类型: {self.shell_type}]')

            # 对于claude等特殊交互式命令，在新的控制台窗口中运行
            if is_special_interactive and sys.platform == 'win32':
                subprocess.Popen(
                    f'start cmd /k "{command}"',
                    shell=True,
                    cwd=self.current_dir,
                    env=env
                )
                if on_output:
                    on_output(f'✓ 已在新窗口启动: {command}')
                    on_output('提示: 请在新打开的窗口中使用Claude')
                if on_complete:
                    result = CommandResult(
                        command=command,
                        exit_code=0,
                        stdout='',
                        stderr='',
                        duration=0.1,
                        timestamp=start_time,
                        status='success'
                    )
                    on_complete(result)
                return

            # 对于交互式命令（如python、node等），需要stdin支持
            if self.shell_type == 'powershell':
                process = subprocess.Popen(
                    ['powershell', '-Command', command],
                    cwd=self.current_dir,
                    env=env,
                    stdin=subprocess.PIPE,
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
                    env=env,
                    stdin=subprocess.PIPE,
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
                try:
                    for line in iter(pipe.readline, ''):
                        if line:
                            output_list.append(line)
                            if callback:
                                callback(line.rstrip())
                except Exception as e:
                    if callback:
                        callback(f'[读取输出错误: {str(e)}]')
                finally:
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
            error_msg = f'执行命令失败: {str(e)}'
            stderr_lines.append(error_msg)
            if on_error:
                on_error(error_msg)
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

    def start_interactive_session(self, command: str,
                               on_output: Optional[Callable[[str], None]] = None,
                               on_error: Optional[Callable[[str], None]] = None,
                               on_complete: Optional[Callable[[int], None]] = None):
        """
        启动交互式会话（如claude、python等）

        Args:
            command: 要执行的交互式命令
            on_output: 输出回调
            on_error: 错误回调
            on_complete: 进程退出回调（传入退出码）
        """
        # 先结束现有会话
        if self.interactive_process:
            self.stop_session()

        env = os.environ.copy()

        try:
            # 添加调试信息
            if on_output:
                on_output(f'[调试: 正在启动进程 {command}]')
                on_output(f'[调试: 工作目录 {self.current_dir}]')

            # 启动交互式进程
            if self.shell_type == 'powershell':
                self.interactive_process = subprocess.Popen(
                    ['powershell', '-Command', command],
                    cwd=self.current_dir,
                    env=env,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    bufsize=0  # 改为0以获得更快的响应
                )
            else:
                default_encoding = sys.getdefaultencoding() if sys.platform != 'win32' else 'gbk'

                self.interactive_process = subprocess.Popen(
                    command,
                    shell=True,
                    cwd=self.current_dir,
                    env=env,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding=default_encoding,
                    errors='replace',
                    bufsize=0  # 改为0以获得更快的响应
                )

            if on_output:
                on_output(f'[调试: 进程已启动, PID={self.interactive_process.pid}]')

            self.is_interactive = True

            # 启动输出读取线程
            def read_output():
                try:
                    while True:
                        line = self.interactive_process.stdout.readline()
                        if not line:
                            break
                        line = line.rstrip('\r\n')
                        if line and on_output:
                            on_output(line)
                except Exception as e:
                    if on_error:
                        on_error(f'读取输出错误: {str(e)}')

            def read_error():
                try:
                    while True:
                        line = self.interactive_process.stderr.readline()
                        if not line:
                            break
                        line = line.rstrip('\r\n')
                        if line and on_error:
                            on_error(line)
                except Exception as e:
                    if on_error:
                        on_error(f'读取错误错误: {str(e)}')

            threading.Thread(target=read_output, daemon=True).start()
            threading.Thread(target=read_error, daemon=True).start()

            # 监控进程退出
            def wait_for_exit():
                exit_code = self.interactive_process.wait()
                if on_output:
                    on_output(f'[调试: 进程已退出, 退出码={exit_code}]')
                self.is_interactive = False
                if on_complete:
                    on_complete(exit_code)

            threading.Thread(target=wait_for_exit, daemon=True).start()

            return True

        except Exception as e:
            error_msg = f'启动交互式会话失败: {str(e)}'
            if on_error:
                on_error(error_msg)
            return False

    def send_input(self, text: str):
        """
        向交互式进程发送输入

        Args:
            text: 要发送的文本
        """
        if self.interactive_process and self.is_interactive:
            try:
                # Windows需要\r\n作为换行
                input_text = text + '\r\n'
                self.interactive_process.stdin.write(input_text)
                self.interactive_process.stdin.flush()
                return True
            except Exception as e:
                return False
        else:
            print(f'[调试: 没有活跃的会话]')
            return False

    def stop_session(self):
        """停止当前的交互式会话"""
        if self.interactive_process and self.is_interactive:
            try:
                self.interactive_process.terminate()
                self.interactive_process.wait(timeout=2)
            except:
                try:
                    self.interactive_process.kill()
                except:
                    pass

            self.interactive_process = None
            self.is_interactive = False

    def is_in_session(self) -> bool:
        """检查是否处于交互式会话中"""
        return self.is_interactive and self.interactive_process is not None

"""
PTY Controller
Pseudo-Terminal Controller using pywinpty

Provides PTY-based terminal emulation for interactive CLI applications.
"""

import threading
from typing import Optional, Callable

try:
    from winpty import PtyProcess
except ImportError:
    raise ImportError("pywinpty is required. Install with: pip install pywinpty")


class PtyController:
    """PTY进程控制器（使用 pywinpty）"""

    def __init__(self):
        """初始化PTY控制器"""
        self.process: Optional[PtyProcess] = None
        self.on_output: Optional[Callable[[bytes], None]] = None
        self.on_exit: Optional[Callable[[int], None]] = None
        self._running = False
        self._read_thread: Optional[threading.Thread] = None
        self._cols: int = 120
        self._rows: int = 30

    def spawn(self, command: str = 'cmd.exe',
              cols: int = 120, rows: int = 30,
              on_output: Optional[Callable[[bytes], None]] = None,
              on_exit: Optional[Callable[[int], None]] = None) -> bool:
        """
        启动PTY进程

        Args:
            command: 要运行的命令
            cols: 终端列数
            rows: 终端行数
            on_output: 输出回调（接收 bytes，用于 ANSI 解析）
            on_exit: 退出回调

        Returns:
            是否成功启动
        """
        try:
            self.on_output = on_output
            self.on_exit = on_exit
            self._cols = cols
            self._rows = rows

            # 启动PTY进程（pywinpty 的 PtyProcess）
            self.process = PtyProcess.spawn(command, dimensions=(rows, cols))
            self._running = True

            # 启动读取线程
            self._read_thread = threading.Thread(target=self._read_loop, daemon=True)
            self._read_thread.start()

            return True
        except Exception as e:
            print(f"PTY spawn error: {e}")
            return False
    
    def _read_loop(self):
        """读取输出的循环（非阻塞）"""
        while self._running and self.process and self.process.isalive():
            try:
                # 读取输出（pywinpty.read() 返回 str，需要转换为 bytes）
                data_str = self.process.read(4096)
                if data_str:
                    # 将字符串编码为字节流（使用 UTF-8）
                    data_bytes = data_str.encode('utf-8', errors='replace')
                    if self.on_output:
                        self.on_output(data_bytes)
            except EOFError:
                break
            except Exception as e:
                if self._running:
                    print(f"PTY read error: {e}")
                break

        # 进程结束
        self._running = False
        if self.on_exit and self.process:
            try:
                exit_code = self.process.exitstatus if hasattr(self.process, 'exitstatus') else 0
                self.on_exit(exit_code)
            except:
                if self.on_exit:
                    self.on_exit(0)

    def write(self, data: str) -> bool:
        """
        向PTY发送输入

        Args:
            data: 要发送的数据

        Returns:
            是否成功发送
        """
        if self.process and self.process.isalive():
            try:
                self.process.write(data)
                return True
            except Exception as e:
                print(f"PTY write error: {e}")
                return False
        return False

    def resize(self, cols: int, rows: int):
        """调整终端大小"""
        if self.process and self.process.isalive():
            try:
                self.process.setwinsize(rows, cols)
                self._cols = cols
                self._rows = rows
            except Exception as e:
                print(f"PTY resize error: {e}")

    def is_alive(self) -> bool:
        """检查进程是否存活"""
        return self._running and self.process is not None and self.process.isalive()

    def terminate(self):
        """终止PTY进程"""
        self._running = False
        if self.process:
            try:
                self.process.terminate()
            except:
                pass
            self.process = None

    def send_ctrl_c(self):
        """发送Ctrl+C"""
        self.write('\x03')

    def send_ctrl_d(self):
        """发送Ctrl+D"""
        self.write('\x04')

    def get_size(self) -> tuple:
        """获取终端尺寸"""
        return (self._cols, self._rows)


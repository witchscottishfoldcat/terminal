"""
玻璃拟态终端应用 - 主入口
Glass Terminal Application

采用玻璃拟态（Glassmorphism）设计风格，集成开发工具，
支持Windows CMD和PowerShell命令执行及历史记录管理。
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.controllers.app_controller import AppController


def main():
    """应用主入口"""
    app = AppController()
    app.run()


if __name__ == '__main__':
    main()


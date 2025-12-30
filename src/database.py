"""
SQLite数据库模块
负责数据库初始化和基本操作
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional


class Database:
    """数据库管理类"""

    def __init__(self, db_path: str = None):
        """初始化数据库连接"""
        if db_path is None:
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'terminal.db')
        
        # 确保数据目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self.conn = None
        self._connect()
        self._init_tables()

    def _connect(self):
        """建立数据库连接"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def _init_tables(self):
        """初始化数据库表"""
        cursor = self.conn.cursor()
        
        # 命令历史记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS command_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                command TEXT NOT NULL,
                working_directory TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                exit_code INTEGER,
                duration REAL,
                status TEXT DEFAULT 'running',
                output TEXT,
                is_favorite INTEGER DEFAULT 0
            )
        ''')
        
        # 项目书签表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS project_bookmarks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                path TEXT NOT NULL UNIQUE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_accessed DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_command_timestamp ON command_history(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_command_status ON command_history(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_command_favorite ON command_history(is_favorite)')
        
        self.conn.commit()

    def execute_query(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """执行查询"""
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return cursor

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """执行更新操作，返回影响的行数"""
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        self.conn.commit()
        return cursor.rowcount

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None

    def __del__(self):
        """析构函数，确保连接关闭"""
        self.close()

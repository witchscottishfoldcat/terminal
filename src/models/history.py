"""
命令历史记录模型
"""

from typing import List, Optional
from datetime import datetime
from ..database import Database


class CommandHistory:
    """命令历史记录类"""

    def __init__(self, db: Database):
        self.db = db

    def add(self, command: str, working_dir: str = None) -> int:
        """添加新命令记录"""
        query = '''
            INSERT INTO command_history (command, working_directory, status)
            VALUES (?, ?, 'running')
        '''
        cursor = self.db.execute_query(query, (command, working_dir))
        return cursor.lastrowid

    def update_result(self, command_id: int, exit_code: int, 
                      output: str = '', duration: float = 0.0):
        """更新命令执行结果"""
        status = 'success' if exit_code == 0 else 'failed'
        query = '''
            UPDATE command_history
            SET exit_code = ?, output = ?, duration = ?, status = ?
            WHERE id = ?
        '''
        self.db.execute_update(query, (exit_code, output, duration, status, command_id))

    def get_recent(self, limit: int = 50) -> List[dict]:
        """获取最近的命令记录"""
        query = '''
            SELECT id, command, working_directory, timestamp, 
                   exit_code, status, is_favorite
            FROM command_history
            ORDER BY timestamp DESC
            LIMIT ?
        '''
        cursor = self.db.execute_query(query, (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def search(self, keyword: str, limit: int = 100) -> List[dict]:
        """搜索命令历史"""
        query = '''
            SELECT id, command, working_directory, timestamp, 
                   exit_code, status, is_favorite
            FROM command_history
            WHERE command LIKE ?
            ORDER BY timestamp DESC
            LIMIT ?
        '''
        cursor = self.db.execute_query(query, (f'%{keyword}%', limit))
        return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, command_id: int) -> Optional[dict]:
        """根据ID获取命令详情"""
        query = '''
            SELECT * FROM command_history WHERE id = ?
        '''
        cursor = self.db.execute_query(query, (command_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def toggle_favorite(self, command_id: int) -> bool:
        """切换收藏状态"""
        query = '''
            UPDATE command_history
            SET is_favorite = NOT is_favorite
            WHERE id = ?
        '''
        self.db.execute_update(query, (command_id,))
        return True

    def get_favorites(self, limit: int = 50) -> List[dict]:
        """获取收藏的命令"""
        query = '''
            SELECT id, command, working_directory, timestamp, status
            FROM command_history
            WHERE is_favorite = 1
            ORDER BY timestamp DESC
            LIMIT ?
        '''
        cursor = self.db.execute_query(query, (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def clear_all(self):
        """清空所有历史记录"""
        query = 'DELETE FROM command_history'
        self.db.execute_update(query)

    def clear_before_date(self, date: datetime):
        """清空指定日期之前的记录"""
        query = 'DELETE FROM command_history WHERE timestamp < ?'
        self.db.execute_update(query, (date,))

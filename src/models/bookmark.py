"""
项目书签管理模型
"""

from typing import List, Optional
from ..database import Database


class ProjectBookmark:
    """项目书签管理类"""

    def __init__(self, db: Database):
        self.db = db

    def add(self, name: str, path: str) -> int:
        """添加项目书签"""
        query = '''
            INSERT INTO project_bookmarks (name, path)
            VALUES (?, ?)
        '''
        cursor = self.db.execute_query(query, (name, path))
        return cursor.lastrowid

    def get_all(self) -> List[dict]:
        """获取所有书签"""
        query = '''
            SELECT id, name, path, created_at, last_accessed
            FROM project_bookmarks
            ORDER BY last_accessed DESC
        '''
        cursor = self.db.execute_query(query)
        return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, bookmark_id: int) -> Optional[dict]:
        """根据ID获取书签"""
        query = '''
            SELECT * FROM project_bookmarks WHERE id = ?
        '''
        cursor = self.db.execute_query(query, (bookmark_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update(self, bookmark_id: int, name: str = None, path: str = None):
        """更新书签"""
        updates = []
        params = []
        
        if name:
            updates.append('name = ?')
            params.append(name)
        if path:
            updates.append('path = ?')
            params.append(path)
        
        if updates:
            params.append(bookmark_id)
            query = f"UPDATE project_bookmarks SET {', '.join(updates)} WHERE id = ?"
            self.db.execute_update(query, tuple(params))

    def delete(self, bookmark_id: int):
        """删除书签"""
        query = 'DELETE FROM project_bookmarks WHERE id = ?'
        self.db.execute_update(query, (bookmark_id,))

    def update_last_accessed(self, bookmark_id: int):
        """更新最后访问时间"""
        query = '''
            UPDATE project_bookmarks
            SET last_accessed = CURRENT_TIMESTAMP
            WHERE id = ?
        '''
        self.db.execute_update(query, (bookmark_id,))

"""
记录仓储 - 处理占卜记录和用户数据的读写操作
负责与数据库中的用户表和占卜记录表进行交互
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.db_models import DivinationRecord, User


class RecordRepository:
    """记录数据仓储类"""
    
    def __init__(self, db_connection=None):
        """
        初始化记录仓储
        参数:
            db_connection: 数据库连接对象
        """
        self.db_connection = db_connection
        # 模拟内存存储，实际应使用数据库
        self._records_storage: List[DivinationRecord] = []
        self._users_storage: List[User] = []
        self._next_record_id = 1
        self._next_user_id = 1
        
    def save_divination_record(self, user_id: int, record_data: Dict[str, Any]) -> DivinationRecord:
        """
        保存占卜记录
        参数:
            user_id: 用户ID
            record_data: 占卜记录数据
        返回:
            保存的占卜记录对象
        """
        record = DivinationRecord(
            id=self._next_record_id,
            user_id=user_id,
            qigua_data=record_data.get("qigua_data", {}),
            paipan_data=record_data.get("paipan_data", {}),
            interpretation_data=record_data.get("interpretation_data"),
            question_type=record_data.get("question_type"),
            created_at=datetime.now()
        )
        
        self._records_storage.append(record)
        self._next_record_id += 1
        
        # 实际实现中应该执行SQL INSERT操作
        # cursor.execute("INSERT INTO divination_records (...) VALUES (...)", record.dict())
        
        return record
        
    def get_records_by_user(self, user_id: int, limit: Optional[int] = None, 
                           offset: Optional[int] = None) -> List[DivinationRecord]:
        """
        获取用户的占卜记录
        参数:
            user_id: 用户ID
            limit: 限制返回数量
            offset: 偏移量
        返回:
            用户的占卜记录列表
        """
        user_records = [record for record in self._records_storage if record.user_id == user_id]
        
        # 按创建时间倒序排列
        user_records.sort(key=lambda x: x.created_at, reverse=True)
        
        # 应用分页
        if offset:
            user_records = user_records[offset:]
        if limit:
            user_records = user_records[:limit]
            
        # 实际实现中应该执行SQL SELECT操作
        # cursor.execute("SELECT * FROM divination_records WHERE user_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?", 
        #               (user_id, limit, offset))
        
        return user_records
        
    def get_record_by_id(self, record_id: int) -> Optional[DivinationRecord]:
        """
        根据ID获取占卜记录
        参数:
            record_id: 记录ID
        返回:
            占卜记录对象或None
        """
        for record in self._records_storage:
            if record.id == record_id:
                return record
        return None
        
    def update_record_interpretation(self, record_id: int, interpretation_data: Dict[str, Any]) -> bool:
        """
        更新记录的解卦数据
        参数:
            record_id: 记录ID
            interpretation_data: 解卦数据
        返回:
            是否更新成功
        """
        record = self.get_record_by_id(record_id)
        if record:
            record.interpretation_data = interpretation_data
            # 实际实现中应该执行SQL UPDATE操作
            # cursor.execute("UPDATE divination_records SET interpretation_data = ? WHERE id = ?", 
            #               (json.dumps(interpretation_data), record_id))
            return True
        return False
        
    def delete_record(self, record_id: int, user_id: int) -> bool:
        """
        删除占卜记录（需要验证用户权限）
        参数:
            record_id: 记录ID
            user_id: 用户ID
        返回:
            是否删除成功
        """
        for i, record in enumerate(self._records_storage):
            if record.id == record_id and record.user_id == user_id:
                del self._records_storage[i]
                # 实际实现中应该执行SQL DELETE操作
                # cursor.execute("DELETE FROM divination_records WHERE id = ? AND user_id = ?", 
                #               (record_id, user_id))
                return True
        return False
        
    def create_user(self, username: str, email: Optional[str] = None) -> User:
        """
        创建新用户
        参数:
            username: 用户名
            email: 邮箱（可选）
        返回:
            创建的用户对象
        """
        user = User(
            id=self._next_user_id,
            username=username,
            email=email,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self._users_storage.append(user)
        self._next_user_id += 1
        
        # 实际实现中应该执行SQL INSERT操作
        # cursor.execute("INSERT INTO users (...) VALUES (...)", user.dict())
        
        return user
        
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        根据ID获取用户
        参数:
            user_id: 用户ID
        返回:
            用户对象或None
        """
        for user in self._users_storage:
            if user.id == user_id:
                return user
        return None
        
    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        根据用户名获取用户
        参数:
            username: 用户名
        返回:
            用户对象或None
        """
        for user in self._users_storage:
            if user.username == username:
                return user
        return None
        
    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> bool:
        """
        更新用户信息
        参数:
            user_id: 用户ID
            update_data: 更新数据
        返回:
            是否更新成功
        """
        user = self.get_user_by_id(user_id)
        if user:
            if "username" in update_data:
                user.username = update_data["username"]
            if "email" in update_data:
                user.email = update_data["email"]
            user.updated_at = datetime.now()
            
            # 实际实现中应该执行SQL UPDATE操作
            # cursor.execute("UPDATE users SET username = ?, email = ?, updated_at = ? WHERE id = ?", 
            #               (user.username, user.email, user.updated_at, user_id))
            return True
        return False
        
    def get_user_record_count(self, user_id: int) -> int:
        """
        获取用户的占卜记录总数
        参数:
            user_id: 用户ID
        返回:
            记录总数
        """
        count = sum(1 for record in self._records_storage if record.user_id == user_id)
        # 实际实现中应该执行SQL COUNT操作
        # cursor.execute("SELECT COUNT(*) FROM divination_records WHERE user_id = ?", (user_id,))
        return count
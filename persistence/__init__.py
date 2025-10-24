"""
小六壬占卜系统 - 持久化层模块
抽象所有的数据I/O操作（数据库和缓存）
"""

from .knowledge_repository import KnowledgeRepository
from .record_repository import RecordRepository  
from .cache_service import CacheService

__all__ = [
    'KnowledgeRepository',
    'RecordRepository',
    'CacheService'
]
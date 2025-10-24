"""
缓存服务 - 处理Redis缓存的读写操作
用于缓存知识库数据，提高系统性能
"""

import json
import pickle
from typing import Optional, Any, Dict
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from core.knowledge_base import KnowledgeBase


class CacheService:
    """缓存服务类"""
    
    def __init__(self, redis_client=None):
        """
        初始化缓存服务
        参数:
            redis_client: Redis客户端连接
        """
        self.redis_client = redis_client
        # 模拟内存缓存，实际应使用Redis
        self._memory_cache: Dict[str, Any] = {}
        
    def get_knowledge_base(self) -> Optional[KnowledgeBase]:
        """
        从缓存获取知识库
        返回:
            知识库对象或None
        """
        try:
            if self.redis_client:
                # 实际Redis实现
                cached_data = self.redis_client.get("knowledge_base")
                if cached_data:
                    return pickle.loads(cached_data)
            else:
                # 模拟缓存实现
                cached_data = self._memory_cache.get("knowledge_base")
                if cached_data:
                    return cached_data
                    
        except Exception as e:
            print(f"缓存读取错误: {e}")
            
        return None
        
    def set_knowledge_base(self, kb: KnowledgeBase, ttl: int = 3600) -> bool:
        """
        将知识库存入缓存
        参数:
            kb: 知识库对象
            ttl: 缓存过期时间（秒）
        返回:
            是否设置成功
        """
        try:
            if self.redis_client:
                # 实际Redis实现
                serialized_data = pickle.dumps(kb)
                return self.redis_client.setex("knowledge_base", ttl, serialized_data)
            else:
                # 模拟缓存实现
                self._memory_cache["knowledge_base"] = kb
                return True
                
        except Exception as e:
            print(f"缓存写入错误: {e}")
            return False
            
    def get_cached_data(self, key: str) -> Optional[Any]:
        """
        获取缓存数据
        参数:
            key: 缓存键
        返回:
            缓存的数据或None
        """
        try:
            if self.redis_client:
                cached_data = self.redis_client.get(key)
                if cached_data:
                    return json.loads(cached_data.decode('utf-8'))
            else:
                return self._memory_cache.get(key)
                
        except Exception as e:
            print(f"缓存读取错误: {e}")
            
        return None
        
    def set_cached_data(self, key: str, data: Any, ttl: int = 3600) -> bool:
        """
        设置缓存数据
        参数:
            key: 缓存键
            data: 要缓存的数据
            ttl: 缓存过期时间（秒）
        返回:
            是否设置成功
        """
        try:
            if self.redis_client:
                serialized_data = json.dumps(data, ensure_ascii=False)
                return self.redis_client.setex(key, ttl, serialized_data)
            else:
                self._memory_cache[key] = data
                return True
                
        except Exception as e:
            print(f"缓存写入错误: {e}")
            return False
            
    def delete_cached_data(self, key: str) -> bool:
        """
        删除缓存数据
        参数:
            key: 缓存键
        返回:
            是否删除成功
        """
        try:
            if self.redis_client:
                return bool(self.redis_client.delete(key))
            else:
                if key in self._memory_cache:
                    del self._memory_cache[key]
                    return True
                return False
                
        except Exception as e:
            print(f"缓存删除错误: {e}")
            return False
            
    def clear_cache(self) -> bool:
        """
        清空所有缓存
        返回:
            是否清空成功
        """
        try:
            if self.redis_client:
                return self.redis_client.flushdb()
            else:
                self._memory_cache.clear()
                return True
                
        except Exception as e:
            print(f"缓存清空错误: {e}")
            return False
            
    def cache_exists(self, key: str) -> bool:
        """
        检查缓存是否存在
        参数:
            key: 缓存键
        返回:
            缓存是否存在
        """
        try:
            if self.redis_client:
                return bool(self.redis_client.exists(key))
            else:
                return key in self._memory_cache
                
        except Exception as e:
            print(f"缓存检查错误: {e}")
            return False
            
    def get_cache_ttl(self, key: str) -> int:
        """
        获取缓存剩余过期时间
        参数:
            key: 缓存键
        返回:
            剩余时间（秒），-1表示永久，-2表示不存在
        """
        try:
            if self.redis_client:
                return self.redis_client.ttl(key)
            else:
                # 模拟实现，返回固定值
                return 3600 if key in self._memory_cache else -2
                
        except Exception as e:
            print(f"TTL查询错误: {e}")
            return -2
            
    def extend_cache_ttl(self, key: str, ttl: int) -> bool:
        """
        延长缓存过期时间
        参数:
            key: 缓存键
            ttl: 新的过期时间（秒）
        返回:
            是否设置成功
        """
        try:
            if self.redis_client:
                return bool(self.redis_client.expire(key, ttl))
            else:
                # 模拟实现，直接返回存在状态
                return key in self._memory_cache
                
        except Exception as e:
            print(f"TTL延长错误: {e}")
            return False
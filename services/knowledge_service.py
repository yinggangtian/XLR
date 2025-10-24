"""
知识服务 - 编排知识库的加载和缓存管理
负责协调知识库的数据获取、缓存和更新逻辑
"""

import sys
import os
from typing import Optional
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from core.knowledge_base import KnowledgeBase
from persistence.knowledge_repository import KnowledgeRepository
from persistence.cache_service import CacheService


class KnowledgeService:
    """知识服务类"""
    
    def __init__(self, repo: KnowledgeRepository, cache: CacheService):
        """
        初始化知识服务
        参数:
            repo: 知识库仓储
            cache: 缓存服务
        """
        self.knowledge_repo = repo
        self.cache_service = cache
        self._cached_kb: Optional[KnowledgeBase] = None
        
    def get_knowledge_base(self, force_reload: bool = False) -> KnowledgeBase:
        """
        获取知识库（优先从缓存获取）
        参数:
            force_reload: 是否强制重新加载
        返回:
            知识库对象
        """
        # 如果强制重新加载或内存中没有缓存，则重新获取
        if force_reload or self._cached_kb is None:
            # 首先尝试从缓存获取
            cached_kb = self.cache_service.get_knowledge_base()
            
            if cached_kb and cached_kb.is_loaded():
                self._cached_kb = cached_kb
                return self._cached_kb
                
            # 缓存未命中，从数据库加载
            self._cached_kb = self._load_from_database()
            
            # 加载成功后存入缓存
            if self._cached_kb and self._cached_kb.is_loaded():
                self.cache_service.set_knowledge_base(self._cached_kb, ttl=3600)
                
        return self._cached_kb
        
    def refresh_knowledge_base(self) -> KnowledgeBase:
        """
        刷新知识库（强制从数据库重新加载）
        返回:
            知识库对象
        """
        return self.get_knowledge_base(force_reload=True)
        
    def _load_from_database(self) -> KnowledgeBase:
        """
        从数据库加载知识库
        返回:
            知识库对象
        """
        kb = KnowledgeBase()
        
        try:
            # 加载六宫数据
            gong_data = self.knowledge_repo.get_all_gong_data()
            kb.load_gong_data(gong_data)
            
            # 加载六兽数据
            shou_data = self.knowledge_repo.get_all_shou_data()
            kb.load_shou_data(shou_data)
            
            # 加载六亲数据
            qin_data = self.knowledge_repo.get_all_qin_data()
            kb.load_qin_data(qin_data)
            
            # 加载地支数据
            dizhi_data = self.knowledge_repo.get_all_dizhi_data()
            kb.load_dizhi_data(dizhi_data)
            
            # 加载五行关系数据
            wuxing_relations = self.knowledge_repo.get_wuxing_relations()
            kb.load_wuxing_relations(wuxing_relations)
            
            print(f"知识库加载完成: 六宫{len(gong_data)}个, 六兽{len(shou_data)}个, "
                  f"六亲{len(qin_data)}个, 地支{len(dizhi_data)}个")
                  
        except Exception as e:
            print(f"知识库加载失败: {e}")
            # 可以选择返回空知识库或抛出异常
            
        return kb
        
    def validate_knowledge_base(self) -> bool:
        """
        验证知识库完整性
        返回:
            知识库是否完整
        """
        kb = self.get_knowledge_base()
        
        if not kb:
            return False
            
        # 检查各种数据是否完整
        validations = [
            len(kb.gong_data) >= 6,  # 至少6个宫位
            len(kb.shou_data) >= 6,  # 至少6个六兽
            len(kb.qin_data) >= 5,   # 至少5个六亲
            len(kb.dizhi_data) >= 12, # 12个地支
            len(kb.wuxing_relations) >= 5  # 5种五行关系
        ]
        
        return all(validations)
        
    def get_knowledge_stats(self) -> dict:
        """
        获取知识库统计信息
        返回:
            统计信息字典
        """
        kb = self.get_knowledge_base()
        
        if not kb:
            return {"error": "知识库未加载"}
            
        return {
            "gong_count": len(kb.gong_data),
            "shou_count": len(kb.shou_data),
            "qin_count": len(kb.qin_data),
            "dizhi_count": len(kb.dizhi_data),
            "wuxing_relations_count": len(kb.wuxing_relations),
            "is_complete": self.validate_knowledge_base(),
            "cache_status": "cached" if self.cache_service.cache_exists("knowledge_base") else "not_cached"
        }
        
    def clear_knowledge_cache(self) -> bool:
        """
        清除知识库缓存
        返回:
            是否清除成功
        """
        try:
            # 清除内存缓存
            self._cached_kb = None
            
            # 清除外部缓存
            return self.cache_service.delete_cached_data("knowledge_base")
            
        except Exception as e:
            print(f"清除缓存失败: {e}")
            return False
            
    def preload_knowledge_base(self) -> bool:
        """
        预加载知识库（用于系统启动时）
        返回:
            是否预加载成功
        """
        try:
            kb = self.get_knowledge_base()
            return kb is not None and kb.is_loaded()
            
        except Exception as e:
            print(f"预加载知识库失败: {e}")
            return False
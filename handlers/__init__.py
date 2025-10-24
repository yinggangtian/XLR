"""
小六壬占卜系统 - API处理层模块
负责解析API Gateway传入的请求，调用服务层，格式化HTTP响应
"""

from .qigua_handler import qigua_handler
from .jiegua_handler import jiegua_handler
from .find_object_handler import find_object_handler
from .history_handler import history_handler

__all__ = [
    'qigua_handler',
    'jiegua_handler',
    'find_object_handler', 
    'history_handler'
]
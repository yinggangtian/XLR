"""
小六壬占卜系统 - 数据模型模块
定义系统中使用的所有数据结构，包括API请求/响应模型和数据库模型
"""

from .dto import (
    QiguaRequest,
    JieguaRequest, 
    FindObjectRequest,
    PaipanResult,
    InterpretationResult,
    FindObjectResult,
    QiguaInfo
)

from .db_models import (
    DivinationRecord,
    User,
    Gong,
    Shou,
    Qin,
    DiZhi
)

__all__ = [
    'QiguaRequest',
    'JieguaRequest',
    'FindObjectRequest', 
    'PaipanResult',
    'InterpretationResult',
    'FindObjectResult',
    'QiguaInfo',
    'DivinationRecord',
    'User',
    'Gong',
    'Shou',
    'Qin',
    'DiZhi'
]
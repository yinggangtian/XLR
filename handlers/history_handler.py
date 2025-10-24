"""
历史记录API处理器 - 处理GET /api/history请求
负责获取用户占卜历史记录
"""

import json
from typing import Dict, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.dto import ApiResponse, HistoryResponse
from services.knowledge_service import KnowledgeService
from services.divination_service import DivinationService
from core.paipan_engine import PaipanEngine
from persistence.knowledge_repository import KnowledgeRepository
from persistence.record_repository import RecordRepository
from persistence.cache_service import CacheService


def history_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    历史记录Lambda函数处理器
    参数:
        event: API Gateway事件对象
        context: Lambda上下文对象
    返回:
        HTTP响应字典
    """
    try:
        # 1. 解析查询参数
        query_params = event.get('queryStringParameters', {}) or {}
        
        # 获取用户ID（必需参数）
        user_id = query_params.get('user_id')
        if not user_id:
            return _create_error_response(400, "缺少必需参数: user_id")
            
        try:
            user_id = int(user_id)
        except ValueError:
            return _create_error_response(400, "user_id必须是有效的整数")
            
        # 获取分页参数（可选）
        page = int(query_params.get('page', 1))
        page_size = int(query_params.get('page_size', 10))
        
        # 验证分页参数
        if page < 1:
            return _create_error_response(400, "页码必须大于0")
        if page_size < 1 or page_size > 100:
            return _create_error_response(400, "页大小必须在1-100之间")
            
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 2. 初始化依赖
        cache_service = CacheService()
        knowledge_repo = KnowledgeRepository()
        record_repo = RecordRepository()
        
        # 3. 初始化知识服务并获取知识库
        knowledge_service = KnowledgeService(knowledge_repo, cache_service)
        knowledge_base = knowledge_service.get_knowledge_base()
        
        if not knowledge_base or not knowledge_base.is_loaded():
            return _create_error_response(500, "知识库加载失败")
            
        # 4. 初始化占卜服务
        paipan_engine = PaipanEngine(knowledge_base)
        divination_service = DivinationService(paipan_engine, record_repo, knowledge_base)
        
        # 5. 获取历史记录
        history_data = divination_service.get_user_divination_history(user_id, page_size, offset)
        
        # 6. 构建响应
        history_response = HistoryResponse(
            records=history_data["records"],
            total_count=history_data["total_count"],
            page=page,
            page_size=page_size
        )
        
        api_response = ApiResponse(
            success=True,
            data=history_response.dict(),
            message="获取历史记录成功",
            error_code=None
        )
        
        return _create_success_response(api_response.dict())
        
    except Exception as e:
        print(f"历史记录处理异常: {str(e)}")
        return _create_error_response(500, "服务器内部错误")


def _create_success_response(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    创建成功响应
    参数:
        data: 响应数据
    返回:
        HTTP响应字典
    """
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
            "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
        },
        "body": json.dumps(data, ensure_ascii=False, indent=2, default=str)
    }


def _create_error_response(status_code: int, error_message: str) -> Dict[str, Any]:
    """
    创建错误响应
    参数:
        status_code: HTTP状态码
        error_message: 错误消息
    返回:
        HTTP响应字典
    """
    api_response = ApiResponse(
        success=False,
        data=None,
        message=error_message,
        error_code=f"E{status_code}"
    )
    
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
            "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
        },
        "body": json.dumps(api_response.dict(), ensure_ascii=False, indent=2, default=str)
    }
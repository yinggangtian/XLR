"""
起卦API处理器 - 处理POST /api/qigua请求
负责解析请求、调用起卦服务、返回排盘结果
"""

import json
from typing import Dict, Any
import sys
import os
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.dto import QiguaRequest, ApiResponse
from services.knowledge_service import KnowledgeService
from services.divination_service import DivinationService
from core.paipan_engine import PaipanEngine
from persistence.knowledge_repository import KnowledgeRepository
from persistence.record_repository import RecordRepository
from persistence.cache_service import CacheService


def qigua_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    起卦Lambda函数处理器
    参数:
        event: API Gateway事件对象
        context: Lambda上下文对象
    返回:
        HTTP响应字典
    """
    try:
        # 1. 解析请求体
        body = json.loads(event.get('body', '{}'))
        
        # 2. 验证和构建请求对象
        try:
            # 处理时间字段
            if 'qigua_time' in body and isinstance(body['qigua_time'], str):
                body['qigua_time'] = datetime.fromisoformat(body['qigua_time'].replace('Z', '+00:00'))
            elif 'qigua_time' not in body:
                body['qigua_time'] = datetime.now()
                
            qigua_request = QiguaRequest(**body)
        except Exception as e:
            return _create_error_response(400, f"请求参数无效: {str(e)}")
            
        # 3. 初始化依赖（依赖注入）
        cache_service = CacheService()
        knowledge_repo = KnowledgeRepository()
        record_repo = RecordRepository()
        
        # 4. 初始化知识服务并获取知识库
        knowledge_service = KnowledgeService(knowledge_repo, cache_service)
        knowledge_base = knowledge_service.get_knowledge_base()
        
        if not knowledge_base or not knowledge_base.is_loaded():
            return _create_error_response(500, "知识库加载失败")
            
        # 5. 初始化排盘引擎和占卜服务
        paipan_engine = PaipanEngine(knowledge_base)
        divination_service = DivinationService(paipan_engine, record_repo, knowledge_base)
        
        # 6. 验证请求
        is_valid, error_msg = divination_service.validate_qigua_request(qigua_request)
        if not is_valid:
            return _create_error_response(400, error_msg or "请求验证失败")
            
        # 7. 处理起卦
        paipan_result = divination_service.process_qigua(qigua_request)
        
        # 8. 构建成功响应
        response_data = {
            "paipan_result": paipan_result.dict(),
            "request_info": {
                "number1": qigua_request.number1,
                "number2": qigua_request.number2,
                "qigua_time": paipan_result.qigua_info.qigua_time.isoformat(),
                "question_type": qigua_request.question_type
            }
        }
        
        api_response = ApiResponse(
            success=True,
            data=response_data,
            message="起卦成功",
            error_code=None
        )
        
        return _create_success_response(api_response.dict())
        
    except Exception as e:
        print(f"起卦处理异常: {str(e)}")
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
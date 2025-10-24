"""
占卜服务 - 处理起卦和排盘的完整业务流程
协调PaipanEngine计算和RecordRepository存储
"""

from datetime import datetime
from typing import Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.dto import QiguaRequest, QiguaInfo, PaipanResult
from core.paipan_engine import PaipanEngine
from core.knowledge_base import KnowledgeBase
from persistence.record_repository import RecordRepository


class DivinationService:
    """占卜服务类"""
    
    def __init__(self, engine: PaipanEngine, record_repo: RecordRepository, kb: KnowledgeBase):
        """
        初始化占卜服务
        参数:
            engine: 排盘引擎
            record_repo: 记录仓储
            kb: 知识库
        """
        self.paipan_engine = engine
        self.record_repository = record_repo
        self.knowledge_base = kb
        
    def process_qigua(self, request: QiguaRequest) -> PaipanResult:
        """
        处理起卦请求（完整业务流程）
        参数:
            request: 起卦请求
        返回:
            排盘结果
        """
        # 1. 计算落宫
        luogong = self.paipan_engine.calculate_luogong(request.number1, request.number2)
        
        # 2. 获取时辰信息
        shichen_info = self.paipan_engine.get_shichen_info(request.qigua_time)
        
        # 3. 构建起卦信息
        qigua_info = QiguaInfo(
            number1=request.number1,
            number2=request.number2,
            qigua_time=request.qigua_time,
            luogong=luogong,
            shichen_info=shichen_info
        )
        
        # 4. 生成完整排盘
        paipan_result = self.paipan_engine.generate_paipan(qigua_info)
        
        # 5. 保存记录（如果提供了用户ID）
        if request.user_id:
            self._save_divination_record(request.user_id, qigua_info, paipan_result, request.question_type)
            
        return paipan_result
        
    def process_qigua_simple(self, num1: int, num2: int, qigua_time: Optional[datetime] = None) -> PaipanResult:
        """
        简化的起卦处理（不保存记录）
        参数:
            num1: 第一个报数
            num2: 第二个报数
            qigua_time: 起卦时间（可选，默认为当前时间）
        返回:
            排盘结果
        """
        if qigua_time is None:
            qigua_time = datetime.now()
            
        request = QiguaRequest(
            number1=num1,
            number2=num2,
            qigua_time=qigua_time,
            question_type=None,
            gender=None, 
            user_id=None
        )
        
        return self.process_qigua(request)
        
    def get_user_divination_history(self, user_id: int, limit: Optional[int] = 10, 
                                   offset: Optional[int] = 0) -> dict:
        """
        获取用户的占卜历史
        参数:
            user_id: 用户ID
            limit: 限制数量
            offset: 偏移量
        返回:
            历史记录字典
        """
        records = self.record_repository.get_records_by_user(user_id, limit, offset)
        total_count = self.record_repository.get_user_record_count(user_id)
        
        return {
            "records": [record.dict() for record in records],
            "total_count": total_count,
            "limit": limit,
            "offset": offset or 0,
            "has_more": (offset or 0) + len(records) < total_count
        }
        
    def get_divination_record(self, record_id: int) -> Optional[dict]:
        """
        获取特定的占卜记录
        参数:
            record_id: 记录ID
        返回:
            占卜记录字典或None
        """
        record = self.record_repository.get_record_by_id(record_id)
        return record.dict() if record else None
        
    def delete_divination_record(self, record_id: int, user_id: int) -> bool:
        """
        删除占卜记录
        参数:
            record_id: 记录ID
            user_id: 用户ID（用于权限验证）
        返回:
            是否删除成功
        """
        return self.record_repository.delete_record(record_id, user_id)
        
    def validate_qigua_request(self, request: QiguaRequest) -> tuple[bool, Optional[str]]:
        """
        验证起卦请求
        参数:
            request: 起卦请求
        返回:
            (是否有效, 错误信息)
        """
        # 检查报数范围
        if not (1 <= request.number1 <= 6):
            return False, "第一个报数必须在1-6之间"
            
        if not (1 <= request.number2 <= 6):
            return False, "第二个报数必须在1-6之间"
            
        # 检查时间是否合理（不能太未来）
        if request.qigua_time > datetime.now():
            return False, "起卦时间不能是未来时间"
            
        # 检查知识库是否已加载
        if not self.knowledge_base.is_loaded():
            return False, "知识库未加载完成"
            
        return True, None
        
    def get_divination_statistics(self, user_id: int) -> dict:
        """
        获取用户占卜统计信息
        参数:
            user_id: 用户ID
        返回:
            统计信息字典
        """
        records = self.record_repository.get_records_by_user(user_id)
        
        # 统计各种信息
        total_count = len(records)
        question_types = {}
        monthly_counts = {}
        
        for record in records:
            # 统计问题类型
            q_type = record.question_type or "未分类"
            question_types[q_type] = question_types.get(q_type, 0) + 1
            
            # 统计月度占卜次数
            month_key = record.created_at.strftime("%Y-%m")
            monthly_counts[month_key] = monthly_counts.get(month_key, 0) + 1
            
        return {
            "total_divinations": total_count,
            "question_type_distribution": question_types,
            "monthly_counts": monthly_counts,
            "last_divination": records[0].created_at.isoformat() if records else None,
            "average_per_month": round(total_count / max(len(monthly_counts), 1), 2)
        }
        
    def _save_divination_record(self, user_id: int, qigua_info: QiguaInfo, 
                               paipan_result: PaipanResult, question_type: Optional[str]) -> None:
        """
        保存占卜记录
        参数:
            user_id: 用户ID
            qigua_info: 起卦信息
            paipan_result: 排盘结果
            question_type: 问题类型
        """
        record_data = {
            "qigua_data": qigua_info.dict(),
            "paipan_data": paipan_result.paipan_data,
            "question_type": question_type
        }
        
        self.record_repository.save_divination_record(user_id, record_data)
        
    def batch_process_qigua(self, requests: list[QiguaRequest]) -> list[PaipanResult]:
        """
        批量处理起卦请求
        参数:
            requests: 起卦请求列表
        返回:
            排盘结果列表
        """
        results = []
        
        for request in requests:
            try:
                result = self.process_qigua(request)
                results.append(result)
            except Exception as e:
                # 记录错误但继续处理其他请求
                print(f"批量处理起卦失败: {e}")
                continue
                
        return results
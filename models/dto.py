"""
DTO (Data Transfer Objects) - API输入输出模型
使用Pydantic进行数据验证
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class QiguaRequest(BaseModel):
    """起卦请求模型"""
    number1: int = Field(..., ge=1, le=6, description="第一个报数(1-6)")
    number2: int = Field(..., ge=1, le=6, description="第二个报数(1-6)")
    qigua_time: datetime = Field(..., description="起卦时间")
    question_type: Optional[str] = Field(None, description="问题类型")
    gender: Optional[str] = Field(None, description="性别")
    user_id: Optional[int] = Field(None, description="用户ID")


class QiguaInfo(BaseModel):
    """起卦信息模型"""
    number1: int
    number2: int
    qigua_time: datetime
    luogong: int
    shichen_info: Dict[str, Any]


class PaipanResult(BaseModel):
    """排盘结果模型"""
    qigua_info: QiguaInfo
    paipan_data: Dict[str, Any] = Field(..., description="完整排盘数据")
    creation_time: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class JieguaRequest(BaseModel):
    """解卦请求模型"""
    paipan_result: PaipanResult = Field(..., description="排盘结果")
    question_type: str = Field(..., description="问题类型")
    gender: str = Field(..., description="性别")
    user_id: Optional[int] = Field(None, description="用户ID")


class InterpretationResult(BaseModel):
    """解卦结果模型"""
    yongshen: List[str] = Field(..., description="用神")
    gong_analysis: Dict[str, Any] = Field(..., description="宫位分析")
    comprehensive_interpretation: str = Field(..., description="综合解读")
    detailed_analysis: Dict[str, Any] = Field(..., description="详细分析")
    
    
class FindObjectRequest(BaseModel):
    """寻物请求模型"""
    paipan_result: PaipanResult = Field(..., description="排盘结果")
    item_description: str = Field(..., description="物品描述")
    user_id: Optional[int] = Field(None, description="用户ID")


class FindObjectResult(BaseModel):
    """寻物结果模型"""
    direction_analysis: Dict[str, Any] = Field(..., description="方位分析")
    location_clues: List[str] = Field(..., description="位置线索")
    time_estimation: Dict[str, Any] = Field(..., description="时间估计")
    success_probability: float = Field(..., description="找到概率")
    detailed_guidance: str = Field(..., description="详细指导")


class HistoryResponse(BaseModel):
    """历史记录响应模型"""
    records: List[Dict[str, Any]] = Field(..., description="占卜记录列表")
    total_count: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页")
    page_size: int = Field(..., description="页大小")


class ApiResponse(BaseModel):
    """统一API响应模型"""
    success: bool = Field(True, description="请求是否成功")
    data: Optional[Any] = Field(None, description="响应数据")
    message: str = Field("Success", description="响应消息")
    error_code: Optional[str] = Field(None, description="错误代码")
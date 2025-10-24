"""
数据库模型 - 定义数据库表的ORM模型
使用Pydantic作为数据模型基础
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class User(BaseModel):
    """用户模型"""
    id: Optional[int] = Field(None, description="用户ID")
    username: str = Field(..., description="用户名")
    email: Optional[str] = Field(None, description="邮箱")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    
    class Config:
        from_attributes = True


class DivinationRecord(BaseModel):
    """占卜记录模型"""
    id: Optional[int] = Field(None, description="记录ID")
    user_id: int = Field(..., description="用户ID")
    qigua_data: Dict[str, Any] = Field(..., description="起卦数据")
    paipan_data: Dict[str, Any] = Field(..., description="排盘数据")
    interpretation_data: Optional[Dict[str, Any]] = Field(None, description="解卦数据")
    question_type: Optional[str] = Field(None, description="问题类型")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    
    class Config:
        from_attributes = True


class Gong(BaseModel):
    """六宫数据模型"""
    id: int = Field(..., description="宫位ID")
    name: str = Field(..., description="宫位名称")
    position: int = Field(..., description="位置序号")
    wuxing: str = Field(..., description="五行属性")
    meaning: str = Field(..., description="含义")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="其他属性")
    
    class Config:
        from_attributes = True


class Shou(BaseModel):
    """六兽数据模型"""
    id: int = Field(..., description="六兽ID")
    name: str = Field(..., description="六兽名称")
    position: int = Field(..., description="位置序号")
    wuxing: str = Field(..., description="五行属性")
    characteristics: str = Field(..., description="特征")
    meaning: str = Field(..., description="含义")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="其他属性")
    
    class Config:
        from_attributes = True


class Qin(BaseModel):
    """六亲数据模型"""
    id: int = Field(..., description="六亲ID")
    name: str = Field(..., description="六亲名称")
    relationship: str = Field(..., description="关系类型")
    meaning: str = Field(..., description="含义")
    usage_context: str = Field(..., description="使用语境")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="其他属性")
    
    class Config:
        from_attributes = True


class DiZhi(BaseModel):
    """地支数据模型"""
    id: int = Field(..., description="地支ID")
    name: str = Field(..., description="地支名称")
    order: int = Field(..., description="顺序")
    wuxing: str = Field(..., description="五行属性")
    shichen: str = Field(..., description="时辰")
    meaning: str = Field(..., description="含义")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="其他属性")
    
    class Config:
        from_attributes = True
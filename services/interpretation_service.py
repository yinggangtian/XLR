"""
解卦服务 - 处理解卦的完整业务流程
协调JieguaEngine进行综合解读和专项分析
"""

from typing import Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.dto import PaipanResult, JieguaRequest, InterpretationResult, FindObjectRequest, FindObjectResult
from core.jiegua_engine import JieguaEngine
from core.knowledge_base import KnowledgeBase
from persistence.record_repository import RecordRepository


class InterpretationService:
    """解卦服务类"""
    
    def __init__(self, engine: JieguaEngine, kb: KnowledgeBase, record_repo: Optional[RecordRepository] = None):
        """
        初始化解卦服务
        参数:
            engine: 解卦引擎
            kb: 知识库
            record_repo: 记录仓储（可选）
        """
        self.jiegua_engine = engine
        self.knowledge_base = kb
        self.record_repository = record_repo
        
    def get_general_interpretation(self, request: JieguaRequest) -> InterpretationResult:
        """
        获取综合解读
        参数:
            request: 解卦请求
        返回:
            解卦结果
        """
        # 验证请求
        is_valid, error_msg = self.validate_jiegua_request(request)
        if not is_valid:
            raise ValueError(f"解卦请求无效: {error_msg}")
            
        # 调用解卦引擎生成解读
        result = self.jiegua_engine.generate_interpretation(
            request.paipan_result,
            request.question_type,
            request.gender
        )
        
        # 保存解卦记录（如果提供了用户ID和记录仓储）
        if request.user_id and self.record_repository:
            self._save_interpretation_record(request, result)
            
        return result
        
    def get_find_object_interpretation(self, request: FindObjectRequest) -> FindObjectResult:
        """
        获取寻物专项解读
        参数:
            request: 寻物请求
        返回:
            寻物结果
        """
        # 验证请求
        is_valid, error_msg = self.validate_find_object_request(request)
        if not is_valid:
            raise ValueError(f"寻物请求无效: {error_msg}")
            
        # 调用解卦引擎进行寻物分析
        result = self.jiegua_engine.analyze_find_object(
            request.paipan_result,
            request.item_description
        )
        
        # 保存寻物记录（如果提供了用户ID和记录仓储）
        if request.user_id and self.record_repository:
            self._save_find_object_record(request, result)
            
        return result
        
    def analyze_yongshen(self, question_type: str, gender: str) -> dict:
        """
        分析用神选择
        参数:
            question_type: 问题类型
            gender: 性别
        返回:
            用神分析结果
        """
        yongshen_list = self.jiegua_engine.select_yongshen(question_type, gender)
        
        return {
            "question_type": question_type,
            "gender": gender,
            "primary_yongshen": yongshen_list[0] if yongshen_list else "世爻",
            "secondary_yongshen": yongshen_list[1:] if len(yongshen_list) > 1 else [],
            "yongshen_explanation": self._get_yongshen_explanation(question_type, yongshen_list)
        }
        
    def batch_interpretation(self, requests: list[JieguaRequest]) -> list[InterpretationResult]:
        """
        批量解卦处理
        参数:
            requests: 解卦请求列表
        返回:
            解卦结果列表
        """
        results = []
        
        for request in requests:
            try:
                result = self.get_general_interpretation(request)
                results.append(result)
            except Exception as e:
                print(f"批量解卦处理失败: {e}")
                continue
                
        return results
        
    def get_interpretation_guidance(self, question_type: str) -> dict:
        """
        获取解卦指导信息
        参数:
            question_type: 问题类型
        返回:
            指导信息字典
        """
        guidance_mapping = {
            "事业": {
                "focus_points": ["官鬼爻", "父母爻", "世爻应爻关系"],
                "key_factors": ["时运", "人际关系", "个人能力"],
                "suggestions": ["注意时机选择", "重视人脉建设", "提升专业能力"]
            },
            "财运": {
                "focus_points": ["妻财爻", "官鬼爻", "生克关系"],
                "key_factors": ["财源", "投资时机", "风险控制"],
                "suggestions": ["多元化收入", "谨慎投资", "储蓄理财"]
            },
            "感情": {
                "focus_points": ["世爻应爻", "妻财爻/官鬼爻", "桃花星"],
                "key_factors": ["缘分", "沟通", "相互理解"],
                "suggestions": ["真诚相待", "耐心沟通", "包容理解"]
            },
            "健康": {
                "focus_points": ["世爻", "父母爻", "子孙爻"],
                "key_factors": ["身体状况", "生活习惯", "医药治疗"],
                "suggestions": ["规律作息", "适度运动", "及时就医"]
            },
            "学业": {
                "focus_points": ["父母爻", "官鬼爻", "文昌星"],
                "key_factors": ["学习能力", "考试运势", "专业选择"],
                "suggestions": ["勤奋学习", "合理规划", "寻求指导"]
            }
        }
        
        return guidance_mapping.get(question_type, {
            "focus_points": ["世爻", "用神"],
            "key_factors": ["时机", "努力", "运势"],
            "suggestions": ["保持积极", "努力奋斗", "顺势而为"]
        })
        
    def validate_jiegua_request(self, request: JieguaRequest) -> tuple[bool, Optional[str]]:
        """
        验证解卦请求
        参数:
            request: 解卦请求
        返回:
            (是否有效, 错误信息)
        """
        # 检查排盘结果是否存在
        if not request.paipan_result:
            return False, "排盘结果不能为空"
            
        # 检查排盘数据完整性
        if not request.paipan_result.paipan_data:
            return False, "排盘数据不完整"
            
        # 检查问题类型
        valid_question_types = ["事业", "财运", "感情", "健康", "学业", "出行", "官司", "寻物", "通用"]
        if request.question_type not in valid_question_types:
            return False, f"问题类型无效，支持的类型: {', '.join(valid_question_types)}"
            
        # 检查性别
        valid_genders = ["男", "女"]
        if request.gender not in valid_genders:
            return False, f"性别无效，支持: {', '.join(valid_genders)}"
            
        # 检查知识库是否已加载
        if not self.knowledge_base.is_loaded():
            return False, "知识库未加载完成"
            
        return True, None
        
    def validate_find_object_request(self, request: FindObjectRequest) -> tuple[bool, Optional[str]]:
        """
        验证寻物请求
        参数:
            request: 寻物请求
        返回:
            (是否有效, 错误信息)
        """
        # 检查排盘结果
        if not request.paipan_result or not request.paipan_result.paipan_data:
            return False, "排盘结果不完整"
            
        # 检查物品描述
        if not request.item_description or len(request.item_description.strip()) == 0:
            return False, "物品描述不能为空"
            
        # 检查知识库
        if not self.knowledge_base.is_loaded():
            return False, "知识库未加载完成"
            
        return True, None
        
    def _save_interpretation_record(self, request: JieguaRequest, result: InterpretationResult) -> None:
        """
        保存解卦记录
        参数:
            request: 解卦请求
            result: 解卦结果
        """
        if not self.record_repository or not request.user_id:
            return
            
        # 这里可以根据需要更新已有记录或创建新记录
        # 暂时跳过具体实现
        pass
        
    def _save_find_object_record(self, request: FindObjectRequest, result: FindObjectResult) -> None:
        """
        保存寻物记录
        参数:
            request: 寻物请求
            result: 寻物结果
        """
        if not self.record_repository or not request.user_id:
            return
            
        # 这里可以根据需要更新已有记录或创建新记录
        # 暂时跳过具体实现
        pass
        
    def _get_yongshen_explanation(self, question_type: str, yongshen_list: list[str]) -> str:
        """
        获取用神解释
        参数:
            question_type: 问题类型
            yongshen_list: 用神列表
        返回:
            用神解释文本
        """
        if not yongshen_list:
            return f"针对{question_type}问题，建议以世爻为主要参考"
            
        main_yongshen = yongshen_list[0]
        explanation = f"针对{question_type}问题，主要用神为{main_yongshen}"
        
        if len(yongshen_list) > 1:
            explanation += f"，辅助用神为{', '.join(yongshen_list[1:])}"
            
        return explanation
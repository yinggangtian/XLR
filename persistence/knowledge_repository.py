"""
知识库仓储 - 从数据库加载知识库表数据
负责从PostgreSQL数据库中读取六宫、六兽、六亲、地支等核心数据
"""

from typing import List, Dict, Any, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.db_models import Gong, Shou, Qin, DiZhi


class KnowledgeRepository:
    """知识库数据仓储类"""
    
    def __init__(self, db_connection=None):
        """
        初始化知识库仓储
        参数:
            db_connection: 数据库连接对象
        """
        self.db_connection = db_connection
        
    def get_all_gong_data(self) -> List[Gong]:
        """
        获取所有六宫数据
        返回:
            六宫数据列表
        """
        # 模拟数据，实际应从数据库查询
        mock_gong_data = [
            {
                "id": 1, "name": "大安", "position": 1, "wuxing": "土",
                "meaning": "平安吉利，事情稳定", 
                "attributes": {"direction": "东北", "time": "辰戌丑未"}
            },
            {
                "id": 2, "name": "留连", "position": 2, "wuxing": "水",
                "meaning": "事情拖延，需要等待",
                "attributes": {"direction": "北", "time": "子亥"}
            },
            {
                "id": 3, "name": "速喜", "position": 3, "wuxing": "火",
                "meaning": "快速喜悦，事情顺利",
                "attributes": {"direction": "南", "time": "巳午"}
            },
            {
                "id": 4, "name": "赤口", "position": 4, "wuxing": "金",
                "meaning": "口舌是非，需要谨慎",
                "attributes": {"direction": "西", "time": "申酉"}
            },
            {
                "id": 5, "name": "小吉", "position": 5, "wuxing": "木",
                "meaning": "小有收获，渐进发展",
                "attributes": {"direction": "东", "time": "寅卯"}
            },
            {
                "id": 6, "name": "空亡", "position": 6, "wuxing": "土",
                "meaning": "虚空无实，事情落空",
                "attributes": {"direction": "中央", "time": "空"}
            }
        ]
        
        return [Gong(**data) for data in mock_gong_data]
        
    def get_all_shou_data(self) -> List[Shou]:
        """
        获取所有六兽数据
        返回:
            六兽数据列表
        """
        # 模拟数据，实际应从数据库查询
        mock_shou_data = [
            {
                "id": 1, "name": "青龙", "position": 1, "wuxing": "木",
                "characteristics": "吉神，主喜悦、文书", "meaning": "青龙主吉，利文书事业",
                "attributes": {"season": "春", "direction": "东"}
            },
            {
                "id": 2, "name": "朱雀", "position": 2, "wuxing": "火", 
                "characteristics": "主口舌、文书、信息", "meaning": "朱雀主口舌，利沟通交流",
                "attributes": {"season": "夏", "direction": "南"}
            },
            {
                "id": 3, "name": "勾陈", "position": 3, "wuxing": "土",
                "characteristics": "主牵连、拖延、纠缠", "meaning": "勾陈主拖延，事情容易纠缠",
                "attributes": {"season": "长夏", "direction": "中央"}
            },
            {
                "id": 4, "name": "螣蛇", "position": 4, "wuxing": "土",
                "characteristics": "主虚惊、怪异、变化", "meaning": "螣蛇主虚惊，易有变化",
                "attributes": {"season": "长夏", "direction": "中央"}
            },
            {
                "id": 5, "name": "白虎", "position": 5, "wuxing": "金",
                "characteristics": "凶神，主伤灾、争斗", "meaning": "白虎主凶，需防伤灾",
                "attributes": {"season": "秋", "direction": "西"}
            },
            {
                "id": 6, "name": "玄武", "position": 6, "wuxing": "水",
                "characteristics": "主暗昧、盗贼、隐藏", "meaning": "玄武主暗昧，事情不明朗",
                "attributes": {"season": "冬", "direction": "北"}
            }
        ]
        
        return [Shou(**data) for data in mock_shou_data]
        
    def get_all_qin_data(self) -> List[Qin]:
        """
        获取所有六亲数据
        返回:
            六亲数据列表  
        """
        # 模拟数据，实际应从数据库查询
        mock_qin_data = [
            {
                "id": 1, "name": "父母", "relationship": "生我者",
                "meaning": "代表长辈、文书、房屋、衣物", "usage_context": "问学业、工作、房屋时重点关注",
                "attributes": {"symbol": "印绶", "nature": "生扶"}
            },
            {
                "id": 2, "name": "兄弟", "relationship": "同我者", 
                "meaning": "代表兄弟姐妹、朋友、同事", "usage_context": "问人际关系、合作时重点关注",
                "attributes": {"symbol": "比劫", "nature": "竞争"}
            },
            {
                "id": 3, "name": "子孙", "relationship": "我生者",
                "meaning": "代表晚辈、享乐、医药、宠物", "usage_context": "问子女、健康、娱乐时重点关注", 
                "attributes": {"symbol": "食伤", "nature": "泄秀"}
            },
            {
                "id": 4, "name": "妻财", "relationship": "我克者",
                "meaning": "代表妻子、财富、女性", "usage_context": "问财运、感情时重点关注",
                "attributes": {"symbol": "财星", "nature": "我克"}
            },
            {
                "id": 5, "name": "官鬼", "relationship": "克我者",
                "meaning": "代表官府、鬼神、疾病、丈夫", "usage_context": "问事业、官司、健康时重点关注",
                "attributes": {"symbol": "官杀", "nature": "克制"}
            }
        ]
        
        return [Qin(**data) for data in mock_qin_data]
        
    def get_all_dizhi_data(self) -> List[DiZhi]:
        """
        获取所有地支数据
        返回:
            地支数据列表
        """
        # 模拟数据，实际应从数据库查询
        mock_dizhi_data = [
            {
                "id": 1, "name": "子", "order": 1, "wuxing": "水", "shichen": "23-1时",
                "meaning": "水旺之时，主智慧、流动", 
                "attributes": {"season": "冬", "direction": "正北", "animal": "鼠"}
            },
            {
                "id": 2, "name": "丑", "order": 2, "wuxing": "土", "shichen": "1-3时",
                "meaning": "土库，主收藏、积累",
                "attributes": {"season": "冬", "direction": "东北", "animal": "牛"}
            },
            {
                "id": 3, "name": "寅", "order": 3, "wuxing": "木", "shichen": "3-5时", 
                "meaning": "木旺，主生发、开始",
                "attributes": {"season": "春", "direction": "东北", "animal": "虎"}
            },
            {
                "id": 4, "name": "卯", "order": 4, "wuxing": "木", "shichen": "5-7时",
                "meaning": "木旺，主成长、发展", 
                "attributes": {"season": "春", "direction": "正东", "animal": "兔"}
            },
            {
                "id": 5, "name": "辰", "order": 5, "wuxing": "土", "shichen": "7-9时",
                "meaning": "土库，主变化、转折",
                "attributes": {"season": "春", "direction": "东南", "animal": "龙"}
            },
            {
                "id": 6, "name": "巳", "order": 6, "wuxing": "火", "shichen": "9-11时",
                "meaning": "火旺，主活跃、向上",
                "attributes": {"season": "夏", "direction": "东南", "animal": "蛇"}
            },
            {
                "id": 7, "name": "午", "order": 7, "wuxing": "火", "shichen": "11-13时",
                "meaning": "火旺，主光明、热情",
                "attributes": {"season": "夏", "direction": "正南", "animal": "马"}
            },
            {
                "id": 8, "name": "未", "order": 8, "wuxing": "土", "shichen": "13-15时",
                "meaning": "土库，主收获、结果",
                "attributes": {"season": "夏", "direction": "西南", "animal": "羊"}
            },
            {
                "id": 9, "name": "申", "order": 9, "wuxing": "金", "shichen": "15-17时",
                "meaning": "金旺，主收敛、决断",
                "attributes": {"season": "秋", "direction": "西南", "animal": "猴"}
            },
            {
                "id": 10, "name": "酉", "order": 10, "wuxing": "金", "shichen": "17-19时",
                "meaning": "金旺，主完成、收获",
                "attributes": {"season": "秋", "direction": "正西", "animal": "鸡"}
            },
            {
                "id": 11, "name": "戌", "order": 11, "wuxing": "土", "shichen": "19-21时", 
                "meaning": "土库，主守护、稳定",
                "attributes": {"season": "秋", "direction": "西北", "animal": "狗"}
            },
            {
                "id": 12, "name": "亥", "order": 12, "wuxing": "水", "shichen": "21-23时",
                "meaning": "水旺，主休息、蓄积",
                "attributes": {"season": "冬", "direction": "西北", "animal": "猪"}
            }
        ]
        
        return [DiZhi(**data) for data in mock_dizhi_data]
        
    def get_wuxing_relations(self) -> Dict[str, Any]:
        """
        获取五行关系数据
        返回:
            五行关系字典
        """
        return {
            "木": {
                "火": "相生",  # 木生火
                "土": "相克",  # 木克土
                "金": "被克",  # 金克木
                "水": "被生",  # 水生木
                "木": "比和"
            },
            "火": {
                "土": "相生",  # 火生土
                "金": "相克",  # 火克金
                "水": "被克",  # 水克火
                "木": "被生",  # 木生火
                "火": "比和"
            },
            "土": {
                "金": "相生",  # 土生金
                "水": "相克",  # 土克水
                "木": "被克",  # 木克土
                "火": "被生",  # 火生土
                "土": "比和"
            },
            "金": {
                "水": "相生",  # 金生水
                "木": "相克",  # 金克木
                "火": "被克",  # 火克金
                "土": "被生",  # 土生金
                "金": "比和"
            },
            "水": {
                "木": "相生",  # 水生木
                "火": "相克",  # 水克火
                "土": "被克",  # 土克水
                "金": "被生",  # 金生水
                "水": "比和"
            }
        }
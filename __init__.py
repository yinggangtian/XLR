"""
小六壬占卜系统 - 主模块
基于Tech_Design.md实现的Serverless Python后端架构

本系统采用模块化设计，包含以下核心模块：
- models: 数据模型层 (Pydantic模型)  
- core: 核心算法引擎 (起卦、排盘、解卦算法)
- persistence: 持久化层 (数据库和缓存操作)
- services: 业务逻辑层 (编排核心逻辑)
- handlers: API处理层 (Serverless函数入口)

使用方式：
1. 单独使用核心算法引擎
2. 通过服务层处理完整业务流程
3. 通过API处理层提供Serverless服务

主要功能：
- AR-01: 起卦算法 (报数计算落宫、时辰分析)
- AR-02: 排盘算法 (六宫六兽布局、五行关系分析)  
- AR-03: 解卦算法 (用神选择、宫位分析、综合解读)
- AR-09: 寻物专项 (方位分析、位置线索、时间预测)
"""

from .models import *
from .core import *
from .persistence import *
from .services import *
from .handlers import *

__version__ = "1.0.0"
__author__ = "小六壬占卜系统开发团队"

__all__ = [
    # 版本信息
    "__version__",
    "__author__",
]
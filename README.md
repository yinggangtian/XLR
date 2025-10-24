# 小六壬占卜系统

基于Python Serverless架构的完整小六壬占卜系统后端实现，提供起卦、解卦、寻物等占卜功能的API接口。

## 🚀 快速开始

### 验证系统功能
```bash
# 快速测试
python tests/test_runner.py quick

# 完整测试
python tests/test_runner.py full

# 查看演示
python tests/test_runner.py demo
```

**期望输出**:
```
🚀 快速测试模式
✅ 起卦API - 耗时: 0.123秒
✅ 解卦API - 耗时: 0.089秒
✅ 寻物API - 耗时: 0.076秒
✅ 错误处理 - 耗时: 0.045秒

📊 测试总结: 4/4 通过 (100.0%)
🎉 所有测试通过! API运行正常 ✨
📄 测试报告已生成: TEST_REPORT.md
```

## 📦 系统架构

```
XLR/
├── models/          # 数据模型层 (Pydantic)
├── core/            # 核心算法引擎
├── persistence/     # 持久化层 (数据库/缓存)
├── services/        # 业务逻辑层
├── handlers/        # API处理层 (Serverless函数)
├── tests/           # 测试脚本
│   └── test_runner.py    # 统一测试运行器
├── config.py        # 配置文件
└── requirements.txt # 依赖库
```

## 🎯 核心功能

| 功能 | API端点 | 说明 |
|------|---------|------|
| **起卦** | `qigua_handler` | 根据报数(1-6)和时间生成六宫排盘 |
| **解卦** | `jiegua_handler` | 根据问题类型进行综合解读分析 |
| **寻物** | `find_object_handler` | 专门的失物寻找方位和时间分析 |
| **历史** | `history_handler` | 获取用户占卜历史记录 |

### 支持的问题类型
✅ 事业 ✅ 财运 ✅ 感情 ✅ 健康 ✅ 学业 ✅ 出行 ✅ 官司 ✅ 寻物 ✅ 通用

## 🔧 API使用示例

### 起卦API
```python
import json
from datetime import datetime
from handlers.qigua_handler import qigua_handler

request_body = {
    "number1": 3,                          # 第一个报数(1-6)
    "number2": 5,                          # 第二个报数(1-6)  
    "qigua_time": datetime.now().isoformat(), # 起卦时间
    "question_type": "事业",                # 问题类型
    "gender": "男"                         # 性别
}

event = {"body": json.dumps(request_body)}
response = qigua_handler(event, None)

# 响应格式
{
    "statusCode": 200,
    "body": {
        "success": true,
        "data": {
            "paipan_result": {
                "paipan_data": {
                    "liugong": {...},    # 六宫排盘
                    "liushou": {...}     # 六兽配置
                }
            }
        }
    }
}
```

### 解卦API
```python
from handlers.jiegua_handler import jiegua_handler

request_body = {
    "paipan_result": paipan_result,  # 从起卦API获得
    "question_type": "事业",
    "gender": "男"
}

response = jiegua_handler({"body": json.dumps(request_body)}, None)
```

### 寻物API
```python
from handlers.find_object_handler import find_object_handler

request_body = {
    "paipan_result": paipan_result,  # 从起卦API获得
    "item_description": "丢失的钥匙"
}

response = find_object_handler({"body": json.dumps(request_body)}, None)
```

## 🏗️ 架构特点

### 模块化设计
- **models**: 数据模型和验证 (Pydantic)
- **core**: 核心算法引擎 (独立、可测试)
- **persistence**: 数据访问层 (Repository模式)
- **services**: 业务逻辑层 (依赖注入)
- **handlers**: API处理层 (Serverless函数)

### 核心算法
- 🎯 **起卦算法**: 报数计算落宫位置
- 📊 **排盘算法**: 六宫六兽完整排盘
- 🔮 **解卦算法**: 用神选择和宫位分析
- 🧭 **寻物算法**: 方位分析和时间预测

### 知识库数据
- 📚 **六宫**: 大安、留连、速喜、赤口、小吉、空亡
- 🐲 **六兽**: 青龙、朱雀、勾陈、螣蛇、白虎、玄武
- 👥 **六亲**: 父母、兄弟、子孙、妻财、官鬼
- 🕐 **地支**: 12地支完整时辰对应
- 🌟 **五行**: 完整的五行生克制化关系

## 🚀 部署配置

### Serverless平台支持
- ✅ AWS Lambda + API Gateway
- ✅ Google Cloud Functions
- ✅ Azure Functions
- ✅ 其他支持Python的Serverless平台

### 环境要求
- **Python**: 3.8+
- **内存**: 512MB+
- **超时**: 30秒+

### 生产环境配置
```python
# config.py 中的主要配置
DATABASE_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "xiaoliuren"),
    # ...
}

REDIS_CONFIG = {
    "host": os.getenv("REDIS_HOST", "localhost"),
    "port": int(os.getenv("REDIS_PORT", "6379")),
    # ...
}
```

## 📋 开发指南

### 运行测试
```bash
# 测试所有功能
python tests/test_runner.py full

# 快速验证
python tests/test_runner.py quick

# 查看演示
python tests/test_runner.py demo

# 生成测试报告
python tests/test_runner.py report
```

### 添加新功能
1. **新问题类型**: 修改 `core/jiegua_engine.py` 中的 `select_yongshen` 方法
2. **新解卦逻辑**: 扩展 `generate_interpretation` 方法
3. **新API端点**: 在 `handlers/` 目录添加新的处理器

### 性能基准
- **响应时间**: < 1秒 (包含知识库加载)
- **内存使用**: < 100MB
- **并发支持**: 10+ req/s
- **知识库加载**: 一次性加载，后续查询毫秒级

## 📞 常见问题

**Q: 如何验证系统是否正常？**
A: 运行 `python tests/test_runner.py quick` 进行快速验证

**Q: 模块导入失败怎么办？**
A: 确保在项目根目录运行：`cd /Users/dev/Research/xuanxue/XLR`

**Q: 想要添加新的问题类型？**
A: 修改 `core/jiegua_engine.py` 中的 `select_yongshen` 方法

**Q: 如何部署到生产环境？**
A: 配置真实数据库和缓存，设置环境变量，打包为Serverless函数

## 📄 相关文档

- `TEST_REPORT.md` - 最新测试报告（自动生成）
- `Tech_Design.md` - 技术设计文档
- `config.py` - 系统配置说明
- `requirements.txt` - 依赖库列表

---

**版本**: 1.0.0  
**最后更新**: {datetime.now().strftime('%Y-%m-%d')}  
**状态**: ✅ 生产就绪
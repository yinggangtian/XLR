# 小六壬占卜系统 - 后端技术文档 (Python Serverless 架构)

本文档基于《小六壬占卜系统需求设计文档 v2.0》，设计一个采用 Python 语言、遵循 OOP 原则、实现模块化与解耦的 Serverless 后端架构。

-----

## 1\. 架构概述 (Architecture Overview)

本系统将采用 Serverless 架构（例如 AWS Lambda + API Gateway，或 Google Cloud Functions + API Gateway），以实现高可用性、自动扩展和按需付费。

  * **API Gateway**: 作为 API 的统一入口，负责路由、认证和请求限流。它将 HTTP 请求（如 `POST /api/qigua`）转发到对应的后端 Serverless Function。
  * **Serverless Functions (e.g., AWS Lambda)**: 系统的核心业务逻辑将部署为一系列独立的、无状态的 Python 函数。每个 API 端点对应一个函数。
  * **数据库 (Database)**:
      * **RDS (PostgreSQL/MySQL)**: 用于存储持久化数据，如用户信息 (`users`)、占卜记录 (`divination_records`)。（基于需求文档 6.1 节）
      * **ElastiCache (Redis)**: 用于缓存核心知识库（六宫、六兽、地支等）数据，极大提高排盘和解卦接口的性能。
  * **Lambda Layers**: 为实现代码复用和解耦，核心的算法引擎、服务和模型将被打包为 Lambda Layers，供所有函数共享。

*(这是一个架构示意图的文字描述：API Gateway 接收来自客户端的请求，并将请求路由到三个不同的 Lambda 函数：Qigua\_Handler, Jiegua\_Handler, 和 FindObject\_Handler。这些函数共享一个包含核心逻辑的 Lambda Layer。函数通过 RDS 读写用户数据和占卜记录，并通过 ElastiCache (Redis) 读写缓存的知识库。)*

-----

## 2\. 模块化设计 (Modular Design)

为了实现 OOP、高内聚和低耦合，后端代码将分为以下几个核心模块（将打包在 Lambda Layer 中共享）：

  * **`handlers/` (API 入口层)**:

      * **职责**: Serverless 函数的入口点。负责解析 API Gateway 传入的 `event` 和 `context`，验证输入参数，调用 `services` 层，并格式化 HTTP 响应。
      * **特性**: 这一层*不*包含任何业务逻辑，只做请求的“转发”和“翻译”。

  * **`services/` (业务逻辑层)**:

      * **职责**: 编排核心逻辑。它连接 `core` 引擎和 `persistence` 层，处理完整的业务用例（Use Case）。例如，`DivinationService` 会调用 `PaipanEngine` 计算，然后调用 `RecordRepository` 存储结果。
      * **特性**: 依赖注入（Dependency Injection）的核心层。

  * **`core/` (核心算法引擎)**:

      * **职责**: 实现小六壬的纯粹算法逻辑，包括起卦、排盘和解卦。
      * **特性**: 完全独立，不依赖任何数据库、缓存或网络请求。它只接受 Python 对象（如数字、时间）并返回计算结果。这是系统中最核心、最易于测试的部分。

  * **`persistence/` (持久化层)**:

      * **职责**: 抽象所有的数据 I/O 操作（数据库和缓存）。
      * **特性**: 使用“仓储模式”（Repository Pattern），将数据访问逻辑（如 SQL 查询、Redis 命令）与业务逻辑分离。

  * **`models/` (数据模型层)**:

      * **职责**: 定义系统中使用的数据结构，强烈推荐使用 `Pydantic` 进行数据验证。
      * **特性**: 分为两类：
        1.  **DTOs (Data Transfer Objects)**: API 的输入和输出模型（如 `QiguaRequest`）。
        2.  **DB Models**: 数据库表的对象关系映射（ORM）模型（如 `DivinationRecord`）。

-----

## 3\. 核心类定义 (Core Class Definitions)

以下是实现 OOP 和模块化设计的核心类（省略具体实现）：

### 3.1 `core` 模块 (核心算法引擎)

  * `class KnowledgeBase:`
      * **职责**: 一个数据容器，用于承载从持久化层加载的全部知识库数据（六宫、六兽、六亲、地支、五行关系）。
  * `class PaipanEngine:`
      * **职责**: 负责起卦 (AR-01) 和排盘 (AR-02) 的核心计算。
      * `def __init__(self, kb: KnowledgeBase):` (依赖知识库)
      * `def calculate_luogong(self, num1: int, num2: int) -> dict:` (实现 AR-01-03 算法)
      * `def get_shichen_info(self, dt: datetime) -> dict:` (实现 AR-01-02 算法)
      * `def generate_paipan(self, qigua_info: models.QiguaInfo) -> models.PaipanResult:` (实现 AR-02-01, AR-02-03 逻辑，生成完整的排盘)
  * `class JieguaEngine:`
      * **职责**: 负责解卦 (AR-03) 和专项分析 (AR-09)。
      * `def __init__(self, kb: KnowledgeBase):` (依赖知识库)
      * `def select_yongshen(self, question_type: str, gender: str) -> list[str]:` (实现 AR-03-02 逻辑)
      * `def analyze_gong(self, paipan: models.PaipanResult, yongshen: str) -> dict:` (实现 AR-03-03 逻辑)
      * `def generate_interpretation(self, paipan: models.PaipanResult, question_type: str, gender: str) -> models.InterpretationResult:` (实现 AR-03-07 综合解读)
      * `def analyze_find_object(self, paipan: models.PaipanResult, item_desc: str) -> models.FindObjectResult:` (实现 AR-09 专项功能)

### 3.2 `persistence` 模块 (持久化层)

  * `class KnowledgeRepository:`
      * **职责**: 从数据库（PostgreSQL）加载知识库表（`liu_gong`, `liu_shou`, `liu_qin`, `di_zhi`）。
      * `def get_all_gong_data(self) -> list[models.Gong]:`
      * `def get_all_shou_data(self) -> list[models.Shou]:`
      * `...` (其他知识库表)
  * `class RecordRepository:`
      * **职责**: 读写 `divination_records` 和 `users` 表。
      * `def save_divination_record(self, user_id: int, record: models.DivinationRecord):`
      * `def get_records_by_user(self, user_id: int) -> list[models.DivinationRecord]:`
  * `class CacheService:`
      * **职责**: 读写 Redis 缓存。
      * `def get_knowledge_base(self) -> KnowledgeBase | None:` (尝试从缓存获取知识库)
      * `def set_knowledge_base(self, kb: KnowledgeBase, ttl: int):` (将知识库写入缓存)

### 3.3 `services` 模块 (业务逻辑层)

  * `class KnowledgeService:`
      * **职责**: 编排知识库的加载。它首先检查 `CacheService`，如果缓存未命中，则调用 `KnowledgeRepository` 从数据库加载，然后存入缓存。
      * `def __init__(self, repo: KnowledgeRepository, cache: CacheService):`
      * `def get_kb(self) -> KnowledgeBase:`
  * `class DivinationService:`
      * **职责**: 处理起卦和排盘的完整业务流程。
      * `def __init__(self, engine: PaipanEngine, record_repo: RecordRepository, kb: KnowledgeBase):`
      * `def process_qigua(self, user_id: int, req: models.QiguaRequest) -> models.PaipanResult:` (调用 `PaipanEngine` 计算，然后调用 `RecordRepository` 保存结果)
  * `class InterpretationService:`
      * **职责**: 处理解卦的完整业务流程。
      * `def __init__(self, engine: JieguaEngine, kb: KnowledgeBase):`
      * `def get_general_interpretation(self, paipan: models.PaipanResult, question_type: str, gender: str) -> models.InterpretationResult:`
      * `def get_find_object_interpretation(self, paipan: models.PaipanResult, item_desc: str) -> models.FindObjectResult:`

### 3.4 `models` 模块 (数据模型 - Pydantic)

  * `class QiguaRequest(BaseModel):` (7.1 节请求)
  * `class JieguaRequest(BaseModel):` (7.2 节请求)
  * `class FindObjectRequest(BaseModel):` (7.3 节请求)
  * `class PaipanResult(BaseModel):` (AR-02-04 数据结构)
  * `class InterpretationResult(BaseModel):` (7.2 节响应)
  * `class FindObjectResult(BaseModel):` (7.3 节响应)

-----

## 4\. API 与函数端点 (API & Function Endpoints)

API Gateway 的路由将映射到 `handlers/` 模块中的特定函数：

| API (需求文档) | HTTP 方法 | Serverless Function (Handler) | 职责 |
| :--- | :--- | :--- | :--- |
| `/api/qigua` | `POST` | `qigua_handler` | 接收报数和时间，调用 `DivinationService`，返回完整排盘结果。 |
| `/api/jiegua` | `POST` | `jiegua_handler` | 接收排盘、问题类型，调用 `InterpretationService`，返回综合解卦。 |
| `/api/find-object`| `POST` | `find_object_handler` | 接收排盘、物品描述，调用 `InterpretationService`，返回寻物专项分析。 |
| `/api/history` | `GET` | `history_handler` | (用于 IR-05) 获取用户占卜历史。 |

-----

## 5\. 数据流示例 (Data Flow Example)

以“起卦接口” (`POST /api/qigua`) 为例，展示解耦的数据流：

1.  **API Gateway** 接收到 `POST /api/qigua` 请求，将其路由到 `qigua_handler` Lambda 函数。
2.  **`handlers.qigua_handler`**：
      * 解析 `event` body，并使用 `models.QiguaRequest` Pydantic 模型验证输入数据。
      * (DI) 初始化 `KnowledgeService` 并调用 `get_kb()` 获取知识库实例（优先从 Redis）。
      * (DI) 初始化 `RecordRepository` (数据库连接)。
      * (DI) 初始化 `PaipanEngine` (传入 `kb`)。
      * (DI) 初始化 `DivinationService` (传入 `engine` 和 `repo`)。
3.  `qigua_handler` 调用 `DivinationService.process_qigua(...)`。
4.  **`services.DivinationService`**：
      * 调用 `PaipanEngine.calculate_luogong()` 和 `get_shichen_info()`。
      * 调用 `PaipanEngine.generate_paipan()`，获得 `PaipanResult` 对象。
      * 调用 `RecordRepository.save_divination_record()` 将 `PaipanResult` 存入 RDS 数据库。
      * 返回 `PaipanResult` 对象。
5.  **`handlers.qigua_handler`** 接收到 `PaipanResult`，将其序列化为 JSON，并构建 HTTP 200 响应返回给 API Gateway。

-----

## 6\. 部署与依赖 (Deployment & Dependencies)

  * **部署工具**: 使用 AWS SAM (Serverless Application Model) 或 Serverless Framework 来定义和部署 Functions, API Gateway 和 Lambda Layers。
  * **Lambda Layers**: `core`, `services`, `persistence`, `models` 模块将被打包成一个共享的 Layer，以减少每个函数的体积并实现复用。
  * **Python 关键依赖**:
      * `pydantic`: 用于数据模型定义和验证。
      * `sqlalchemy`: (或 `psycopg2`) 用于连接 RDS (PostgreSQL)。
      * `redis`: 用于连接 ElastiCache。
      * `aws-lambda-powertools-py`: (推荐) 用于结构化日志、跟踪和指标。
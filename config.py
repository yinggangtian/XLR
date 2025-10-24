"""
配置文件 - 小六壬占卜系统
包含数据库连接、缓存配置、系统参数等
"""

import os
from typing import Dict, Any


class Config:
    """系统配置类"""
    
    # 数据库配置
    DATABASE_CONFIG = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
        "database": os.getenv("DB_NAME", "xiaoliuren"),
        "username": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
        "pool_size": int(os.getenv("DB_POOL_SIZE", "10")),
        "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "20"))
    }
    
    # Redis缓存配置
    REDIS_CONFIG = {
        "host": os.getenv("REDIS_HOST", "localhost"),
        "port": int(os.getenv("REDIS_PORT", "6379")),
        "db": int(os.getenv("REDIS_DB", "0")),
        "password": os.getenv("REDIS_PASSWORD", None),
        "decode_responses": True,
        "socket_connect_timeout": 5,
        "socket_timeout": 5
    }
    
    # 缓存TTL设置（秒）
    CACHE_TTL = {
        "knowledge_base": int(os.getenv("KB_CACHE_TTL", 3600)),      # 知识库1小时
        "user_session": int(os.getenv("USER_CACHE_TTL", 1800)),     # 用户会话30分钟
        "api_response": int(os.getenv("API_CACHE_TTL", 300))        # API响应5分钟
    }
    
    # 系统参数
    SYSTEM_CONFIG = {
        "max_records_per_user": int(os.getenv("MAX_RECORDS", 1000)),  # 用户最大记录数
        "api_rate_limit": int(os.getenv("API_RATE_LIMIT", 100)),      # API速率限制
        "default_page_size": int(os.getenv("DEFAULT_PAGE_SIZE", 10)), # 默认分页大小
        "max_page_size": int(os.getenv("MAX_PAGE_SIZE", 100)),        # 最大分页大小
        "enable_cache": os.getenv("ENABLE_CACHE", "true").lower() == "true",
        "enable_logging": os.getenv("ENABLE_LOGGING", "true").lower() == "true"
    }
    
    # 日志配置
    LOGGING_CONFIG = {
        "level": os.getenv("LOG_LEVEL", "INFO"),
        "format": os.getenv("LOG_FORMAT", "json"),  # json or text
        "file": os.getenv("LOG_FILE", None),
        "max_file_size": os.getenv("LOG_MAX_SIZE", "10MB"),
        "backup_count": int(os.getenv("LOG_BACKUP_COUNT", 5))
    }
    
    # AWS配置（Serverless部署）
    AWS_CONFIG = {
        "region": os.getenv("AWS_REGION", "us-east-1"),
        "lambda_timeout": int(os.getenv("LAMBDA_TIMEOUT", 30)),
        "lambda_memory": int(os.getenv("LAMBDA_MEMORY", 512))
    }
    
    # 业务配置
    BUSINESS_CONFIG = {
        "valid_numbers": [1, 2, 3, 4, 5, 6],  # 有效报数范围
        "valid_question_types": [
            "事业", "财运", "感情", "健康", "学业", 
            "出行", "官司", "寻物", "通用"
        ],
        "valid_genders": ["男", "女"],
        "default_question_type": "通用",
        "max_item_description_length": 200,  # 寻物描述最大长度
        "interpretation_cache_hours": 24     # 解卦结果缓存时间
    }
    
    @classmethod
    def get_database_url(cls) -> str:
        """获取数据库连接URL"""
        db_config = cls.DATABASE_CONFIG
        return f"postgresql://{db_config['username']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
    
    @classmethod
    def get_redis_url(cls) -> str:
        """获取Redis连接URL"""
        redis_config = cls.REDIS_CONFIG
        password_part = f":{redis_config['password']}@" if redis_config['password'] else ""
        return f"redis://{password_part}{redis_config['host']}:{redis_config['port']}/{redis_config['db']}"
    
    @classmethod
    def is_development(cls) -> bool:
        """判断是否为开发环境"""
        return os.getenv("ENVIRONMENT", "development").lower() == "development"
    
    @classmethod
    def is_production(cls) -> bool:
        """判断是否为生产环境"""
        return os.getenv("ENVIRONMENT", "development").lower() == "production"


# 开发环境配置
class DevelopmentConfig(Config):
    """开发环境配置"""
    
    # 覆盖基类配置
    SYSTEM_CONFIG = {
        **Config.SYSTEM_CONFIG,
        "enable_cache": False,  # 开发环境禁用缓存
        "api_rate_limit": 1000  # 开发环境更高的速率限制
    }
    
    LOGGING_CONFIG = {
        **Config.LOGGING_CONFIG,
        "level": "DEBUG"
    }


# 生产环境配置
class ProductionConfig(Config):
    """生产环境配置"""
    
    LOGGING_CONFIG = {
        **Config.LOGGING_CONFIG,
        "level": "WARNING"  # 生产环境减少日志输出
    }


# 测试环境配置
class TestConfig(Config):
    """测试环境配置"""
    
    DATABASE_CONFIG = {
        **Config.DATABASE_CONFIG,
        "database": "test_xiaoliuren"
    }
    
    SYSTEM_CONFIG = {
        **Config.SYSTEM_CONFIG,
        "enable_cache": False,
        "enable_logging": False
    }


def get_config() -> Config:
    """
    根据环境变量获取对应的配置
    返回:
        配置对象
    """
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    if env == "production":
        return ProductionConfig()
    elif env == "test":
        return TestConfig()
    else:
        return DevelopmentConfig()


# 全局配置实例
config = get_config()
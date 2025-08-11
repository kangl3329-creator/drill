# app/core/config.py
import os
from pydantic_settings import BaseSettings
from pathlib import Path
from dotenv import load_dotenv
from app.utils.custom_log import logger

# 1. 确定环境和 .env 文件路径
#    - 默认环境为 'dev'
#    - 根据环境 (APP_ENV) 自动选择加载 .env.dev 或 .env.prod
APP_ENV = os.getenv("APP_ENV", "dev")
logger.info(f"当前加载配置环境: {APP_ENV} ")
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
dotenv_path = ROOT_DIR / f".env.{APP_ENV}"

# 2. 使用 python-dotenv 加载环境变量
#    - 如果对应的 .env 文件存在，则加载它。
#    - override=True 确保 .env 文件中的变量会覆盖系统环境变量，便于开发。
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path, override=True)


# 3. 定义 Pydantic Settings 类
class Settings(BaseSettings):
    """
    应用配置类，自动从环境变量或 .env 文件中读取配置。
    """
    # 环境标识
    ENVIRONMENT: str = "dev"

    # 应用基础信息
    PROJECT_NAME: str
    API_V1_STR: str = "/api/v1"

    # 安全与认证
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # 外部服务连接
    DATABASE_URL: str
    RABBITMQ_URL: str

    # 新增的配置项
    SCORING_API_URL: str

    class Config:
        # Pydantic-settings 会自动从 os.environ 中读取所有配置。
        # 由于我们已经使用 load_dotenv 手动加载，这里不需要额外配置。
        case_sensitive = True  # 环境变量名大小写敏感
        extra = 'ignore'  # 忽略 .env 文件中多余的变量


# 4. 创建全局配置实例
#    - 在应用启动时创建，如果缺少必要的环境变量，会直接报错并启动失败。
try:
    settings = Settings()
except Exception as e:
    print(f"FATAL: Could not load application settings. Error: {e}")
    # 在实际应用中，这里应该有更健壮的错误处理或直接让应用退出
    raise
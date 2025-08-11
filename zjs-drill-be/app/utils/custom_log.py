# app/utils/custom_log.py (使用 loguru 的高级版本)

import os
import sys
from loguru import logger

# --- 1. 定义日志文件存放的目录 ---
# os.path.dirname(__file__) 获取当前文件(custom_log.py)的目录: /.../app/utils
# os.path.dirname(...) 再次调用，获取上一级目录: /.../app
# os.path.dirname(...) 第三次调用，获取再上一级目录，即项目根目录: /.../
# 如果您的项目结构是 /project/app/utils/custom_log.py, 这种方式很可靠
# 如果项目结构不同，请相应调整
project_root_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
log_path = os.path.join(project_root_path, "logs")

# 如果 logs 目录不存在，则创建
if not os.path.exists(log_path):
    os.makedirs(log_path)

# --- 2. 移除 loguru 的默认处理器，以便我们完全自定义 ---
logger.remove()

# --- 3. 添加控制台输出 ---
# 这个处理器会捕捉所有级别的日志，并以带颜色的格式输出到控制台
# 非常适合在开发环境中使用
logger.add(
    sys.stdout,
    level="DEBUG",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    colorize=True,
    backtrace=True,  # 发生异常时，显示完整的堆栈跟踪
    diagnose=True,   # 提供更详细的异常诊断信息
)

# --- 4. 添加分级别的、自动轮转的文件输出 ---

# INFO 级别日志
# 记录所有 INFO 及以上级别的日志 (INFO, SUCCESS, WARNING, ERROR, CRITICAL)
logger.add(
    os.path.join(log_path, "info.log"),
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation="10 MB",  # 当文件超过 10 MB 时，自动轮转
    retention="7 days", # 最多保留 7 天的日志文件
    encoding="utf-8",
    enqueue=True,      # 异步写入，防止I/O阻塞
    backtrace=False,   # 在文件中通常不需要完整的堆栈跟踪
    diagnose=False,
)

# WARNING 级别日志
# 只记录 WARNING 级别的日志
logger.add(
    os.path.join(log_path, "warning.log"),
    level="WARNING",
    filter=lambda record: record["level"].name == "WARNING", # 使用 filter 精确匹配级别
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation="5 MB",
    retention="30 days",
    encoding="utf-8",
    enqueue=True,
)

# ERROR 级别日志
# 只记录 ERROR 及以上级别的日志 (ERROR, CRITICAL)
logger.add(
    os.path.join(log_path, "error.log"),
    level="ERROR",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation="5 MB",
    retention="30 days",
    encoding="utf-8",
    enqueue=True,
    backtrace=True,  # 对于错误日志，记录堆栈跟踪非常重要
    diagnose=True,
)

# --- 5. 导出 logger ---
# 在其他文件中，只需要 `from app.utils.custom_log import logger` 即可使用
# 例如: logger.info("这是一条信息"), logger.error("发生了一个错误")
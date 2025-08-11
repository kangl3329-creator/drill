# app/main.py
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from fastapi.responses import JSONResponse

from app.api.v1.api import api_router
from app.core.config import settings
from app.services.rabbitmq_service import rabbitmq_service
from app.utils.custom_log import logger
import uvicorn
from app.middleware.logging_middleware import LoggingMiddleware # <-- 1. 导入中间件
from pyfiglet import Figlet  # 需安装 pyfiglet
from app.services.drill_service import start_background_tasks, stop_background_tasks
from fastapi.openapi.docs import get_swagger_ui_html

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 应用启动时
    start_background_tasks()
    yield
    # 应用关闭时
    stop_background_tasks()

CSS_URL = "https://fastly.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"
JS_URL = "https://fastly.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    debug=True
)

@app.middleware("http")
async def exception_logging_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception as e:
        logger.exception(f"Unhandled exception for {request.method} {request.url.path}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal Server Error"},
        )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# 包含V1版本的路由
app.include_router(api_router, prefix=settings.API_V1_STR)
# 3. 创建一个自定义的 /docs 路由，并传入所有新的 URL
@app.get("/doc", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        title=settings.PROJECT_NAME,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        swagger_js_url=JS_URL,
        swagger_css_url=CSS_URL,
    )
@app.get("/", tags=["Root"])
def read_root():
    return {"message": "你好，欢迎来的中经社舆情服务平台！"}

# 自定义 Banner 生成函数
def custom_banner():
    banner = Figlet(font="small").renderText("ZJS DRILL SERVER")
    return f"\n\033[1;36m{banner}\033[0m"  # 添加 ANSI 颜色代码

if __name__ == '__main__':
    print(custom_banner())  # 在启动前打印 Banner
    uvicorn.run(app, host='0.0.0.0', port=8012)
    # uvicorn.run('main:app', host='0.0.0.0', port=8012, reload=True)
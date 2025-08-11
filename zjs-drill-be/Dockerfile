# Dockerfile

# 1. 使用官方的 Python 基础镜像
# 使用 slim-buster 版本，它更小、更安全
FROM python:3.11-slim-buster

# 2. 设置工作目录
# 之后的所有命令都会在这个目录下执行
WORKDIR /app

# 3. 设置环境变量
# 防止 Python 写入 .pyc 文件
ENV PYTHONDONTWRITEBYTECODE 1
# 确保 Python 输出是无缓冲的，便于日志收集
ENV PYTHONUNBUFFERED 1

# 4. 安装系统依赖 (如果需要)
# 例如，如果你的应用需要处理图片，可能需要安装 libjpeg
# RUN apt-get update && apt-get install -y libjpeg-dev

# 5. 复制并安装 Python 依赖
# 先复制 requirements.txt 文件，利用Docker的层缓存机制。
# 只有当 requirements.txt 变化时，才会重新执行 pip install
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# 6. 复制应用代码到容器中
COPY ./app /app/app

# 7. 暴露端口
# 告诉Docker容器在运行时监听哪个端口。Gunicorn将在这个端口上运行。
EXPOSE 8000

# 8. 定义启动命令
# 使用 Gunicorn 启动应用。
# --workers: 工作进程数。一个常见的建议是 (2 * CPU核心数) + 1。
# --worker-class: 使用 uvicorn 的工作类来处理 ASGI 请求。
# --bind: 监听的地址和端口。0.0.0.0 表示监听所有网络接口。
# app.main:app: 指向你的 FastAPI 应用实例。
# 生产环境的默认启动命令
CMD ["gunicorn", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000", "app.main:app"]
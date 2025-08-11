
## 1. 项目简介

这是一个基于 **FastAPI** 构建的、生产级别的、高性能Web后端项目模板。它采用现代化的技术栈和分层架构，旨在提供一个可扩展、可维护、易于部署的坚实基础。项目内置了用户认证、角色管理、日志系统、多环境配置、异步任务处理等常用功能，让您可以专注于核心业务逻辑的开发。

### 主要特性

- **现代Web框架**: 使用 **FastAPI**，具备高性能、异步支持和自动API文档生成能力。
- **分层架构**: 严格遵循 `API` -> `Service` -> `CRUD` -> `Model` 的分层设计，实现高度解耦和可维护性。
- **多环境配置**: 通过 `.env` 文件无缝支持开发 (`dev`) 和生产 (`prod`) 环境，配置清晰隔离。
- **容器化部署**: 提供完整的 `Dockerfile` 和 `Docker Compose` 配置，支持一键部署开发和生产环境。
- **生产级部署方案**: 内置基于 **Nginx + Gunicorn + Uvicorn** 的高性能部署策略。
- **认证与授权**: 基于 **JWT** 和 `OAuth2PasswordBearer` 实现安全的用户认证。
- **数据库集成**: 使用 **SQLModel** (结合了SQLAlchemy和Pydantic) 作为ORM，与MySQL等关系型数据库无缝集成。
- **异步消息队列**: 集成 **RabbitMQ** (通过pika)，用于处理耗时任务、服务间解耦和削峰填谷。
- **WebSocket支持**: 内置WebSocket连接管理，支持实时双向通信。
- **专业级日志系统**: 使用 **Loguru**，实现日志分级、文件轮转、异步写入和异常堆栈捕获。

## 2. 架构设计

本项目采用经典的 **分层架构（Layered Architecture）**，以实现关注点分离（Separation of Concerns）和高内聚低耦合的目标。

```
+--------------------------------+
|           API Layer            |  (endpoints, Pydantic schemas, dependencies)
| (HTTP/WebSocket请求处理与校验)  |  <-- 接收外部请求
+--------------------------------+
               |
               v
+--------------------------------+
|         Service Layer          |  (business logic, orchestrates CRUD)
| (核心业务逻辑，服务编排)        |  <-- 实现复杂的业务流程
+--------------------------------+
               |
               v
+--------------------------------+
|           CRUD Layer           |  (Create, Read, Update, Delete operations)
| (数据访问层，封装SQL操作)       |  <-- 与数据库直接交互
+--------------------------------+
               |
               v
+--------------------------------+
|      Model & DB Layer          |  (SQLModel ORM models, database session)
| (ORM模型定义，数据库会话管理)   |  <-- 定义数据结构
+--------------------------------+
```

### 组件交互流程

1.  **Nginx**: 作为反向代理和网关，接收所有外部HTTP/S请求，处理SSL终止，并将请求转发给Gunicorn。
2.  **Gunicorn**: 作为应用服务器，管理多个Uvicorn工作进程，实现多进程并发。
3.  **Uvicorn Worker**: 在Gunicorn的管理下，作为ASGI服务器运行FastAPI应用。
4.  **FastAPI (API Layer)**:
    - 接收到请求后，通过依赖注入（`Depends`）获取数据库会话等资源。
    - 使用Pydantic `schemas`对请求体进行校验和反序列化。
    - 调用 **Service Layer** 的相应方法处理业务。
5.  **Service Layer**:
    - 执行核心业务逻辑。
    - 调用 **CRUD Layer** 的方法来操作数据。
    - 可能与外部服务（如RabbitMQ）进行交互。
6.  **CRUD Layer**:
    - 接收Service层的指令，执行具体的数据库操作（增删改查）。
    - 使用**SQLModel**模型对象与数据库进行交互。
7.  **响应流程**: 结果沿调用链反向返回，最终在API层被序列化为JSON，由FastAPI返回给客户端。

## 3. 技术栈

| 类别             | 技术/库                                       | 作用                                       |
|----------------|---------------------------------------------|--------------------------------------------|
| **Web框架**      | `FastAPI`                                   | 高性能ASGI框架，自动API文档                      |
| **应用服务器**   | `Gunicorn` + `Uvicorn`                        | 生产环境部署，管理工作进程                      |
| **反向代理**     | `Nginx`                                     | 负载均衡，SSL终止，静态文件服务                 |
| **数据库ORM**    | `SQLModel` / `SQLAlchemy`                     | 数据模型定义，与数据库交互                       |
| **数据校验**     | `Pydantic`                                  | 数据验证、序列化和设置管理                      |
| **数据库驱动**   | `mysql-connector-python`                    | 连接MySQL数据库                            |
| **认证**         | `python-jose[cryptography]`, `passlib[bcrypt]` | JWT令牌生成与验证，密码哈希                     |
| **消息队列**     | `pika`                                      | 与RabbitMQ通信的客户端库                      |
| **日志**         | `Loguru`                                    | 功能强大的分级日志系统                         |
| **容器化**       | `Docker`, `Docker Compose`                    | 环境隔离，一键部署                           |
| **配置管理**     | `python-dotenv`                             | 从`.env`文件加载环境变量                      |

## 4. 目录结构详解

```
.
├── app/                      # 应用核心代码目录
│   ├── api/                  # API层：路由和依赖项
│   │   ├── deps.py           # 依赖注入函数 (如: get_current_user)
│   │   └── v1/               # API v1版本
│   │       ├── api.py        # v1主路由，聚合所有端点
│   │       └── endpoints/    # 各个资源的具体API端点
│   ├── core/                 # 核心配置与安全
│   │   ├── config.py         # Pydantic配置模型，加载环境变量
│   │   └── security.py       # JWT和密码处理逻辑
│   ├── crud/                 # 数据访问层：封装数据库操作
│   │   ├── __init__.py       # 导出所有CRUD实例
│   │   ├── base.py           # 基础CRUD类，提供通用方法
│   │   └── crud_*.py         # 针对每个模型的具体CRUD实现
│   ├── db/                   # 数据库连接管理
│   │   └── session.py        # 创建数据库引擎和SessionLocal
│   ├── models/               # 数据模型层：SQLModel ORM模型
│   │   └── models.py         # 定义所有与数据库表映射的模型
│   ├── schemas/              # 数据结构层：Pydantic模型
│   │   └── *.py              # 定义API输入输出的数据模型(DTO)
│   ├── services/             # 服务层：核心业务逻辑
│   │   ├── rabbitmq_service.py # RabbitMQ服务封装
│   │   └── ws_manager.py     # WebSocket连接管理器
│   ├── utils/                # 工具类
│   │   └── custom_log.py     # Loguru日志系统配置
│   └── main.py               # FastAPI应用主入口，注册中间件和路由
│
├── logs/                     # 日志文件存储目录 (自动创建)
├── nginx/                    # Nginx配置目录
│   └── nginx.conf            # Nginx配置文件
│
├── .env.dev                  # 开发环境配置文件
├── .env.prod                 # 生产环境配置文件
├── .gitignore                # Git忽略配置
├── Dockerfile                # 应用的Docker镜像构建文件
├── docker-compose.yml        # Docker Compose基础服务编排文件
├── docker-compose.override.yml # Docker Compose开发环境覆盖文件
├── requirements.txt          # Python依赖包列表
├── run_dev.bat               # Windows开发启动脚本
├── run_dev.sh                # Linux/macOS开发启动脚本
├── start_prod.sh             # 生产环境启动脚本 (Docker)
├── stop_prod.sh              # 生产环境停止脚本 (Docker)
└── README.md                 # 项目说明文档
```

## 5. 环境配置与启动

### 5.1. 环境配置

项目通过 `.env` 文件进行配置。你需要创建两个核心配置文件：

- **`.env.dev`**: 用于本地开发。
- **`.env.prod`**: 用于生产部署。

> **注意**: 这些文件包含敏感信息，已加入 `.gitignore`，请勿提交到版本控制系统。

配置文件模板如下：
```ini
# 环境标识 (dev 或 prod)
ENVIRONMENT=dev

# 应用基础信息
PROJECT_NAME="My FastAPI Project"
API_V1_STR="/api/v1"

# 安全与认证
SECRET_KEY="<your-strong-secret-key>"
ACCESS_TOKEN_EXPIRE_MINUTES=60

# 数据库连接URL
DATABASE_URL="mysql+mysqlconnector://user:password@host:port/database"

# RabbitMQ连接URL
RABBITMQ_URL="amqp://user:password@host:port/"
```

### 5.2. 本地开发 (非Docker)

推荐在Python虚拟环境中进行。

1.  **创建并激活虚拟环境**:
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate.bat
    # Linux/macOS
    source .venv/bin/activate
    ```
2.  **安装依赖**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **启动服务**:
    项目提供了便捷的启动脚本，它会自动加载 `.env.dev` 并开启热重载。
    ```bash
    # Windows
    run_dev.bat

    # Linux/macOS (首次运行前需授权: chmod +x run_dev.sh)
    ./run_dev.sh
    ```
    服务将在 `http://localhost:8000` 启动。

### 5.3. 本地开发 (使用Docker)

这是推荐的开发方式，因为它能最大限度地模拟生产环境。

1.  **安装 Docker 和 Docker Compose**。
2.  在项目根目录下，运行：
    ```bash
    docker compose up
    ```
    Docker Compose会自动读取 `docker-compose.yml` 和 `docker-compose.override.yml`，构建并启动所有服务。

## 6. 生产部署

本项目推荐使用 **Docker** 进行生产部署。

1.  **准备Linux服务器**: 安装好 Docker 和 Docker Compose。
2.  **上传项目文件**: 将项目代码（不包括 `docker-compose.override.yml` 和 `.env.dev`）上传到服务器。
3.  **创建生产配置**: 在服务器的项目根目录下，手动创建 `.env.prod` 文件，并填入生产环境的真实配置。
4.  **执行部署脚本**:
    ```bash
    # 首次运行前需授权: chmod +x start_prod.sh
    ./start_prod.sh
    ```
    该脚本会使用 Docker Compose 构建镜像并在后台启动所有服务。
5.  **配置HTTPS**: 推荐使用 `certbot` 为你的域名配置免费的SSL证书。
    ```bash
    sudo apt-get install certbot python3-certbot-nginx
    sudo certbot --nginx
    ```
6.  **停止服务**:
    ```bash
    ./stop_prod.sh
    ```

## 7. API文档

当应用成功启动后，可以通过以下URL访问由FastAPI自动生成的交互式API文档：

- **Swagger UI**: `http://<your-host>:<port>/docs`
- **ReDoc**: `http://<your-host>:<port>/redoc`

在这些页面上，你可以浏览所有API端点、查看它们的请求和响应模型，并直接进行接口测试。
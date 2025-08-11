# app/api/v1/endpoints/login.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from app.api import deps
from app.core.security import create_access_token, verify_password
from app.crud.crud_user import crud_user
from app.schemas.token import Token
from app.schemas.common import Response
from app.utils.custom_log import logger
from app.models.models import SysUser # 导入SysUser模型用于类型提示
from app.schemas.user import UserInfo # 1. 导入新的UserInfo Schema

router = APIRouter()


@router.post("/login/access-token")
def login_access_token(
        db: Session = Depends(deps.get_db),
        form_data: OAuth2PasswordRequestForm = Depends()
):
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = crud_user.get_by_username(db, username=form_data.username)
    if not user or not verify_password(form_data.password, user.password):
        logger.warning(f"Login failed for user: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(subject=user.username)
    logger.info(f"User {user.username} logged in successfully.")
    token_data = {
        "access_token": access_token,
        "token_type": "bearer",
    }
    return token_data

# --- 1. 新增登出接口 ---
@router.post("/logout", response_model=Response)
def logout(
    # 使用依赖注入来确保这个接口需要认证
    current_user: SysUser = Depends(deps.get_current_user)
) -> Response:
    """
    用户登出。
    在JWT无状态认证中，此接口主要用于通知客户端清除本地Token。
    服务器端可以通过实现Token黑名单来使其更安全。
    """
    logger.info(f"User {current_user.username} logged out.")
    # 在这里可以添加将 token 加入黑名单的逻辑 (例如，写入Redis)
    # blacklist.add(token)
    return Response(msg="Logout successful. Please clear your token.")

# --- 2. 新增查询当前用户信息接口 ---
@router.get("/getUser", response_model=Response[UserInfo])
def read_user_me(
    # 同样使用依赖注入，它会完成所有验证并返回用户ORM对象
    current_user: SysUser = Depends(deps.get_current_user)
) -> Response[UserInfo]:
    """
    获取当前登录用户的信息。
    """
    logger.info(f"Fetching profile for user: {current_user.username}")
    # current_user 是一个 SQLAlchemy/SQLModel 的 ORM 对象。
    # FastAPI 会自动使用 UserInfo 这个 Pydantic Schema 来过滤和序列化数据，
    # 只返回 id, username, role_id 等安全字段。
    return Response(data=current_user)
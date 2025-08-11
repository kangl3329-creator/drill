from app.core.security import get_password_hash
# 假设你想设置密码为 '123456'
hashed_password = get_password_hash('123456')
print(hashed_password,"获取加密密码")
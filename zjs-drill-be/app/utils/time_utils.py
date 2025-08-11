# app/utils/time_utils.py
from datetime import datetime, timedelta, timezone

# 定义东八区时区 (UTC+8)
# timezone 类是在 Python 3.2+ 中引入的，用于表示固定的时区偏移
# 对于中国上海时间，偏移量是 +8 小时
tz_shanghai = timezone(timedelta(hours=8), name='Asia/Shanghai')

def get_shanghai_time() -> datetime:
    """
    获取当前中国上海时区（东八区）的时间。
    返回的 datetime 对象是 timezone-aware 的。
    """
    return datetime.now(tz_shanghai)
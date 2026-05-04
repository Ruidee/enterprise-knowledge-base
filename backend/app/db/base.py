# ============================================
# 文件作用：SQLAlchemy 模型基类
# 所有数据库模型继承此基类，统一表命名规范
# ============================================

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, DateTime, func
import uuid


class Base(DeclarativeBase):
    """
    SQLAlchemy 声明式基类
    自动为所有子类添加 created_at 和 updated_at 时间戳字段
    """
    pass

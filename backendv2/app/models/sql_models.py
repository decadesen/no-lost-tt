from sqlalchemy import Column, Integer, String, Text, JSON, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class VideoAnalysis(Base):
    __tablename__ = "video_analysis"

    id = Column(Integer, primary_key=True, index=True)
    video_title = Column(String, unique=True, index=True) # 视频标题（也是文件夹名）
    keywords = Column(JSON) # 关键词列表
    relations = Column(JSON) # 关键词关系列表
    generated_title = Column(String) # DeepSeek 生成的精炼标题
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class UserHistory(Base):
    __tablename__ = "user_history"

    id = Column(Integer, primary_key=True, index=True)
    video_title = Column(String, index=True)
    watched_at = Column(DateTime(timezone=True), server_default=func.now())

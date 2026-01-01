from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Store the user's accumulated knowledge graph as a JSON blob for now
    # Structure: { "nodes": [...], "edges": [...] }
    knowledge_graph = Column(JSON, default={"nodes": [], "edges": []})

class Video(Base):
    __tablename__ = "videos"

    id = Column(String, primary_key=True, index=True) # Use string ID like 'v1'
    title = Column(String)
    url = Column(String)
    author = Column(String)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Store the pre-analyzed video knowledge graph
    video_graph = Column(JSON, default={"nodes": [], "edges": []})

class AnalysisLog(Base):
    __tablename__ = "analysis_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    video_id = Column(String, ForeignKey("videos.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Store the result of the analysis (what was new, what was overlap)
    analysis_result = Column(JSON)
    
    user = relationship("User")
    video = relationship("Video")

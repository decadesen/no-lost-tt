from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class VideoBase(BaseModel):
    title: str
    url: str
    cover_url: Optional[str] = None

class VideoAnalysisResult(BaseModel):
    title: str
    keywords: List[Dict[str, Any]] # Changed from List[str] to support [{"keyword": "xx", "start": 10, "end": 20}]
    relations: List[Dict[str, Any]]

class UserHistoryCreate(BaseModel):
    video_title: str

class UserHistoryOut(BaseModel):
    id: int
    video_title: str
    watched_at: datetime
    
    class Config:
        from_attributes = True

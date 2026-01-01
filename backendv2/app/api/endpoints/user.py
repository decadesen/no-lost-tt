from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.sql_models import UserHistory
from app.models.schemas import UserHistoryCreate, UserHistoryOut
from app.services.deepseek_service import deepseek_service

router = APIRouter()

@router.post("/history", response_model=UserHistoryOut)
async def add_history(history: UserHistoryCreate, db: Session = Depends(get_db)):
    """添加观看历史"""
    # 简单实现：允许重复添加，或者你可以改为 update updated_at
    db_history = UserHistory(video_title=history.video_title)
    db.add(db_history)
    db.commit()
    db.refresh(db_history)
    return db_history

@router.get("/tree")
async def get_knowledge_tree(db: Session = Depends(get_db)):
    """获取用户的知识树/森林"""
    # 获取所有看过的唯一视频标题
    histories = db.query(UserHistory.video_title).distinct().all()
    titles = [h[0] for h in histories]
    
    if not titles:
        return {"nodes": [], "edges": []}
        
    # 调用 DeepSeek 分析关系
    # 注意：这里可以加缓存，比如 Redis 或者在 DB 里存一个 AnalysisResult for Tree
    # 简化起见，每次调用（实际生产需要缓存）
    tree_data = deepseek_service.build_knowledge_tree(titles)
    return tree_data

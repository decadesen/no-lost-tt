from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.file_service import FileService
from app.services.deepseek_service import deepseek_service
from app.models.sql_models import VideoAnalysis
from app.models.schemas import VideoBase, VideoAnalysisResult
from app.core.config import settings
import json
import os
import glob

router = APIRouter()

@router.get("/stream")
async def stream_video(title: str = Query(..., description="Video title (folder name)")):
    """
    流式传输视频文件。
    根据 title (文件夹名) 查找对应的 mp4 文件并返回。
    """
    folder_path = os.path.join(settings.STATIC_DIR, title)
    if not os.path.exists(folder_path):
        raise HTTPException(status_code=404, detail="Video folder not found")
        
    # 查找 mp4 文件
    mp4_files = glob.glob(os.path.join(folder_path, "*.mp4"))
    if not mp4_files:
        raise HTTPException(status_code=404, detail="Video file not found in folder")
        
    video_path = mp4_files[0]
    
    # 使用 FileResponse 返回视频流
    # media_type 会根据文件扩展名自动推断，通常是 video/mp4
    return FileResponse(video_path, media_type="video/mp4", filename=os.path.basename(video_path))

@router.get("/", response_model=list[VideoBase])
async def get_videos():
    """获取所有可用视频列表"""
    return FileService.get_all_videos()

@router.get("/{title}/analysis", response_model=VideoAnalysisResult)
async def get_video_analysis(title: str, db: Session = Depends(get_db)):
    """获取视频的分析结果（关键词、关系、标题）"""
    # 1. Check Database
    analysis = db.query(VideoAnalysis).filter(VideoAnalysis.video_title == title).first()
    if analysis:
        return VideoAnalysisResult(
            title=analysis.generated_title or title,
            keywords=analysis.keywords,
            relations=analysis.relations
        )
    
    # 2. Get File Content
    summary, trans = FileService.get_video_content(title)
    if not summary and not trans:
        raise HTTPException(status_code=404, detail="Video content (summary/trans) not found")
        
    # 3. Call DeepSeek
    print(f"Analyzing video: {title}")
    result = deepseek_service.analyze_video_content(summary or "", trans or "")
    print(f"Analysis result: {result}")
    
    # 3.1 Post-process keywords to add timestamps
    # 估算视频时长：假设语速 4 字/秒
    total_chars = len(trans or "")
    estimated_duration = total_chars / 4.0 if total_chars > 0 else 600 
    
    enhanced_keywords = []
    raw_keywords = result.get("keywords", [])
    
    for k in raw_keywords:
        keyword_text = k if isinstance(k, str) else k.get("keyword", "")
        start_time = 0
        end_time = 0
        
        if trans and keyword_text:
            # Find first occurrence
            idx = trans.find(keyword_text)
            if idx != -1:
                # Calculate relative position
                progress = idx / total_chars
                start_time = int(progress * estimated_duration)
                # Assume keyword duration is proportional to length (min 2s)
                duration = max(2, len(keyword_text) / 4.0)
                end_time = int(start_time + duration)
        
        enhanced_keywords.append({
            "keyword": keyword_text,
            "start": start_time,
            "end": end_time
        })

    # 4. Save to DB
    new_analysis = VideoAnalysis(
        video_title=title,
        keywords=enhanced_keywords, # Store dicts
        relations=result.get("relations", []),
        generated_title=result.get("generated_title", title)
    )
    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)
    
    return VideoAnalysisResult(
        title=new_analysis.generated_title,
        keywords=new_analysis.keywords,
        relations=new_analysis.relations
    )

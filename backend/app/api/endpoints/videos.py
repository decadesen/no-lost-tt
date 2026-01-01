from fastapi import APIRouter, HTTPException, Request
from typing import List
from pydantic import BaseModel
import os
import urllib.parse

router = APIRouter()

class Video(BaseModel):
    id: str
    title: str
    url: str
    author: str
    description: str

# Base directory for videos
# backend/app/api/endpoints/videos.py -> backend/static/videos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
VIDEO_DIR = os.path.join(BASE_DIR, "static", "videos")

# Mock Data
MOCK_VIDEOS = [
    Video(
        id="v1",
        title="Understanding Neural Networks",
        url="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
        author="Tech Explained",
        description="A simple introduction to how neural networks work."
    ),
    Video(
        id="v2",
        title="The Beauty of Nature",
        url="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        author="Nature Hub",
        description="Relaxing nature scenes."
    ),
    Video(
        id="v3",
        title="Cooking Pasta Like a Pro",
        url="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
        author="Chef Luigi",
        description="Authentic Italian pasta recipe."
    )
]

@router.get("/feed", response_model=List[Video])
async def get_video_feed(request: Request):
    """
    Get a feed of videos. Scans static/videos directory first, falls back to mock data.
    """
    local_videos = []
    if os.path.exists(VIDEO_DIR):
        files = sorted(os.listdir(VIDEO_DIR)) # Sort for consistent order
        for idx, filename in enumerate(files):
            if filename.lower().endswith(('.mp4', '.mov', '.avi', '.webm')):
                # Construct absolute URL using the request's base URL
                # request.base_url is like "http://localhost:8000/"
                # URL encode the filename to handle special characters (spaces, Chinese, etc.)
                encoded_filename = urllib.parse.quote(filename)
                # Use root-relative path so it works with frontend proxy
                video_url = f"/static/videos/{encoded_filename}"
                
                local_videos.append(Video(
                    id=f"local_{filename}", # Use filename as ID for stability
                    title=os.path.splitext(filename)[0],
                    url=video_url,
                    author="Local User",
                    description=f"Local video: {filename}"
                ))
    
    if local_videos:
        return local_videos
        
    return MOCK_VIDEOS

@router.get("/{video_id}", response_model=Video)
async def get_video_detail(video_id: str, request: Request):
    # Check local videos first
    if os.path.exists(VIDEO_DIR):
        files = os.listdir(VIDEO_DIR)
        for filename in files:
            local_id = f"local_{filename}"
            if local_id == video_id:
                encoded_filename = urllib.parse.quote(filename)
                # Use root-relative path
                video_url = f"/static/videos/{encoded_filename}"
                return Video(
                    id=local_id,
                    title=os.path.splitext(filename)[0],
                    url=video_url,
                    author="Local User",
                    description=f"Local video: {filename}"
                )

    for video in MOCK_VIDEOS:
        if video.id == video_id:
            return video
    raise HTTPException(status_code=404, detail="Video not found")

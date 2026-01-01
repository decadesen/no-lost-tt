import os
import glob
import urllib.parse
from typing import List, Optional, Tuple
from app.core.config import settings

class FileService:
    @staticmethod
    def get_all_videos() -> List[dict]:
        """
        扫描 static 目录下的所有视频文件夹。
        假设结构: static/{VideoTitle}/{VideoTitle}.mp4
        """
        videos = []
        if not os.path.exists(settings.STATIC_DIR):
            return videos
            
        # 遍历一级子目录
        for folder_name in os.listdir(settings.STATIC_DIR):
            folder_path = os.path.join(settings.STATIC_DIR, folder_name)
            if not os.path.isdir(folder_path):
                continue
                
            # 查找该文件夹下的 mp4 文件
            mp4_files = glob.glob(os.path.join(folder_path, "*.mp4"))
            if mp4_files:
                # 假设每个文件夹只有一个主视频，取第一个
                video_path = mp4_files[0]
                video_filename = os.path.basename(video_path)
                
                # 构建 URL (相对于 static 挂载点)
                # 修改为使用 stream 接口，通过 query param 传递 title
                # URL 编码处理: 只需要对 title 进行编码作为 query param
                encoded_title = urllib.parse.quote(folder_name)
                
                # url = f"/static/{encoded_folder}/{encoded_filename}"
                # 使用 API 路由 /api/videos/stream?title=...
                # 注意：前端 baseURL 是 /api，所以这里返回 videos/stream... 
                # 或者返回完整相对路径 /api/videos/stream...
                
                url = f"/api/videos/stream?title={encoded_title}"
                
                # 尝试查找封面图 (images/frame_0000.jpg)
                cover_url = None
                cover_path = os.path.join(folder_path, "images", "frame_0000.jpg")
                if os.path.exists(cover_path):
                    cover_url = f"/static/{encoded_folder}/images/frame_0000.jpg"
                
                videos.append({
                    "title": folder_name, # 使用文件夹名作为 Title ID (不编码，用于显示和ID)
                    "url": url,
                    "cover_url": cover_url
                })
        
        return videos

    @staticmethod
    def get_video_content(video_title: str) -> Tuple[Optional[str], Optional[str]]:
        """
        获取视频的 Summary 和 Transcript 内容。
        """
        folder_path = os.path.join(settings.STATIC_DIR, video_title)
        if not os.path.exists(folder_path):
            return None, None
            
        summary_content = ""
        trans_content = ""
        
        # 1. 查找 Summary (.md)
        # 路径: summaries/{VideoTitle}_YYYYMMDD_HHMMSS_article.md
        # 使用 glob 匹配
        summaries_dir = os.path.join(folder_path, "summaries")
        if os.path.exists(summaries_dir):
            md_files = glob.glob(os.path.join(summaries_dir, "*.md"))
            if md_files:
                # 取最新的一个? 或第一个
                with open(md_files[0], "r", encoding="utf-8") as f:
                    summary_content = f.read()
                    
        # 2. 查找 Transcript (.txt)
        # 路径: trans/{VideoTitle}.txt
        trans_dir = os.path.join(folder_path, "trans")
        if os.path.exists(trans_dir):
            txt_files = glob.glob(os.path.join(trans_dir, "*.txt"))
            if txt_files:
                with open(txt_files[0], "r", encoding="utf-8") as f:
                    trans_content = f.read()
                    
        return summary_content, trans_content

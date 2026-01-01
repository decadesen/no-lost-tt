import json
import requests
from typing import List, Dict, Any
from app.core.config import settings

class DeepSeekService:
    def __init__(self):
        # 由于环境问题 (TypeError: Client.__init__() got an unexpected keyword argument 'proxies')
        # 我们暂时改用 requests 直接调用 API
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL.rstrip('/')
        self.model = "deepseek-chat"

    def _call_api(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "messages": messages,
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"DeepSeek API Request Error: {e}")
            raise e

    def analyze_video_content(self, summary: str, transcript: str) -> Dict[str, Any]:
        """
        调用 DeepSeek 分析视频内容，提取关键词和关系。
        """
        prompt = f"""
        你是一个知识图谱专家。请分析以下视频的摘要和逐字稿，完成以下任务：
        1. 提取核心概念关键词（不超过6个）。
        2. 给出一个精炼的视频标题（generated_title）。
        3. 分析这些关键词之间的关联（relations）。
        
        输入摘要:
        {summary[:2000]}... (truncated if too long)
        
        输入逐字稿片段:
        {transcript[:2000]}... (truncated if too long)
        
        请严格按照以下 JSON 格式输出，不要包含 Markdown 代码块标记：
        {{
            "generated_title": "精炼标题",
            "keywords": ["关键词1", "关键词2", ...],
            "relations": [
                {{"source": "关键词1", "target": "关键词2", "relationship": "关联描述"}},
                ...
            ]
        }}
        """
        
        try:
            print("Sending request to DeepSeek API...")
            result = self._call_api([
                {"role": "system", "content": "You are a helpful assistant that outputs JSON."},
                {"role": "user", "content": prompt}
            ])
            print(f"DeepSeek Response: {result}")
            content = result['choices'][0]['message']['content']
            return json.loads(content)
        except Exception as e:
            print(f"DeepSeek Analysis Error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "generated_title": "分析失败",
                "keywords": ["Error"],
                "relations": []
            }

    def build_knowledge_tree(self, video_titles: List[str]) -> Dict[str, Any]:
        """
        分析多个视频标题之间的关系，构建知识树/森林。
        """
        if not video_titles:
            return {"nodes": [], "edges": []}
            
        prompt = f"""
        用户学习了以下视频主题：
        {json.dumps(video_titles, ensure_ascii=False)}
        
        请分析这些主题之间的逻辑关系（如前置依赖、并列、进阶、包含等），构建一个知识树结构。
        
        请严格按照以下 JSON 格式输出：
        {{
            "nodes": [
                {{"id": "视频标题", "label": "视频标题", "category": "分类建议"}}
            ],
            "edges": [
                {{"source": "视频标题A", "target": "视频标题B", "relation": "关系描述"}}
            ]
        }}
        """
        
        try:
            result = self._call_api([
                {"role": "system", "content": "You are a helpful assistant that outputs JSON."},
                {"role": "user", "content": prompt}
            ])
            content = result['choices'][0]['message']['content']
            return json.loads(content)
        except Exception as e:
            print(f"DeepSeek Tree Error: {e}")
            return {"nodes": [], "edges": []}

deepseek_service = DeepSeekService()

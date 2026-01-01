# no-lost-tt 技术架构文档

## 1. 技术选型 (Technology Stack)

基于项目需求与开发效率，我们采用 **Vue 3 + FastAPI** 的前后端分离架构。

### 1.1 前端架构 (Frontend)
*   **核心框架**: **Vue 3** (Composition API / Script Setup)
    *   *理由*: 响应式系统强大，组件化开发成熟，符合团队偏好。
*   **构建工具**: **Vite**
    *   *理由*: 极速冷启动和热更新，开发体验极佳。
*   **状态管理**: **Pinia**
    *   *理由*: Vue 3 官方推荐，比 Vuex 更轻量、类型支持更好。
*   **UI 组件库**: **Vant 4** (Mobile)
    *   *理由*: 专为移动端 Vue 项目设计，提供成熟的“底部弹窗”、“Tabs”、“Toast”等组件，高度模仿原生 App 体验。
*   **图谱可视化**: **v-network-graph** 或 **ECharts**
    *   *调研结论*: 
        *   **ECharts**: 功能大而全，但在复杂的力导向图（Force Graph）交互上配置较繁琐。
        *   **v-network-graph**: 专为 Vue 3 设计的轻量级图可视化库，配置简单，支持 SVG 渲染，性能好，极其适合展示节点关系。**本项目首选 v-network-graph**。
*   **视频播放**: **Video.js** 或 原生 `<video>`
    *   *理由*: 简单的移动端播放场景，原生标签配合 CSS 往往性能最好且兼容性足够。

### 1.2 后端架构 (Backend)
*   **Web 框架**: **FastAPI**
    *   *理由*: 高性能 (基于 Starlette)，原生支持异步 (Async/Await)，自动生成 OpenAPI (Swagger) 文档，极其适合构建 AI 数据接口。
*   **图计算/分析**: **NetworkX** (Python)
    *   *理由*: Python 生态中最标准的图论库。虽然它主要用于内存计算，但对于单用户规模的“个人知识图谱”分析，其算法丰富度（最短路径、子图同构、节点中心度）远超图形数据库查询语言，且开发成本极低。
*   **AI/LLM 编排**: **LangChain**
    *   *理由*: 标准化的 Prompt 管理和 LLM 调用流程，方便接入 OpenAI 或本地模型进行“视频内容 -> 知识三元组”的提取。
*   **数据库**: **SQLite** (初期) -> PostgreSQL (后期)
    *   *理由*: 原型阶段 SQLite 文件型数据库配合 SQLAlchemy ORM 即可，无需额外部署。数据结构主要存储 Video Metadata 和 User Graph JSON blob。

---

## 2. 功能实现分析 (Functional Implementation Analysis)

### 2.1 沉浸式视频流 (Immersive Video Feed)
*   **需求**: 上下滑动切换视频，类似抖音。
*   **技术实现**: **CSS Scroll Snap**
    *   使用 CSS `scroll-snap-type: y mandatory` 和 `scroll-snap-align: start`。
    *   **优势**: 浏览器原生渲染，比 JS 模拟滑动的性能好得多，流畅度接近原生 App。
    *   **优化**: 结合 Vue 的 `v-for` 和 IntersectionObserver API，实现“虚拟列表”逻辑：只渲染当前、上一个、下一个视频 DOM，其他销毁，防止内存泄漏。

### 2.2 知识图谱提取 (Video to Graph)
*   **需求**: 从视频内容生成结构化图谱。
*   **技术流程**:
    1.  **ASR (语音转文字)**: 后端调用 Whisper 模型（或 API）获取字幕。
    2.  **Entity Extraction (实体提取)**: 
        *   Prompt: *"提取这段文本中的关键概念实体，以及它们之间的关系。格式：[{source, target, relation}]"*
        *   LLM: GPT-3.5-turbo / GPT-4o-mini (成本低，速度快)。
    3.  **Graph Formatting**: 将 LLM 返回的 JSON 转换为 NetworkX 图对象 `G_video`。

### 2.3 图谱关联与差异分析 (The "No-Lost" Core)
*   **需求**: 对比“视频图谱”与“个人图谱”，找出“已知”和“新知”。
*   **算法实现 (NetworkX)**:
    1.  加载用户图谱 `G_user`。
    2.  **重合检测 (Intersection)**: 
        *   `overlap_nodes = set(G_video.nodes) & set(G_user.nodes)`
        *   使用模糊匹配 (Fuzzy Matching) 处理同义词 (如 "AI" vs "人工智能")。
    3.  **新知识别 (Difference)**:
        *   `new_nodes = set(G_video.nodes) - overlap_nodes`
    4.  **关联路径 (Connection)**:
        *   对于每一个 `new_node`，计算它到 `overlap_nodes` 的最短路径。路径越短，说明这个新知识与用户现有体系联系越紧密，越容易理解。
    5.  **跳过逻辑**:
        *   将视频按时间切片（如每 10s）。
        *   如果某时间片内的关键词 100% 落在 `overlap_nodes` 中，则标记为 `skippable`。

### 2.4 交互式图谱展示 (Interactive Graph UI)
*   **需求**: 底部弹窗，双 Tab 切换。
*   **技术实现**:
    *   使用 Vant 的 `<van-popup position="bottom">` 组件。
    *   内部嵌套 `<van-tabs>`。
    *   **Tab 1 (Video Graph)**: 渲染 `v-network-graph`，数据源为 `G_video`。
    *   **Tab 2 (My Relations)**: 
        *   渲染一个子图，包含 `overlap_nodes` (高亮色) + `new_nodes` (醒目色) + 它们之间的边。
        *   利用力导向布局 (Force Layout) 自动排版，让重合节点处于中心位置。

---

## 3. 接口设计 (API Design)

### 3.1 视频服务
*   `GET /api/videos/feed`: 获取推荐视频列表 (Mock 数据或数据库查询)。
*   `GET /api/videos/{video_id}`: 获取单条视频详情。

### 3.2 核心分析服务
*   `POST /api/analysis/graph`
    *   **Request**: `{ "video_id": "v123", "user_id": "u001" }`
    *   **Response**:
        ```json
        {
            "video_graph": { "nodes": [...], "edges": [...] },
            "user_graph_relation": {
                "overlap_ratio": 0.3,
                "highlight_nodes": ["id1", "id2"],
                "explanation": "本视频基于你已知的 [知识点A]，延伸讲解了 [知识点B]。"
            },
            "skip_segments": [
                { "start": 0, "end": 45, "reason": "已掌握背景知识" }
            ]
        }
        ```

### 3.3 用户图谱操作
*   `POST /api/user/graph/merge`
    *   **Request**: `{ "user_id": "u001", "new_nodes": [...], "new_edges": [...] }`
    *   **Action**: 将新看完的视频知识点持久化到用户的 SQLite 记录中。

---

## 4. 数据库设计 (Database Schema)

### Table: `users`
*   `id`: Integer
*   `username`: String
*   `graph_data`: JSON Text (存储完整的 NetworkX 图数据序列化结果)

### Table: `videos`
*   `id`: Integer
*   `title`: String
*   `url`: String (视频文件地址)
*   `transcript`: Text (字幕)
*   `precomputed_graph`: JSON Text (预先分析好的图谱，缓存用)

---

## 5. 开发路线图 (Roadmap)

1.  **Phase 1 (Backend Base)**: 搭建 FastAPI，实现简单的 Mock 视频接口，集成 NetworkX 跑通图对比 Demo。
2.  **Phase 2 (Frontend Base)**: 搭建 Vue 3 框架，实现视频滑动播放器。
3.  **Phase 3 (Integration)**: 联调前后端，实现点击按钮弹出“静态 Mock 图谱”。
4.  **Phase 4 (AI Engine)**: 接入 LLM，实现真实的文本转图谱逻辑。
5.  **Phase 5 (Polish)**: 优化图谱交互动画，调整 UI 细节。

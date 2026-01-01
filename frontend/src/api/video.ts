import axios from 'axios';

const api = axios.create({
    baseURL: '/api',
    timeout: 30000, // DeepSeek might be slow
});

export interface Video {
    id: string;
    title: string;
    url: string;
    author: string;
    description: string;
    cover_url?: string;
}

export interface Node {
    id: string;
    label: string;
    kind: string; // 'Concept' | 'Product'
    isKnown: boolean;
    visible: boolean;
    x?: number;
    y?: number;
    time?: { startSec: number };
    data?: any;
}

export interface Edge {
    source: string;
    target: string;
    relation?: string;
}

export interface GraphData {
    nodes: Node[];
    edges: Edge[];
    category?: string;
}

export interface AnalysisResult {
    video_graph: GraphData;
    analysis: {
        overlap_nodes: string[];
        new_nodes: string[];
        connections: any[];
        completeness_ratio: number;
    };
}

// --- Adapters for Backend V2 ---

export const fetchVideoFeed = async (): Promise<Video[]> => {
    // V2 API: GET /api/videos -> [{title, url, cover_url}]
    const response = await api.get<any[]>('/videos');
    return response.data.map(v => ({
        id: v.title, // Use title as ID
        title: v.title,
        url: v.url, // Backend now returns /api/videos/stream?title=...
        author: "AI Generated",
        description: "Video content analyzed by DeepSeek",
        cover_url: v.cover_url
    }));
};

export const fetchVideoDetail = async (id: string): Promise<Video> => {
    // We don't have a specific detail endpoint in V2 yet that differs from feed, 
    // but we can just mock it or assume the feed data is enough.
    // Ideally, we should fetch from feed or implement detail API.
    // For now, let's just return a mock based on ID since we usually load from feed.
    return {
        id: id,
        title: id,
        url: `/api/videos/stream?title=${encodeURIComponent(id)}`, // Use stream API
        author: "AI Generated",
        description: "Details..."
    };
};

export const analyzeVideo = async (videoId: string, userId: string = "default_user"): Promise<AnalysisResult> => {
    // V2 API: GET /api/videos/{title}/analysis
    // Returns: { title, keywords: [], relations: [] }
    const response = await api.get<any>(`/videos/${encodeURIComponent(videoId)}/analysis`);
    const data = response.data;

    // Transform to AnalysisResult
    const nodes: Node[] = data.keywords.map((k: any) => ({
        id: k.keyword || k,
        label: k.keyword || k,
        kind: 'Concept',
        isKnown: false,
        visible: true,
        time: { startSec: k.start || 0 }, // Add time info
        data: { description: k.keyword || k }
    }));

    const edges: Edge[] = data.relations.map((r: any) => ({
        source: r.source,
        target: r.target,
        relation: r.relationship
    }));

    return {
        video_graph: {
            nodes: nodes,
            edges: edges,
            category: '理论'
        },
        analysis: {
            overlap_nodes: [], // TODO: Check overlap
            new_nodes: data.keywords,
            connections: [],
            completeness_ratio: 0.8
        }
    };
};

export const addToHistory = async (videoTitle: string) => {
    await api.post('/user/history', { video_title: videoTitle });
};

export const fetchKnowledgeTree = async () => {
    const response = await api.get('/user/tree');
    return response.data;
};

import networkx as nx
from typing import List, Dict, Any, Tuple

def build_graph(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]) -> nx.Graph:
    """
    Build a NetworkX graph from node and edge lists.
    """
    G = nx.Graph()
    for node in nodes:
        G.add_node(node["id"], label=node.get("label", node["id"]), type=node.get("type", "concept"))
    
    for edge in edges:
        G.add_edge(edge["source"], edge["target"], relation=edge.get("relation", "related_to"))
    
    return G

def calculate_graph_metrics(G: nx.Graph) -> Dict[str, Any]:
    """Calculate basic graph metrics."""
    return {
        "node_count": G.number_of_nodes(),
        "edge_count": G.number_of_edges(),
        "density": nx.density(G),
        "avg_degree": sum(dict(G.degree()).values()) / G.number_of_nodes() if G.number_of_nodes() > 0 else 0
    }

def fuzzy_node_match(node_label: str, target_labels: List[str], threshold: float = 0.8) -> str | None:
    """
    Simulate fuzzy matching. In production, use Lev distance or Embedding cosine similarity.
    For now, we just do exact lower-case matching.
    """
    node_lower = node_label.lower()
    for target in target_labels:
        if node_lower == target.lower():
            return target
    return None

def compare_graphs(video_graph: nx.Graph, user_graph: nx.Graph) -> Dict[str, Any]:
    """
    Enhanced Graph Comparison Logic.
    
    1. Identify Overlap (Intersection)
    2. Identify New Knowledge (Difference)
    3. Calculate 'Knowledge Gap' distance
    4. Find 'Anchor Points' - nodes in user graph that are closest to new nodes
    """
    video_nodes = list(video_graph.nodes(data=True))
    user_nodes_labels = [d.get('label', n) for n, d in user_graph.nodes(data=True)]
    
    overlap_node_ids = []
    new_node_ids = []
    
    # 1. Classify Nodes
    for v_node_id, v_data in video_nodes:
        v_label = v_data.get('label', v_node_id)
        
        # Check if this label exists in user graph
        matched_user_label = fuzzy_node_match(v_label, user_nodes_labels)
        
        if matched_user_label:
            overlap_node_ids.append(v_node_id)
        else:
            new_node_ids.append(v_node_id)
            
    # 2. Find Connections (The "Bridge" between New and Known)
    # For each new node in the video graph, how far is it from an 'overlap' node *within the video's context*?
    connections = []
    
    for new_node in new_node_ids:
        # Find shortest path in Video Graph to ANY overlap node
        best_path = None
        min_len = float('inf')
        
        for overlap_node in overlap_node_ids:
            try:
                path = nx.shortest_path(video_graph, source=new_node, target=overlap_node)
                if len(path) < min_len:
                    min_len = len(path)
                    best_path = path
            except nx.NetworkXNoPath:
                continue
        
        if best_path:
            # path is [new_node, inter1, inter2, ..., overlap_node]
            connections.append({
                "new_node": new_node,
                "new_node_label": video_graph.nodes[new_node].get('label'),
                "anchor_node": best_path[-1],
                "anchor_node_label": video_graph.nodes[best_path[-1]].get('label'),
                "path_ids": best_path,
                "distance": len(best_path) - 1,
                "explanation": f"To understand '{video_graph.nodes[new_node].get('label')}', recall '{video_graph.nodes[best_path[-1]].get('label')}'."
            })

    return {
        "metrics": {
            "video_complexity": calculate_graph_metrics(video_graph),
            "knowledge_gain": len(new_node_ids)
        },
        "overlap_nodes": overlap_node_ids,
        "new_nodes": new_node_ids,
        "connections": sorted(connections, key=lambda x: x['distance']), # Sort by relevance (closest first)
        "completeness_ratio": len(overlap_node_ids) / len(video_nodes) if len(video_nodes) > 0 else 0
    }

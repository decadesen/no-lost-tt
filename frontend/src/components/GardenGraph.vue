<script setup lang="ts">
import { computed, ref, onMounted, watch } from 'vue';
import { type AnalysisResult } from '../api/video';

const props = defineProps<{
    data: AnalysisResult | null;
    currentTime: number;
}>();

const containerRef = ref<HTMLDivElement | null>(null);
const width = ref(400);
const height = ref(400);

const selectedNodeId = ref<string | null>(null);

// Update dimensions
onMounted(() => {
    // Force initial update next tick to ensure container has size
    setTimeout(() => {
        if (containerRef.value) {
            width.value = containerRef.value.clientWidth || 400;
            height.value = containerRef.value.clientHeight || 400;
            console.log("GardenGraph: Dimensions updated", width.value, height.value);
        }
    }, 100);
});

// Watch for prop changes to re-trigger layout if needed
watch(() => props.data, (newVal) => {
    if (newVal) {
        console.log("GardenGraph: Data updated, triggering re-render");
        // We could force update dimensions here too if needed
    }
}, { deep: true });

interface Node {
    id: string;
    x: number;
    y: number;
    label: string;
    kind: string;
    visible: boolean;
    isKnown: boolean; // Overlap with user knowledge
    data: any;
}

interface Edge {
    id: string;
    source: Node;
    target: Node;
    label: string;
    visible: boolean;
}

// Layout Logic
const graph = computed(() => {
    if (!props.data) {
        console.warn("GardenGraph: No data provided");
        return { nodes: [], edges: [] };
    }
    
    console.log("GardenGraph: Processing data", props.data);

    const rawNodes = props.data.video_graph.nodes;
    const rawEdges = props.data.video_graph.edges || [];
    const category = props.data.video_graph.category || '理论';
    const overlapNodes = props.data.analysis.overlap_nodes || [];

    const nodes: Node[] = [];
    const edges: Edge[] = [];
    const nodeMap = new Map<string, Node>();

    // 1. Create Nodes
    rawNodes.forEach((n) => {
        let visible = true;
        // Check time visibility if props.currentTime is provided (> 0)
        // If currentTime is 0, show all (initial state)
        if (props.currentTime > 0 && n.time && n.time.startSec !== undefined) {
           // Show nodes that have appeared (startSec <= currentTime)
           // Or show only current ones? Let's show accumulated nodes
           visible = props.currentTime >= n.time.startSec;
        }

        const node: Node = {
            id: n.id,
            x: 0,
            y: 0,
            label: n.label,
            kind: n.kind || 'Concept',
            visible,
            isKnown: overlapNodes.includes(n.id),
            data: n
        };
        nodes.push(node);
        nodeMap.set(n.id, node);
    });

    // 2. Layout
    const cx = width.value / 2;
    const cy = height.value / 2;

    if (category === '理论' || category === 'Tree') {
        // --- Tree Layout ---
        const root = nodes[0];
        if (root) {
            root.x = cx;
            root.y = height.value - 60;
            
            // Simple hierarchical layout based on index if no edges, or edges if present
            // For robust demo, let's use a simple radial-ish spread upwards
            
            const others = nodes.slice(1);
            const levels = 3;
            
            others.forEach((n, i) => {
                // Distribute nodes in a semi-circle fan shape upwards
                const level = Math.floor(i / 3) + 1;
                const totalInLevel = Math.min(others.length - (level-1)*3, 3);
                const indexInLevel = i % 3;
                
                // Spread angle: -60 to 60 degrees
                const angleSpread = 120;
                const angleStep = angleSpread / (totalInLevel + 1);
                const angle = -60 + (indexInLevel + 1) * angleStep; // degrees
                const rad = (angle - 90) * (Math.PI / 180); // Convert to radians, -90 is up
                
                const distance = level * 90;
                
                n.x = cx + Math.cos(rad) * distance + (Math.random() * 20 - 10);
                n.y = (height.value - 60) + Math.sin(rad) * distance;
            });
        }
    } else {
        // --- Flower / Succulent Layout ---
        const root = nodes[0];
        if (root) {
            root.x = cx;
            root.y = cy;
            
            const others = nodes.slice(1);
            // Spiral phyllotaxis layout for succulent/flower look
            const goldenAngle = Math.PI * (3 - Math.sqrt(5)); // ~137.5 degrees
            
            others.forEach((n, i) => {
                const r = 40 * Math.sqrt(i + 1);
                const theta = (i + 1) * goldenAngle;
                
                n.x = cx + r * Math.cos(theta);
                n.y = cy + r * Math.sin(theta);
            });
        }
    }

    // 3. Create Edges
    // If we have explicit edges, use them
    if (rawEdges.length > 0) {
        rawEdges.forEach((e, i) => {
            const source = nodeMap.get(e.source);
            const target = nodeMap.get(e.target);
            if (source && target) {
                edges.push({
                    id: `e${i}`,
                    source,
                    target,
                    label: e.relation || '',
                    visible: source.visible && target.visible
                });
            }
        });
    } else {
        // Create implicit edges for visualization structure
        // Connect Level 1 to Root, Level 2 to Level 1 (roughly)
        const root = nodes[0];
        for (let i = 1; i < nodes.length; i++) {
             // Simple star for now, or connect to "parent" in array
             // Let's connect to root for first layer, and previous layer for next
             const parentIndex = Math.floor((i-1)/3); 
             // If parent is root (index 0) or close
             // Just star topology is safest for "Tree" look if we don't know structure
             edges.push({
                id: `implicit_e${i}`,
                source: root,
                target: nodes[i],
                label: '',
                visible: root.visible && nodes[i].visible
            });
        }
    }

    return { nodes, edges };
});

const handleNodeClick = (node: Node) => {
    selectedNodeId.value = selectedNodeId.value === node.id ? null : node.id;
};

const getPath = (source: Node, target: Node) => {
    const mx = (source.x + target.x) / 2;
    const my = (source.y + target.y) / 2;
    // Curvature
    const dx = target.x - source.x;
    const dy = target.y - source.y;
    // Perpendicular vector
    const offset = 20; 
    
    return `M ${source.x} ${source.y} Q ${mx + offset} ${my} ${target.x} ${target.y}`;
};
</script>

<template>
    <div class="garden-container" ref="containerRef">
        <svg :width="width" :height="height" class="garden-svg">
            <defs>
                <filter id="glow-filter" x="-50%" y="-50%" width="200%" height="200%">
                    <feGaussianBlur stdDeviation="3" result="coloredBlur" />
                    <feMerge>
                        <feMergeNode in="coloredBlur" />
                        <feMergeNode in="SourceGraphic" />
                    </feMerge>
                </filter>
                
                <!-- Gradients -->
                <radialGradient id="grad-leaf" cx="30%" cy="30%" r="70%">
                    <stop offset="0%" stop-color="#AED581" />
                    <stop offset="100%" stop-color="#558B2F" />
                </radialGradient>
                <radialGradient id="grad-flower" cx="30%" cy="30%" r="70%">
                    <stop offset="0%" stop-color="#FFCC80" />
                    <stop offset="100%" stop-color="#EF6C00" />
                </radialGradient>
                <radialGradient id="grad-gold" cx="30%" cy="30%" r="70%">
                    <stop offset="0%" stop-color="#FFF59D" />
                    <stop offset="100%" stop-color="#FBC02D" />
                </radialGradient>
            </defs>

            <!-- Connections -->
            <g class="edges">
                <path v-for="edge in graph.edges" 
                      :key="edge.id"
                      :d="getPath(edge.source, edge.target)"
                      class="vine"
                      :class="{ 'visible': edge.visible, 'active': selectedNodeId && (edge.source.id === selectedNodeId || edge.target.id === selectedNodeId) }"
                />
            </g>

            <!-- Nodes -->
            <g class="nodes">
                <g v-for="node in graph.nodes" 
                   :key="node.id"
                   class="node-group"
                   :class="{ 'visible': node.visible, 'selected': selectedNodeId === node.id }"
                   :transform="`translate(${node.x}, ${node.y})`"
                   @click="handleNodeClick(node)"
                >
                    <!-- Pulse -->
                    <circle v-if="selectedNodeId === node.id" r="30" class="pulse-ring" />
                    
                    <!-- Shape: Leaf/Flower -->
                    <!-- Using path for a leaf shape if it's a 'Concept', Circle if 'Product' -->
                    <circle v-if="node.kind === 'Product'" r="20" 
                            :fill="node.isKnown ? 'url(#grad-gold)' : 'url(#grad-flower)'" 
                            class="node-shape" />
                            
                    <path v-else d="M0,-15 Q15,-15 15,0 Q15,15 0,15 Q-15,15 -15,0 Q-15,-15 0,-15 Z" 
                          :fill="node.isKnown ? 'url(#grad-gold)' : 'url(#grad-leaf)'" 
                          class="node-shape"
                          transform="rotate(-45)" />

                    <!-- Label -->
                    <text dy="30" text-anchor="middle" class="node-label" :class="{'known': node.isKnown}">
                        {{ node.label }}
                    </text>
                </g>
            </g>
        </svg>
        
        <div v-if="selectedNodeId" class="detail-panel">
            <h3>{{ graph.nodes.find(n => n.id === selectedNodeId)?.label }}</h3>
            <div class="badges">
                <span class="badge kind">{{ graph.nodes.find(n => n.id === selectedNodeId)?.kind }}</span>
                <span v-if="graph.nodes.find(n => n.id === selectedNodeId)?.isKnown" class="badge known">已掌握</span>
            </div>
            <p>{{ graph.nodes.find(n => n.id === selectedNodeId)?.data.description }}</p>
        </div>
    </div>
</template>

<style scoped>
.garden-container {
    width: 100%;
    height: 100%;
    position: relative;
    background: linear-gradient(to bottom, #f1f8e9, #fff);
    overflow: hidden;
    border-radius: 12px;
}
/* ... existing styles ... */
.vine {
    fill: none;
    stroke: #8D6E63; /* Brownish stem */
    stroke-width: 3;
    stroke-linecap: round;
    opacity: 0;
    transition: all 0.5s ease;
}
.vine.visible { opacity: 1; }
.vine.active { stroke: #FFD700; stroke-width: 5; filter: url(#glow-filter); }

.node-group {
    cursor: pointer;
    opacity: 0;
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}
.node-group.visible { opacity: 1; }

.node-shape {
    stroke: #fff;
    stroke-width: 1.5px;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.15));
    transition: transform 0.3s ease;
}
.node-group:hover .node-shape { transform: scale(1.1); }

.node-label {
    font-size: 11px;
    fill: #555;
    opacity: 0;
    transition: opacity 0.3s;
    pointer-events: none;
    text-shadow: 0 0 2px #fff;
}
.node-group.visible .node-label { opacity: 1; } /* Always show label if visible for demo? Or hover? */
/* Let's show labels always for visible nodes but maybe smaller */

.pulse-ring {
    fill: none;
    stroke: #FFD700;
    stroke-width: 2;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0% { transform: scale(0.8); opacity: 0.8; }
    100% { transform: scale(1.6); opacity: 0; }
}

.detail-panel {
    position: absolute;
    bottom: 10px;
    left: 10px;
    right: 10px;
    background: rgba(255, 255, 255, 0.95);
    padding: 15px;
    border-radius: 16px;
    box-shadow: 0 -4px 20px rgba(0,0,0,0.1);
    backdrop-filter: blur(10px);
    z-index: 10;
    animation: slideUp 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.detail-panel h3 { margin: 0 0 5px 0; color: #2E7D32; font-size: 16px; }
.detail-panel p { margin: 10px 0 0 0; color: #555; font-size: 13px; line-height: 1.5; }

.badges { display: flex; gap: 5px; }
.badge { font-size: 10px; padding: 2px 8px; border-radius: 10px; background: #eee; color: #666; }
.badge.kind { background: #E8F5E9; color: #2E7D32; }
.badge.known { background: #FFF8E1; color: #F57F17; }

@keyframes slideUp {
    from { transform: translateY(100%); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}
</style>

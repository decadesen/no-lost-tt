<script setup lang="ts">
import { computed, ref, reactive } from "vue";
import { type AnalysisResult } from "../api/video";
import * as vNG from "v-network-graph";
import { ForceLayout } from "v-network-graph/lib/force-layout"

const props = defineProps<{
    data: AnalysisResult | null;
    mode: 'full' | 'relation';
}>();

// Force Layout instance
const layout = ref<vNG.LayoutHandler>(new ForceLayout({
    positionFixedByDrag: false,
    positionFixedByClickWithAltKey: true,
}));

const selectedNodeId = ref<string | null>(null);

// Transform API data to v-network-graph format
const nodes = computed(() => {
    if (!props.data) return {};
    const n: Record<string, { name: string, type: 'known' | 'new' }> = {};
    
    // Safety check for video_graph
    if (props.data.video_graph && props.data.video_graph.nodes) {
        props.data.video_graph.nodes.forEach(node => {
            const isOverlap = props.data?.analysis?.overlap_nodes?.includes(node.id) || false;
            n[node.id] = {
                name: node.label,
                type: isOverlap ? 'known' : 'new'
            };
        });
    }
    return n;
});

const edges = computed(() => {
    if (!props.data) return {};
    const e: Record<string, { source: string, target: string, label: string }> = {};
    
    // Safety check for video_graph
    if (props.data.video_graph && props.data.video_graph.edges) {
        props.data.video_graph.edges.forEach((edge, index) => {
            const id = `edge${index}`;
            e[id] = {
                source: edge.source,
                target: edge.target,
                label: edge.relation || ''
            };
        });
    }
    return e;
});

const eventHandlers: vNG.EventHandlers = {
    "node:click": ({ node }) => {
        // Toggle selection
        selectedNodeId.value = selectedNodeId.value === node ? null : node;
    },
    // Add touch events for mobile support
    "node:pointerdown": ({ node }) => {
         selectedNodeId.value = selectedNodeId.value === node ? null : node;
    }
};

const configs = reactive(
    vNG.defineConfigs({
        view: {
            layoutHandler: layout.value,
            autoPanAndZoomOnLoad: "fit-content",
        },
        node: {
            selectable: true, // Enable selection
            normal: {
                radius: (node: any) => {
                    if (selectedNodeId.value === node.id) return 40; // Nurtured: big
                    return node.type === 'known' ? 25 : 20;
                },
                color: (node: any) => {
                    // If no selection, show default colors
                    if (!selectedNodeId.value) {
                         return node.type === 'known' ? '#4caf50' : '#2196f3';
                    }
                    
                    // If selected, show "Bloom" color (Gold)
                    if (selectedNodeId.value === node.id) return '#FFD700'; 
                    
                    // Check if neighbor
                    const isNeighbor = Object.values(edges.value).some(edge => 
                        (edge.source === selectedNodeId.value && edge.target === node.id) ||
                        (edge.target === selectedNodeId.value && edge.source === node.id)
                    );
                    
                    if (isNeighbor) return node.type === 'known' ? '#81C784' : '#64B5F6'; // Slightly brighter
                    
                    return '#e0e0e0'; // Dim others
                },
                strokeWidth: (node: any) => selectedNodeId.value === node.id ? 4 : 0,
                strokeColor: '#fff',
            },
            hover: { // Disable hover effects to avoid conflict
                 radius: undefined,
                 color: undefined,
            },
            label: {
                visible: true,
                color: (node: any) => {
                    if (!selectedNodeId.value) return "#000000";
                    if (selectedNodeId.value === node.id) return "#000";
                     // Check neighbor logic again or pass from color function if optimized, but simpler here
                    const isNeighbor = Object.values(edges.value).some(edge => 
                        (edge.source === selectedNodeId.value && edge.target === node.id) ||
                        (edge.target === selectedNodeId.value && edge.source === node.id)
                    );
                    return isNeighbor ? "#333" : "#ccc";
                },
                fontSize: (node: any) => selectedNodeId.value === node.id ? 18 : 14,
            },
        },
        edge: {
            selectable: true,
            normal: {
                width: (edge: any) => {
                    if (!selectedNodeId.value) return 2;
                    const isConnected = edge.source === selectedNodeId.value || edge.target === selectedNodeId.value;
                    return isConnected ? 5 : 1;
                },
                color: (edge: any) => {
                     if (!selectedNodeId.value) return '#999';
                     const isConnected = edge.source === selectedNodeId.value || edge.target === selectedNodeId.value;
                     return isConnected ? '#FFD700' : '#eee'; // Glowing vine vs dim
                },
                dasharray: (edge: any) => {
                     if (selectedNodeId.value && (edge.source === selectedNodeId.value || edge.target === selectedNodeId.value)) {
                         return "0"; // Solid vine
                     }
                     return "0";
                }
            },
            hover: {
                width: undefined,
                color: undefined,
            },
            label: {
                visible: (edge: any) => !selectedNodeId.value || (edge.source === selectedNodeId.value || edge.target === selectedNodeId.value),
                fontSize: 12,
                color: (edge: any) => {
                     if (!selectedNodeId.value) return '#000';
                     const isConnected = edge.source === selectedNodeId.value || edge.target === selectedNodeId.value;
                     return isConnected ? '#000' : '#ddd';
                }
            },
            marker: {
                target: {
                    type: "arrow",
                    width: 4,
                    height: 4,
                }
            }
        }
    })
);

// Watch for data changes to reset selection if needed, though usually fine
</script>

<template>
    <div class="graph-container">
        <v-network-graph
            v-if="data"
            class="graph"
            :nodes="nodes"
            :edges="edges"
            :configs="configs"
            :event-handlers="eventHandlers"
        >
            <template #edge-label="{ edge, ...slotProps }">
                <v-edge-label :text="edge.label" align="center" vertical-align="above" v-bind="slotProps" />
            </template>
            <!-- Define Glow Filter -->
            <template #defs>
                <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
                    <feGaussianBlur stdDeviation="4" result="coloredBlur" />
                    <feMerge>
                        <feMergeNode in="coloredBlur" />
                        <feMergeNode in="SourceGraphic" />
                    </feMerge>
                </filter>
            </template>
            <!-- Apply filter to nodes using CSS class override if v-network-graph supports class prop in node, 
                 but v-network-graph config is JS based. 
                 We can try to use the <style> block to target the selected node if we can add classes dynamically, 
                 OR simpler: use SVG shadow in config? v-network-graph doesn't directly support filters in config easily without CSS.
                 
                 Alternative: Use CSS to target the selected node if we can identify it. 
                 Actually, v-network-graph adds classes like .v-ng-node-selected if we use built-in selection, 
                 but we are doing manual selection logic for custom styling.
                 
                 Let's stick to the color/size changes which are robust. The glow can be added if we could map classes.
            -->
        </v-network-graph>
        <div v-else class="loading">Loading Graph...</div>
        
        <div class="legend" v-if="data">
            <div class="item"><span class="dot known"></span> 已知 (Overlap)</div>
            <div class="item"><span class="dot new"></span> 新知 (New)</div>
            <div class="item"><span class="dot nurtured"></span> 选中 (Nurtured)</div>
        </div>
    </div>
</template>

<style scoped>
.graph-container {
    width: 100%;
    height: 100%;
    position: relative;
    border: 1px solid #eee;
    background: #fff;
}
.graph {
    width: 100%;
    height: 100%;
}
.loading {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100%;
    color: #666;
}
.legend {
    position: absolute;
    top: 10px;
    left: 10px;
    background: rgba(255,255,255,0.95);
    padding: 10px;
    border-radius: 4px;
    font-size: 12px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.item {
    display: flex;
    align-items: center;
    margin-bottom: 5px;
}
.dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-right: 5px;
}
.line {
    width: 20px;
    height: 2px;
    margin-right: 5px;
}
.known { background-color: #4caf50; }
.new { background-color: #2196f3; }
.nurtured { background-color: #FFD700; border: 2px solid #fff; box-shadow: 0 0 5px #FFD700; }
.path { background-color: #666; height: 3px; }

/* Try to apply glow to the specific colors if possible, but JS config is primary */
</style>

<script setup lang="ts">
import { ref, watch } from 'vue';
import VideoFeed from './components/VideoFeed.vue';
import GraphView from './components/GraphView.vue';
import GardenGraph from './components/GardenGraph.vue';
import { analyzeVideo, type AnalysisResult } from './api/video';

const showGraph = ref(false);
const activeTab = ref(0);
const currentVideoId = ref('');
const analysisData = ref<AnalysisResult | null>(null);
const treeData = ref<AnalysisResult | null>(null); // Define treeData
const loading = ref(false);
const currentTime = ref(0);

const openGraph = async (videoId: string) => {
    currentVideoId.value = videoId;
    showGraph.value = true;
    
    // Fetch Analysis
    loading.value = true;
    try {
        analysisData.value = await analyzeVideo(videoId);
        console.log("Analysis Data received:", analysisData.value);
    } catch (e) {
        console.error(e);
    } finally {
        loading.value = false;
    }
};

const updateTime = (time: number) => {
    currentTime.value = time;
};
</script>

<template>
  <div class="app-container">
    <VideoFeed @open-graph="openGraph" @update-time="updateTime" />

    <van-popup v-model:show="showGraph" position="bottom" :style="{ height: '70%' }" round>
        <div class="graph-panel">
            <van-tabs v-model:active="activeTab">
                <van-tab title="当前视频图谱">
                    <div class="graph-content">
                        <!-- Use GardenGraph for current video -->
                        <GardenGraph :data="analysisData" :current-time="currentTime" />
                    </div>
                </van-tab>
                <van-tab title="我的关联">
                    <div class="graph-content">
                        <GraphView :data="treeData" mode="relation" />
                    </div>
                </van-tab>
            </van-tabs>
        </div>
    </van-popup>
  </div>
</template>

<style>
body {
    margin: 0;
    padding: 0;
    overflow: hidden;
}
.graph-panel {
    padding: 10px;
    height: 100%;
}
.graph-content {
    height: 400px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    background: #f5f5f5;
    margin-top: 20px;
    border-radius: 8px;
}
</style>

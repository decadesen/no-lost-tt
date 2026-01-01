<script setup lang="ts">
import { onMounted, ref, watch } from 'vue';
import { useVideoStore } from '../stores/videoStore';
import { storeToRefs } from 'pinia';

const emit = defineEmits(['open-graph', 'update-time']);

const videoStore = useVideoStore();
const { videos, currentVideoIndex } = storeToRefs(videoStore);

const containerRef = ref<HTMLElement | null>(null);
const videoRefs = ref<HTMLVideoElement[]>([]);

const setVideoRef = (el: any, index: number) => {
    if (el) {
        videoRefs.value[index] = el as HTMLVideoElement;
    }
};

onMounted(async () => {
    await videoStore.loadVideos();
    // Auto play first video if refs are ready
    if (videoRefs.value[0]) {
        videoRefs.value[0].play().catch(() => {});
    }
});

watch(currentVideoIndex, (newIndex) => {
    videoRefs.value.forEach((video, index) => {
        if (video) {
            if (index === newIndex) {
                video.play().catch(() => {});
            } else {
                video.pause();
            }
        }
    });
});

const handleScroll = (e: Event) => {
    const target = e.target as HTMLElement;
    const index = Math.round(target.scrollTop / target.clientHeight);
    if (index !== currentVideoIndex.value) {
        currentVideoIndex.value = index;
    }
};

const handleTimeUpdate = (e: Event, index: number) => {
    if (index === currentVideoIndex.value) {
        emit('update-time', (e.target as HTMLVideoElement).currentTime);
    }
};

</script>

<template>
    <div class="video-feed-container" ref="containerRef" @scroll="handleScroll">
        <div v-for="(video, index) in videos" :key="video.id" class="video-item">
            <video 
                class="video-player"
                :src="video.url" 
                controls 
                loop 
                playsinline
                muted
                @timeupdate="(e) => handleTimeUpdate(e, index)"
                :ref="(el) => setVideoRef(el, index)"
            ></video>
            <div class="video-info">
                <h3>{{ video.title }}</h3>
                <p>@{{ video.author }}</p>
                <p>{{ video.description }}</p>
            </div>
            
            <!-- Knowledge Graph Button Placeholder -->
            <div class="kg-button" @click="$emit('open-graph', video.id)">
                <van-icon name="cluster-o" size="30" color="white" />
                <span>知识图谱</span>
            </div>
        </div>
    </div>
</template>

<style scoped>
.video-feed-container {
    height: 100vh;
    width: 100vw;
    overflow-y: scroll;
    scroll-snap-type: y mandatory;
    background-color: black;
}

.video-item {
    height: 100vh;
    width: 100vw;
    scroll-snap-align: start;
    position: relative;
    display: flex;
    justify-content: center;
    align-items: center;
}

.video-player {
    width: 100%;
    height: auto;
    max-height: 100%;
    object-fit: contain;
}

.video-info {
    position: absolute;
    bottom: 80px;
    left: 20px;
    color: white;
    text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
    pointer-events: none;
}

.kg-button {
    position: absolute;
    bottom: 150px;
    right: 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    color: white;
    cursor: pointer;
    background: rgba(0,0,0,0.4);
    padding: 10px;
    border-radius: 50%;
    backdrop-filter: blur(5px);
}

.kg-button span {
    font-size: 10px;
    margin-top: 5px;
}
</style>

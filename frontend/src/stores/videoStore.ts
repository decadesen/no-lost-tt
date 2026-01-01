import { defineStore } from 'pinia';
import { ref } from 'vue';
import { type Video, fetchVideoFeed } from '../api/video';

export const useVideoStore = defineStore('video', () => {
    const videos = ref<Video[]>([]);
    const currentVideoIndex = ref(0);
    const loading = ref(false);

    const loadVideos = async () => {
        if (videos.value.length > 0) return;
        loading.value = true;
        try {
            videos.value = await fetchVideoFeed();
        } catch (error) {
            console.error("Failed to fetch videos", error);
        } finally {
            loading.value = false;
        }
    };

    const nextVideo = () => {
        if (currentVideoIndex.value < videos.value.length - 1) {
            currentVideoIndex.value++;
        }
    };

    const prevVideo = () => {
        if (currentVideoIndex.value > 0) {
            currentVideoIndex.value--;
        }
    };

    return {
        videos,
        currentVideoIndex,
        loading,
        loadVideos,
        nextVideo,
        prevVideo
    };
});

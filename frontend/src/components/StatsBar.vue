<template>
  <!-- Stats items + Coordinates -->
  <div :class="['absolute bottom-4 left-1/2 -translate-x-1/2 z-30 flex items-center gap-0 rounded-2xl border shadow-xl overflow-hidden backdrop-blur-xl max-w-[calc(100vw-1.5rem)]',
                  isDarkMode ? 'bg-zinc-900/80 border-white/10' : 'bg-white/90 border-blue-100']">

    <!-- Stats items -->
    <div v-for="(stat, index) in statItems" :key="stat.label"
         :class="['flex items-center gap-2.5 px-4 py-2.5 transition-all',
                  (index < statItems.length - 1 || mapCoords?.lat)
                    ? (isDarkMode ? 'border-r border-white/10' : 'border-r border-blue-100') : '']">
      <div :class="['w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0', stat.bg]">
        <span class="text-xs">{{ stat.icon }}</span>
      </div>
      <div>
        <div :class="['text-sm font-black leading-none', stat.color]">{{ stat.value }}</div>
        <div :class="['text-[9px] mt-0.5 font-medium', isDarkMode ? 'text-gray-500' : 'text-blue-400']">{{ stat.label }}</div>
      </div>
    </div>

    <!-- Coordinate segment -->
    <div v-if="mapCoords?.lat"
         class="flex items-center gap-1.5 px-4 py-2.5 pointer-events-none">
      <div class="w-7 h-7 rounded-lg bg-teal-500/20 flex items-center justify-center flex-shrink-0">
        <span class="text-xs">🌐</span>
      </div>
      <div>
        <div :class="['text-[11px] font-black font-mono leading-none tabular-nums', isDarkMode ? 'text-teal-300' : 'text-teal-700']">
          {{ mapCoords.lat }}°N &thinsp; {{ mapCoords.lng }}°E
        </div>
        <div :class="['text-[9px] mt-0.5 font-medium', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
          Tọa độ &nbsp;·&nbsp; Z{{ mapCoords.zoom }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted, watch } from 'vue';
import { useCinemaData } from '../composables/useCinemaData';

const props = defineProps({
  isDarkMode: Boolean,
  mapCoords: { type: Object, default: null }, // { lat, lng, zoom }
  refreshKey: { type: Number, default: 0 },
});
const { fetchStats } = useCinemaData();

const stats = ref(null);
let refreshTimer = null;

const loadStats = async () => {
  stats.value = await fetchStats();
};

onMounted(async () => {
  await loadStats();
  // Keep numbers fresh even when data changes outside current panel.
  refreshTimer = setInterval(loadStats, 30000);
});

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer);
});

watch(() => props.refreshKey, () => {
  loadStats();
});

const statItems = computed(() => {
  const s = stats.value;
  return [
    { icon: '🎬', label: 'Rạp chiếu',    value: s?.total_cinemas          ?? '—', color: 'text-blue-400',   bg: 'bg-blue-500/20' },
    { icon: '🎥', label: 'Phim chiếu',   value: s?.total_movies_showing   ?? '—', color: 'text-emerald-400', bg: 'bg-emerald-500/20' },
    { icon: '🕐', label: 'Suất hôm nay', value: s?.total_showtimes_today  ?? '—', color: 'text-purple-400',  bg: 'bg-purple-500/20' },
    { icon: '⭐', label: 'Đánh giá TB',  value: s?.average_rating         ?? '—', color: 'text-yellow-400',  bg: 'bg-yellow-500/20' },
  ];
});
</script>

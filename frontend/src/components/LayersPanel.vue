<template>
  <Transition name="layers-slide">
    <div v-if="show"
         :class="['absolute left-[420px] top-20 z-20 w-72 rounded-2xl border shadow-2xl overflow-hidden',
                  isDarkMode ? 'bg-zinc-900/95 border-white/10 backdrop-blur-md' : 'bg-white/95 border-blue-100 backdrop-blur-md']">

      <!-- Header -->
      <div :class="['flex items-center justify-between px-4 py-3 border-b',
                    isDarkMode ? 'border-white/10' : 'border-blue-100']">
        <div class="flex items-center gap-2">
          <div class="w-7 h-7 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg">
            <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
            </svg>
          </div>
          <span :class="['text-sm font-bold', isDarkMode ? 'text-white' : 'text-blue-900']">Quản lý Layer</span>
        </div>
        <button @click="$emit('close')"
                :class="['p-1.5 rounded-lg transition-all',
                         isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-blue-400 hover:text-blue-700 hover:bg-blue-50']">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Loading bar -->
      <div v-if="isLoadingAny" class="h-0.5 w-full overflow-hidden">
        <div class="h-full bg-gradient-to-r from-emerald-500 via-teal-400 to-emerald-500 animate-loading-bar"></div>
      </div>

      <!-- Layer list -->
      <div class="p-3 space-y-2">

        <!-- Cinema Layer -->
        <LayerItem
          id="layer-cinema"
          layerKey="cinema"
          :isDarkMode="isDarkMode"
          label="Rạp chiếu phim"
          description="31 rạp tại Hà Nội"
          icon="🎬"
          color="#dc2626"
          :active="layers.cinema"
          :loading="false"
          @toggle="toggleLayer('cinema')"
          @layer-action="$emit('layer-action', $event)"
        />

        <!-- Roads Layer -->
        <LayerItem
          id="layer-roads"
          layerKey="roads"
          :isDarkMode="isDarkMode"
          label="Mạng lưới đường bộ"
          :description="roadsDesc"
          icon="🛣️"
          color="#f0c040"
          :active="layers.roads"
          :loading="isLoadingRoads"
          @toggle="toggleLayer('roads')"
          @layer-action="$emit('layer-action', $event)"
        />

        <!-- Road type filter (hiện khi roads bật) -->
        <Transition name="fade">
          <div v-if="layers.roads"
               :class="['ml-4 pl-3 border-l-2 border-white/20 space-y-1']">
            <div class="flex items-center justify-between mb-2">
              <p :class="['text-[10px] font-semibold uppercase tracking-wider',
                          isDarkMode ? 'text-gray-500' : 'text-blue-400']">Lọc loại đường</p>
              <span :class="['text-[9px]', isDarkMode ? 'text-gray-600' : 'text-blue-300']">LOD tự động theo zoom</span>
            </div>
            <div class="grid grid-cols-2 gap-1">
              <button v-for="rt in roadTypes" :key="rt.value"
                      @click="toggleRoadType(rt.value)"
                      class="px-2 py-1 rounded-lg text-[10px] font-bold transition-all border flex items-center gap-1.5"
                      :style="selectedRoadTypes.includes(rt.value)
                        ? { background: rt.color + '33', borderColor: rt.color + '88', color: rt.color }
                        : { borderColor: 'rgba(255,255,255,0.1)', color: 'rgba(150,150,150,0.7)' }">
                <span class="w-2 h-2 rounded-full flex-shrink-0" :style="{ background: rt.color }"></span>
                {{ rt.label }}
              </button>
            </div>
          </div>
        </Transition>

        <!-- Junctions Layer -->
        <LayerItem
          id="layer-junctions"
          layerKey="junctions"
          :isDarkMode="isDarkMode"
          label="Nút giao thông"
          :description="junctionsDesc"
          icon="⬡"
          color="#8b5cf6"
          :active="layers.junctions"
          :loading="isLoadingJunctions"
          @toggle="toggleLayer('junctions')"
          @layer-action="$emit('layer-action', $event)"
        />

      </div>

      <!-- Legend -->
      <div :class="['mx-3 mb-2 p-2.5 rounded-xl text-xs space-y-1.5',
                    isDarkMode ? 'bg-white/5' : 'bg-blue-50']">
        <p :class="['font-bold text-[10px] uppercase tracking-wider mb-2',
                    isDarkMode ? 'text-gray-500' : 'text-blue-400']">Chú giải</p>
        <div v-for="item in legend" :key="item.label" class="flex items-center gap-2">
          <div class="flex-shrink-0" v-html="item.svg"></div>
          <span :class="isDarkMode ? 'text-gray-400' : 'text-blue-600'">{{ item.label }}</span>
        </div>
      </div>

      <!-- Right-click tip -->
      <div class="mx-3 mb-3 px-2.5 py-1.5 rounded-lg bg-white/5 flex items-center gap-1.5">
        <svg class="w-3 h-3 text-gray-500 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span class="text-[10px] text-gray-500">Click phải → xem thuộc tính đối tượng</span>
      </div>

    </div>
  </Transition>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import LayerItem from './LayerItem.vue';

const props = defineProps({
  show: Boolean,
  isDarkMode: Boolean,
  layers: { type: Object, required: true },
  isLoadingRoads: Boolean,
  isLoadingJunctions: Boolean,
  roadsCount: { type: Number, default: 0 },
  junctionsCount: { type: Number, default: 0 },
  selectedRoadTypes: { type: Array, default: () => [] },
});

const emit = defineEmits(['close', 'toggle-layer', 'toggle-road-type', 'layer-action']);

const roadTypes = [
  { value: 'motorway',     label: 'Vành đai/CT',  color: '#ff2d55' },
  { value: 'trunk',        label: 'Vành đai lớn', color: '#ff6b00' },
  { value: 'primary',      label: 'Quốc lộ',      color: '#f0c040' },
  { value: 'secondary',    label: 'Tỉnh lộ',      color: '#2ecc71' },
  { value: 'tertiary',     label: 'Đường nhánh',  color: '#1abc9c' },
  { value: 'residential',  label: 'Dân cư',       color: '#bd93f9' },
  { value: 'service',      label: 'Dịch vụ',      color: '#6272a4' },
  { value: 'unclassified', label: 'Khác',         color: '#6272a4' },
];

const isLoadingAny = computed(() => props.isLoadingRoads || props.isLoadingJunctions);

const roadsDesc = computed(() =>
  props.roadsCount > 0 ? `${props.roadsCount.toLocaleString()} tuyến đường` : 'Đường bộ Hà Nội'
);

const junctionsDesc = computed(() =>
  props.junctionsCount > 0 ? `${props.junctionsCount.toLocaleString()} nút giao` : 'Giao lộ Hà Nội'
);

const legend = [
  {
    label: 'Vành đai / Cao tốc',
    svg: '<svg width="24" height="8"><line x1="0" y1="4" x2="24" y2="4" stroke="#ff2d55" stroke-width="4" stroke-linecap="round"/></svg>'
  },
  {
    label: 'Quốc lộ',
    svg: '<svg width="24" height="8"><line x1="0" y1="4" x2="24" y2="4" stroke="#f0c040" stroke-width="3" stroke-linecap="round"/></svg>'
  },
  {
    label: 'Tỉnh lộ / Đường nhánh',
    svg: '<svg width="24" height="8"><line x1="0" y1="4" x2="24" y2="4" stroke="#2ecc71" stroke-width="2.5" stroke-linecap="round"/></svg>'
  },
  {
    label: 'Đường dân cư',
    svg: '<svg width="24" height="8"><line x1="0" y1="4" x2="24" y2="4" stroke="#bd93f9" stroke-width="1.5" stroke-dasharray="3,2" stroke-linecap="round"/></svg>'
  },
  {
    label: 'Nút giao thông (zoom ≥ 14)',
    svg: '<svg width="10" height="10"><circle cx="5" cy="5" r="4" fill="#8b5cf6" stroke="white" stroke-width="1"/></svg>'
  },
  {
    label: 'Rạp chiếu phim',
    svg: '<svg width="14" height="18"><path d="M7 0C3.13 0 0 3.13 0 7c0 5.25 7 11 7 11S14 12.25 14 7c0-3.87-3.13-7-7-7z" fill="#dc2626"/><circle cx="7" cy="7" r="3" fill="white"/></svg>'
  },
];

const toggleLayer = (name) => emit('toggle-layer', name);
const toggleRoadType = (val) => emit('toggle-road-type', val);
</script>

<style scoped>
.layers-slide-enter-active,
.layers-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.layers-slide-enter-from,
.layers-slide-leave-to {
  opacity: 0;
  transform: translateX(-12px) scale(0.97);
}
.fade-enter-active, .fade-leave-active { transition: all 0.25s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: translateY(-4px); }

@keyframes loading-bar {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(200%); }
}
.animate-loading-bar {
  animation: loading-bar 1.2s ease-in-out infinite;
}
</style>

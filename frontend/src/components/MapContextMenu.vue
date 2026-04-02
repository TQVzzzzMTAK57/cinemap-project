<template>
  <Teleport to="body">
    <!-- Backdrop đóng menu khi click ngoài -->
    <div v-if="show" class="fixed inset-0 z-[9990]" @click="$emit('close')" @contextmenu.prevent="$emit('close')"></div>

    <Transition name="ctx-menu">
      <div v-if="show"
           :style="{ left: `${pos.x}px`, top: `${pos.y}px` }"
         :class="['fixed z-[9999] w-58 rounded-xl border shadow-2xl overflow-hidden select-none backdrop-blur-xl',
            isDarkMode ? 'bg-zinc-950/98 border-white/10' : 'bg-white border-gray-300']"
           style="min-width: 220px;"
           @click.stop>

        <!-- Header: tên feature hoặc tọa độ -->
        <div :class="['px-3 py-2 border-b', isDarkMode ? 'border-white/10' : 'border-gray-200']"
             :style="{ borderLeftColor: featureColor, borderLeftWidth: '3px' }">
          <p :class="['text-[11px] font-bold truncate', isDarkMode ? 'text-white' : 'text-gray-900']">{{ headerTitle }}</p>
          <p :class="['text-[10px] mt-0.5 font-mono', isDarkMode ? 'text-gray-500' : 'text-gray-500']">{{ headerSub }}</p>
        </div>

        <!-- Menu items -->
        <div class="py-1">

          <!-- Items cho feature GIS -->
          <template v-if="feature">
            <!-- Xem thuộc tính -->
                <button :class="['ctx-btn', isDarkMode ? 'text-emerald-400 hover:bg-emerald-500/15 hover:text-emerald-300' : 'text-emerald-600 hover:bg-emerald-50 hover:text-emerald-700']"
                    @click="doAction('attributes')">
              <span class="ctx-icon">📋</span>
              <span class="flex-1">Xem bảng thuộc tính</span>
              <span class="ctx-kbd">Alt+A</span>
            </button>

            <!-- Zoom đến đối tượng -->
            <button :class="ctxBtnClass" @click="doAction('zoom-to')">
              <span class="ctx-icon">🔍</span>
              <span class="flex-1">Zoom đến đối tượng</span>
            </button>

            <!-- Sao chép tên -->
            <button :class="[ctxBtnClass, !featureName ? 'opacity-40 cursor-not-allowed' : '']"
                    @click="featureName && copyText(featureName)">
              <span class="ctx-icon">📝</span>
              <span class="flex-1">Sao chép tên đường</span>
            </button>

            <div :class="['h-px my-1 mx-2', isDarkMode ? 'bg-white/8' : 'bg-gray-200']"></div>
          </template>

          <!-- Items chung (luôn có) -->
          <button :class="ctxBtnClass" @click="copyCoords">
            <span class="ctx-icon">📍</span>
            <span class="flex-1">Sao chép tọa độ</span>
          </button>

          <button :class="ctxBtnClass" @click="doAction('zoom-here')">
            <span class="ctx-icon">🗺️</span>
            <span class="flex-1">Zoom vào vị trí này</span>
          </button>

          <div :class="['h-px my-1 mx-2', isDarkMode ? 'bg-white/8' : 'bg-gray-200']"></div>

          <button :class="['ctx-btn', isDarkMode ? 'text-gray-500 hover:bg-white/5 hover:text-gray-400' : 'text-gray-500 hover:bg-gray-100 hover:text-gray-700']"
                  @click="$emit('close')">
            <span class="ctx-icon">✖</span>
            <span class="flex-1">Đóng</span>
          </button>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  show: Boolean,
  isDarkMode: { type: Boolean, default: true },
  feature: Object,      // OL Feature | null
  pos: { type: Object, default: () => ({ x: 0, y: 0 }) },
  coords: { type: Array, default: () => [0, 0] },  // [lon, lat]
});
const emit = defineEmits(['close', 'action']);

const FCLASS_LABELS = {
  motorway: 'Đường cao tốc / Vành đai',
  trunk: 'Vành đai lớn',
  primary: 'Quốc lộ',
  secondary: 'Tỉnh lộ',
  tertiary: 'Đường nhánh cấp 3',
  residential: 'Đường dân sinh',
  service: 'Đường dịch vụ',
  unclassified: 'Đường chưa phân loại',
  footway: 'Đường đi bộ',
  cycleway: 'Làn xe đạp',
};
const FCLASS_COLORS = {
  motorway: '#ff2d55', trunk: '#ff6b00', primary: '#f0c040',
  secondary: '#2ecc71', tertiary: '#1abc9c', residential: '#bd93f9',
  default: '#6272a4',
};

const featureName = computed(() => {
  if (!props.feature) return null;
  const n = props.feature.get('name');
  return n && n.trim() ? n : null;
});

const featureColor = computed(() => {
  if (!props.feature) return '#4b5563';
  const fc = props.feature.get('fclass');
  return fc ? (FCLASS_COLORS[fc] || FCLASS_COLORS.default) : '#8b5cf6';
});

const headerTitle = computed(() => {
  if (!props.feature) return 'Bản đồ';
  return featureName.value || '(Không có tên)';
});

const headerSub = computed(() => {
  if (!props.feature) {
    const [lon, lat] = props.coords;
    return `${lat.toFixed(5)}°N, ${lon.toFixed(5)}°E`;
  }
  const fc = props.feature.get('fclass');
  return FCLASS_LABELS[fc] || fc || 'Nút giao thông';
});

const ctxBtnClass = computed(() => [
  'ctx-btn',
  props.isDarkMode ? 'text-gray-300 hover:bg-white/10 hover:text-white' : 'text-gray-700 hover:bg-gray-100 hover:text-gray-900',
]);

const doAction = (action) => {
  emit('action', action);
};

const copyText = async (text) => {
  try { await navigator.clipboard.writeText(text || ''); } catch (_) { /**/ }
  emit('close');
};

const copyCoords = () => {
  const [lon, lat] = props.coords;
  copyText(`${lat.toFixed(6)}, ${lon.toFixed(6)}`);
};
</script>

<style scoped>
.ctx-btn {
  @apply w-full flex items-center gap-2.5 px-3 py-1.5 text-xs transition-all text-left;
}
.ctx-icon { @apply text-sm w-5 text-center flex-shrink-0; }
.ctx-kbd  { @apply text-[9px] text-gray-500 font-mono; }

.ctx-menu-enter-active { transition: all 0.15s cubic-bezier(0.2, 0, 0, 1.2); }
.ctx-menu-leave-active { transition: all 0.1s ease-in; }
.ctx-menu-enter-from  { opacity: 0; transform: scale(0.92) translateY(-6px); }
.ctx-menu-leave-to    { opacity: 0; transform: scale(0.95); }
</style>

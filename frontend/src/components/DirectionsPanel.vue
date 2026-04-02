<template>
  <Transition name="dir-panel">
    <div v-if="directions"
         ref="panelEl"
         class="fixed z-[9950] rounded-2xl border shadow-2xl overflow-hidden bg-zinc-950/98 border-white/10 backdrop-blur-xl select-none"
         :style="panelStyle"
         @mousedown="onDragStart"
         @touchstart.passive="onTouchStart">

      <!-- ── Header (drag handle) ── -->
      <div class="drag-handle-zone px-4 py-3 bg-blue-600/20 border-b border-blue-500/30 flex items-center gap-3"
           :style="{ cursor: isDragging ? 'grabbing' : 'grab' }">
        <div class="w-9 h-9 rounded-xl bg-blue-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-blue-600/30 pointer-events-none">
          <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
          </svg>
        </div>
        <div class="flex-1 min-w-0 pointer-events-none">
          <h3 class="text-sm font-bold text-white truncate">{{ cinemaName }}</h3>
          <div class="flex items-center gap-2 mt-0.5">
            <span class="text-blue-300 text-xs font-bold">🛣️ {{ directions.distKm }} km</span>
            <span class="text-gray-500 text-[10px]">·</span>
            <span class="text-blue-300 text-xs font-medium">⏱ ~{{ directions.durationMin }} phút</span>
            <span class="ml-1 text-[9px] px-1.5 py-0.5 rounded bg-emerald-600/30 text-emerald-400 font-bold">ĐƯỜNG ĐI</span>
          </div>
        </div>
        <!-- Transport mode selector -->
        <div class="flex items-center gap-0.5 bg-white/5 rounded-lg p-0.5 flex-shrink-0" @mousedown.stop>
          <button v-for="m in transportModes" :key="m.id"
                  @click.stop="$emit('change-transport', m.id)"
                  :title="m.label"
                  class="w-7 h-7 rounded-md flex items-center justify-center text-xs transition-all"
                  :class="transport === m.id ? 'bg-blue-600 text-white shadow-sm' : 'text-gray-400 hover:text-white hover:bg-white/10'"
                  style="cursor:pointer;">
            {{ m.icon }}
          </button>
        </div>
        <!-- Drag dots hint -->
        <div class="flex flex-col gap-0.5 px-1 opacity-25 pointer-events-none">
          <div v-for="i in 3" :key="i" class="flex gap-0.5">
            <span v-for="j in 2" :key="j" class="w-1 h-1 rounded-full bg-white inline-block"></span>
          </div>
        </div>
        <button @click.stop="$emit('close')" @mousedown.stop
                class="p-1.5 rounded-lg text-gray-500 hover:text-white hover:bg-white/10 transition-all flex-shrink-0"
                style="cursor: pointer;">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- ── Steps list ── -->
      <div class="overflow-y-auto dir-scroll" style="max-height: 50vh;" @mousedown.stop @wheel.stop>
        <div class="py-2">
          <div v-for="(step, idx) in filteredSteps" :key="idx"
               class="flex items-start gap-3 px-3 py-2 hover:bg-white/5 transition-all"
               :class="idx === filteredSteps.length - 1 ? 'pb-3' : ''">

            <div class="flex flex-col items-center flex-shrink-0" style="margin-top:1px;">
              <div class="w-8 h-8 rounded-full flex items-center justify-center text-sm flex-shrink-0"
                   :class="stepBgClass(step)">{{ stepIcon(step) }}</div>
              <div v-if="idx < filteredSteps.length - 1"
                   class="w-0.5 flex-1 mt-1 min-h-[16px]"
                   :class="idx < filteredSteps.length - 2 ? 'bg-white/15' : 'bg-emerald-500/40'"></div>
            </div>

            <div class="flex-1 min-w-0 pt-0.5">
              <p class="text-xs font-semibold text-white leading-snug">
                {{ stepInstruction(step) }}<span v-if="step.name" class="text-blue-300">{{ step.name }}</span>
              </p>
              <div class="flex items-center gap-2 mt-1">
                <span class="text-[10px] text-gray-500">{{ formatDist(step.distance) }}</span>
                <span v-if="step.duration > 5" class="text-[10px] text-gray-600">· ~{{ formatTime(step.duration) }}</span>
              </div>
            </div>
            <span class="text-[9px] text-gray-700 flex-shrink-0 mt-2 font-mono">{{ idx + 1 }}</span>
          </div>
        </div>
      </div>

      <!-- ── Footer ── -->
      <div class="px-4 py-2.5 border-t border-white/10 flex items-center justify-between" @mousedown.stop>
        <span class="text-[10px] text-gray-500">{{ filteredSteps.length }} bước · Khoảng cách đường đi</span>
        <button @click.stop="$emit('clear')"
                class="text-[10px] text-red-400 hover:text-red-300 font-semibold px-2 py-1 rounded hover:bg-red-500/10 transition-all"
                style="cursor:pointer;">Xóa đường</button>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { computed, ref, watch, onUnmounted } from 'vue';

const props = defineProps({
  directions: Object,
  cinemaName: String,
  transport: { type: String, default: 'driving' },
});
defineEmits(['close', 'clear', 'change-transport']);

const transportModes = [
  { id: 'driving',  icon: '🚗', label: 'Ô tô' },
  { id: 'cycling',  icon: '🏍️', label: 'Xe máy / xuạ' },
  { id: 'walking',  icon: '🚶', label: 'Đi bộ' },
];

// ── Drag state ─────────────────────────────────────────────────
const panelEl    = ref(null);
const isDragging = ref(false);
const pos        = ref({ x: null, y: null }); // null = default center-bottom
let   offset     = { x: 0, y: 0 };

const panelStyle = computed(() => {
  const base = {
    width: '360px',
    maxWidth: 'calc(100vw - 40px)',
    boxShadow: isDragging.value ? '0 30px 70px rgba(0,0,0,0.65)' : '',
    transition: isDragging.value ? 'none' : 'box-shadow 0.2s',
  };
  if (pos.value.x === null) {
    return { ...base, bottom: '80px', left: '50%', transform: 'translateX(-50%)' };
  }
  return { ...base, top: pos.value.y + 'px', left: pos.value.x + 'px', bottom: 'auto', transform: 'none' };
});

// Mouse drag
const onDragStart = (e) => {
  const header = panelEl.value?.querySelector('[data-drag-handle]');
  if (!header?.contains(e.target) && e.target.closest('[data-drag-handle]') === null) {
    // Only header region initiates drag
    if (!e.target.closest('.drag-handle-zone')) return;
  }
  if (e.button !== 0) return;
  startDrag(e.clientX, e.clientY);
  window.addEventListener('mousemove', onMouseMove);
  window.addEventListener('mouseup', onMouseUp);
  e.preventDefault();
};

const onMouseMove = (e) => move(e.clientX, e.clientY);
const onMouseUp   = ()  => {
  isDragging.value = false;
  window.removeEventListener('mousemove', onMouseMove);
  window.removeEventListener('mouseup',   onMouseUp);
};

// Touch drag
const onTouchStart = (e) => {
  if (!e.target.closest('.drag-handle-zone')) return;
  const t = e.touches[0];
  startDrag(t.clientX, t.clientY);
  window.addEventListener('touchmove', onTouchMove, { passive: false });
  window.addEventListener('touchend',  onTouchEnd);
};
const onTouchMove = (e) => { e.preventDefault(); move(e.touches[0].clientX, e.touches[0].clientY); };
const onTouchEnd  = ()  => {
  isDragging.value = false;
  window.removeEventListener('touchmove', onTouchMove);
  window.removeEventListener('touchend',  onTouchEnd);
};

// Common helpers
const startDrag = (cx, cy) => {
  isDragging.value = true;
  const rect = panelEl.value?.getBoundingClientRect() ?? { left: 0, top: 0 };
  offset.x = cx - rect.left;
  offset.y = cy - rect.top;
  if (pos.value.x === null) pos.value = { x: rect.left, y: rect.top };
};

const move = (cx, cy) => {
  if (!isDragging.value) return;
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const pw = panelEl.value?.offsetWidth  || 360;
  const ph = panelEl.value?.offsetHeight || 300;
  pos.value = {
    x: Math.max(0, Math.min(cx - offset.x, vw - pw)),
    y: Math.max(0, Math.min(cy - offset.y, vh - ph)),
  };
};

// Reset when panel hidden
watch(() => props.directions, (v) => { if (!v) pos.value = { x: null, y: null }; });
onUnmounted(() => { onMouseUp(); onTouchEnd(); });

// ── Steps ──────────────────────────────────────────────────────
const filteredSteps = computed(() =>
  (props.directions?.steps ?? []).filter(s => s.type === 'arrive' || s.type === 'depart' || s.distance > 0)
);

const stepIcon = (step) => {
  if (step.type === 'depart')  return '📍';
  if (step.type === 'arrive')  return '🎬';
  if (step.type === 'roundabout' || step.type === 'rotary') return '🔄';
  if (step.type === 'merge')   return '⬆️';
  if (step.type === 'fork' || step.type === 'on ramp')  return '↗️';
  if (step.type === 'off ramp') return '↘️';
  const m = step.modifier;
  const MAP = { uturn:'↩️','sharp right':'↪️', right:'➡️','slight right':'↗️', straight:'⬆️','slight left':'↖️', left:'⬅️','sharp left':'↩️' };
  return MAP[m] ?? '⬆️';
};

const stepBgClass = (step) => {
  if (step.type === 'depart') return 'bg-blue-600';
  if (step.type === 'arrive') return 'bg-emerald-600';
  const m = step.modifier;
  if (m === 'uturn') return 'bg-red-600/80';
  if (m === 'right' || m === 'sharp right') return 'bg-amber-600/80';
  if (m === 'left'  || m === 'sharp left')  return 'bg-purple-600/80';
  return 'bg-white/10';
};

const MODIFIER_VI = { uturn:'Quay đầu xe','sharp right':'Rẽ phải gấp vào', right:'Rẽ phải vào','slight right':'Rẽ nhẹ phải vào', straight:'Đi thẳng','slight left':'Rẽ nhẹ trái vào', left:'Rẽ trái vào','sharp left':'Rẽ trái gấp vào' };
const TYPE_VI     = { depart:'Xuất phát', arrive:'Đến nơi!', merge:'Nhập làn vào','on ramp':'Lên đường vào','off ramp':'Ra đường vào', fork:'Rẽ vào','end of road':'Cuối đường, rẽ vào', roundabout:'Vào vòng xuyến, ra ở', rotary:'Vào vòng xuyến lớn, ra ở','roundabout turn':'Đi trong vòng xuyến, rẽ vào' };

const stepInstruction = (step) => {
  if (step.type === 'depart') return step.name ? 'Xuất phát theo ' : 'Xuất phát · ';
  if (step.type === 'arrive') return props.cinemaName ? 'Đến nơi — ' : 'Đã đến đích 🎉';
  const t = TYPE_VI[step.type] || '';
  const m = MODIFIER_VI[step.modifier] || 'Đi thẳng';
  if (t) return step.name ? `${t} ` : t;
  return step.name ? `${m} ` : `${m} · `;
};

const formatDist = (m) => !m ? '' : m >= 1000 ? `${(m/1000).toFixed(1)} km` : `${Math.round(m)} m`;
const formatTime = (s) => !s ? '' : s < 60 ? `${Math.round(s)}s` : `${Math.round(s/60)} phút`;
</script>

<style scoped>
/* Drag handle zone = header area */
.drag-handle-zone { user-select: none; }

.dir-panel-enter-active { transition: all 0.3s cubic-bezier(0.2,0,0,1.1); }
.dir-panel-leave-active { transition: all 0.2s ease-in; }
.dir-panel-enter-from   { opacity: 0; transform: translateY(16px) scale(0.97); }
.dir-panel-leave-to     { opacity: 0; transform: translateY(8px) scale(0.97); }

.dir-scroll::-webkit-scrollbar       { width: 3px; }
.dir-scroll::-webkit-scrollbar-track { background: transparent; }
.dir-scroll::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 4px; }
.dir-scroll::-webkit-scrollbar-thumb:hover { background: rgba(59,130,246,0.4); }
</style>

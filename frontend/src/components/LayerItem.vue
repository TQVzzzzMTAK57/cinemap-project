<template>
  <div :class="['rounded-xl border p-3 transition-all duration-200 select-none relative',
               isDarkMode
                 ? (active ? 'bg-white/8 border-white/15 shadow-sm' : 'border-white/8 hover:border-white/15 hover:bg-white/5')
                 : (active ? 'bg-blue-50 border-blue-200 shadow-sm' : 'border-blue-100 hover:border-blue-200 hover:bg-blue-50/50')]"
       @click="$emit('toggle')"
       @contextmenu.prevent.stop="onRightClick">

    <div class="flex items-center gap-3">
      <!-- Icon -->
      <div class="w-9 h-9 rounded-xl flex items-center justify-center text-base flex-shrink-0 transition-all"
           :style="active ? `background: ${color}22; border: 1.5px solid ${color}55;` : ''">
        <span>{{ icon }}</span>
      </div>

      <!-- Info -->
      <div class="flex-1 min-w-0">
        <div class="flex items-center gap-2">
          <span :class="['text-sm font-semibold', isDarkMode ? 'text-white' : 'text-blue-900']">{{ label }}</span>
          <span v-if="loading"
                class="inline-flex items-center gap-1 text-[10px] font-medium px-1.5 py-0.5 rounded-full bg-amber-500/20 text-amber-400">
            <svg class="w-2.5 h-2.5 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
            </svg>
            Đang tải
          </span>
        </div>
        <p :class="['text-[11px] mt-0.5 truncate', isDarkMode ? 'text-gray-500' : 'text-blue-400']">{{ description }}</p>
      </div>

      <!-- Toggle Switch -->
      <div @click.stop="$emit('toggle')"
           :class="['relative flex-shrink-0 w-10 h-5.5 rounded-full transition-all duration-300 border cursor-pointer',
                    active ? 'bg-gradient-to-r from-emerald-500 to-teal-500 border-emerald-500' : (isDarkMode ? 'bg-white/10 border-white/20' : 'bg-blue-100 border-blue-200')]"
           style="height: 22px; width: 40px;">
        <div :class="['absolute top-0.5 w-4 h-4 rounded-full bg-white shadow-md transition-all duration-300',
                      active ? 'left-[22px]' : 'left-0.5']">
        </div>
      </div>
    </div>

    <!-- Context Menu Inline (xuất hiện ngay trong item) -->
    <Teleport to="body">
      <div v-if="showCtxMenu" class="fixed inset-0 z-[9990]"
           @click="showCtxMenu = false"
           @contextmenu.prevent="showCtxMenu = false"></div>
      <Transition name="ctx-layer">
        <div v-if="showCtxMenu"
             :style="{ left: `${ctxPos.x}px`, top: `${ctxPos.y}px` }"
             class="fixed z-[9999] w-52 rounded-xl border shadow-2xl overflow-hidden bg-zinc-950/98 border-white/10 backdrop-blur-xl"
             @click.stop>

          <!-- Header -->
          <div class="px-3 py-2 border-b border-white/10"
               :style="{ borderLeftColor: color, borderLeftWidth: '3px' }">
            <p class="text-[11px] font-bold text-white">{{ label }}</p>
            <p class="text-[10px] text-gray-500">{{ description }}</p>
          </div>

          <!-- Actions -->
          <div class="py-1">
            <button class="w-full flex items-center gap-2.5 px-3 py-1.5 text-xs text-emerald-400 hover:bg-emerald-500/15 hover:text-emerald-300 transition-all text-left font-medium"
                    @click="doAction('attribute-table')">
              <span class="text-sm w-5 text-center">📋</span>
              <span class="flex-1">Bảng thuộc tính</span>
              <span class="text-[9px] text-gray-600 font-mono">Ctrl+T</span>
            </button>

            <button class="w-full flex items-center gap-2.5 px-3 py-1.5 text-xs text-gray-300 hover:bg-white/10 hover:text-white transition-all text-left"
                    @click="doAction('toggle')">
              <span class="text-sm w-5 text-center">{{ active ? '👁️' : '🚫' }}</span>
              <span class="flex-1">{{ active ? 'Ẩn layer' : 'Hiện layer' }}</span>
            </button>

            <button v-if="active"
                    class="w-full flex items-center gap-2.5 px-3 py-1.5 text-xs text-gray-300 hover:bg-white/10 hover:text-white transition-all text-left"
                    @click="doAction('zoom-layer')">
              <span class="text-sm w-5 text-center">🔍</span>
              <span class="flex-1">Zoom đến layer</span>
            </button>

            <div class="h-px bg-white/8 my-1 mx-2"></div>

            <button class="w-full flex items-center gap-2.5 px-3 py-1.5 text-xs text-gray-500 hover:bg-white/5 hover:text-gray-400 transition-all text-left"
                    @click="showCtxMenu = false">
              <span class="text-sm w-5 text-center">✖</span>
              <span>Đóng</span>
            </button>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const props = defineProps({
  isDarkMode: Boolean,
  label: String,
  description: String,
  icon: String,
  color: { type: String, default: '#3b82f6' },
  active: Boolean,
  loading: Boolean,
  layerKey: String,   // 'roads' | 'junctions' | 'cinema'
});
const emit = defineEmits(['toggle', 'layer-action']);

const showCtxMenu = ref(false);
const ctxPos = ref({ x: 0, y: 0 });

const onRightClick = (e) => {
  e.preventDefault();
  let x = e.clientX + 4;
  let y = e.clientY + 4;
  if (x + 220 > window.innerWidth)  x = e.clientX - 224;
  if (y + 200 > window.innerHeight) y = e.clientY - 204;
  ctxPos.value = { x, y };
  showCtxMenu.value = true;
};

const doAction = (action) => {
  showCtxMenu.value = false;
  if (action === 'toggle') {
    emit('toggle');
    return;
  }
  emit('layer-action', { action, layerKey: props.layerKey });
};
</script>

<style scoped>
.ctx-layer-enter-active { transition: all 0.15s cubic-bezier(0.2, 0, 0, 1.2); }
.ctx-layer-leave-active { transition: all 0.1s ease-in; }
.ctx-layer-enter-from  { opacity: 0; transform: scale(0.92) translateY(-6px); }
.ctx-layer-leave-to    { opacity: 0; transform: scale(0.95); }
</style>

<template>
  <teleport to="body">
    <div class="fixed bottom-6 right-6 z-[9999] flex flex-col gap-2.5 pointer-events-none" style="max-width: 360px;">
      <transition-group name="toast" tag="div" class="flex flex-col gap-2.5">
        <div
          v-for="toast in toasts"
          :key="toast.id"
          :class="['pointer-events-auto flex items-start gap-3 px-4 py-3.5 rounded-2xl shadow-2xl border backdrop-blur-xl transition-all duration-300', toastClass(toast.type)]"
        >
          <!-- Icon -->
          <div :class="['flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center mt-0.5', iconBgClass(toast.type)]">
            <svg v-if="toast.type === 'success'" class="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/>
            </svg>
            <svg v-else-if="toast.type === 'error'" class="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M6 18L18 6M6 6l12 12"/>
            </svg>
            <svg v-else-if="toast.type === 'warning'" class="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/>
            </svg>
            <svg v-else class="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
          </div>
          <!-- Message -->
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold leading-snug" :class="textClass(toast.type)">{{ toast.message }}</p>
          </div>
          <!-- Close -->
          <button @click="removeToast(toast.id)" class="flex-shrink-0 opacity-50 hover:opacity-100 transition-opacity mt-0.5">
            <svg class="w-4 h-4" :class="textClass(toast.type)" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
            </svg>
          </button>
        </div>
      </transition-group>
    </div>
  </teleport>
</template>

<script setup>
import { ref } from 'vue';

const toasts = ref([]);
let nextId = 0;

const toastClass = (type) => {
  const base = 'shadow-2xl';
  switch (type) {
    case 'success': return `${base} bg-emerald-950/90 border-emerald-500/30`;
    case 'error':   return `${base} bg-red-950/90 border-red-500/30`;
    case 'warning': return `${base} bg-amber-950/90 border-amber-500/30`;
    default:        return `${base} bg-zinc-900/90 border-white/10`;
  }
};

const iconBgClass = (type) => {
  switch (type) {
    case 'success': return 'bg-emerald-500';
    case 'error':   return 'bg-red-500';
    case 'warning': return 'bg-amber-500';
    default:        return 'bg-blue-500';
  }
};

const textClass = (type) => {
  switch (type) {
    case 'success': return 'text-emerald-100';
    case 'error':   return 'text-red-100';
    case 'warning': return 'text-amber-100';
    default:        return 'text-white';
  }
};

const addToast = (message, type = 'info', duration = 3500) => {
  const id = nextId++;
  toasts.value.push({ id, message, type });
  setTimeout(() => removeToast(id), duration);
};

const removeToast = (id) => {
  const idx = toasts.value.findIndex(t => t.id === id);
  if (idx > -1) toasts.value.splice(idx, 1);
};

defineExpose({ addToast });
</script>

<style scoped>
.toast-enter-active {
  transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.toast-leave-active {
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}
.toast-enter-from {
  opacity: 0;
  transform: translateX(100%) scale(0.85);
}
.toast-leave-to {
  opacity: 0;
  transform: translateX(40px) scale(0.9);
}
</style>

<template>
  <div v-if="showDialog" class="fixed inset-0 bg-blue-950/40 backdrop-blur-sm z-50 flex items-center justify-center" @click.self="$emit('close')">
    <div :class="['border rounded-2xl p-6 w-96 shadow-2xl',
                   isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-blue-200 shadow-blue-200/60']">
      <!-- Header -->
      <div class="flex items-center gap-3 mb-5">
        <div :class="['w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0',
                       isDarkMode ? 'bg-blue-600/20' : 'bg-blue-100']">
          <svg :class="['w-5 h-5', isDarkMode ? 'text-blue-400' : 'text-blue-600']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
          </svg>
        </div>
        <div>
          <h3 :class="['text-lg font-bold', isDarkMode ? 'text-white' : 'text-blue-900']">Bán kính tùy chỉnh</h3>
          <p :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-blue-400']">Lọc rạp trong phạm vi bán kính</p>
        </div>
      </div>

      <!-- Quick Options -->
      <div class="mb-4">
        <p :class="['text-xs font-semibold mb-2', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Chọn nhanh</p>
        <div class="flex gap-2">
          <button v-for="q in [0.5, 1, 1.5, 2]" :key="q"
                  @click="localRadius = q.toString()"
                  :class="['flex-1 py-2 rounded-lg text-xs font-bold border transition-all',
                           localRadius == q 
                             ? (isDarkMode ? 'bg-blue-600 border-blue-500 text-white' : 'bg-blue-600 border-blue-500 text-white')
                             : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10 hover:text-white' : 'bg-blue-50 border-blue-200 text-blue-600 hover:bg-blue-100')]">
            {{ q }}km
          </button>
        </div>
      </div>

      <div class="mb-5">
        <label :class="['text-sm mb-2 block font-semibold', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Hoặc nhập thủ công (km)</label>
        <div class="relative">
          <input 
            v-model="localRadius"
            type="number"
            step="0.1"
            min="0.1"
            max="50"
            placeholder="Ví dụ: 2.5"
            :class="['w-full border rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500/50 font-medium pr-12',
                     isDarkMode 
                       ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:border-blue-500/50' 
                       : 'bg-blue-50 border-blue-200 text-blue-900 placeholder-blue-300 focus:border-blue-500']"
            @keyup.enter="applyRadius"
          />
          <span :class="['absolute right-4 top-1/2 -translate-y-1/2 text-sm font-bold', isDarkMode ? 'text-gray-500' : 'text-blue-400']">km</span>
        </div>
        <p :class="['text-xs mt-2', isDarkMode ? 'text-gray-500' : 'text-blue-400']">Nhập số từ 0.1 đến 50 km</p>
      </div>

      <div class="flex gap-3">
        <button 
          @click="applyRadius"
          :class="['flex-1 font-bold py-3 rounded-xl transition-all shadow-md',
                   isDarkMode 
                     ? 'bg-blue-600 hover:bg-blue-700 text-white shadow-blue-600/20' 
                     : 'bg-blue-600 hover:bg-blue-700 text-white shadow-blue-200']"
        >
          Áp dụng
        </button>
        <button 
          @click="close"
          :class="['flex-1 font-bold py-3 rounded-xl transition-all border',
                   isDarkMode 
                     ? 'bg-white/5 hover:bg-white/10 border-white/10 text-white' 
                     : 'bg-white hover:bg-blue-50 border-blue-200 hover:border-blue-400 text-blue-700']"
        >
          Hủy
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { useToast } from '../composables/useToast';

const { warning: toastWarning } = useToast();

const props = defineProps({
  showDialog: Boolean,
  isDarkMode: Boolean
});

const emit = defineEmits(['close', 'apply']);

const localRadius = ref('');

const applyRadius = () => {
  const radius = parseFloat(localRadius.value);
  if (isNaN(radius) || radius <= 0) {
    toastWarning('Vui lòng nhập bán kính hợp lệ (số dương)');
    return;
  }
  if (radius > 50) {
    toastWarning('Bán kính không nên vượt quá 50km');
    return;
  }
  
  emit('apply', radius);
  close();
};

const close = () => {
  localRadius.value = '';
  emit('close');
};

watch(() => props.showDialog, (newVal) => {
  if (!newVal) {
    localRadius.value = '';
  }
});
</script>

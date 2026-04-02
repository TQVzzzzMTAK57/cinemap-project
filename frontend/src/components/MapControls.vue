<template>
  <div :class="['absolute z-20 flex flex-col transition-all duration-300', selectedCinema ? 'right-[420px]' : 'right-6']"
       style="top: calc(4rem + 12px);">
    <!-- Controls Group -->
    <div class="flex flex-col gap-1.5">
      <!-- Location Button -->
      <button 
        @click="$emit('getUserLocation')" 
        :class="['group p-3 rounded-xl border transition-all shadow-lg flex items-center justify-center relative overflow-hidden',
                 userLocation 
                   ? 'bg-blue-600 border-blue-500 hover:bg-blue-700 text-white shadow-blue-500/40' 
                   : (isDarkMode 
                       ? 'bg-zinc-900/90 border-white/10 hover:bg-zinc-800 hover:border-white/20 text-white backdrop-blur-md' 
                       : 'bg-white border-blue-200 text-blue-600 hover:bg-blue-50 hover:border-blue-300 shadow-blue-100/80')]"
        title="Vị trí hiện tại"
      >
        <!-- Pulse ring when active -->
        <span v-if="userLocation" class="absolute inset-0 rounded-xl bg-blue-400 animate-ping opacity-20"></span>
        <svg class="w-5 h-5 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"></path>
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"></path>
        </svg>
      </button>

      <!-- Divider -->
      <div :class="['h-px mx-1.5', isDarkMode ? 'bg-white/10' : 'bg-blue-100']"></div>

      <!-- Zoom In -->
      <button 
        @click="$emit('zoomIn')" 
        :class="['p-3 rounded-xl border transition-all font-bold shadow-lg flex items-center justify-center',
                 isDarkMode 
                   ? 'bg-zinc-900/90 border-white/10 text-white hover:bg-zinc-800 hover:border-white/20 backdrop-blur-md' 
                   : 'bg-white border-blue-200 text-blue-700 hover:bg-blue-50 hover:border-blue-300 shadow-blue-100/80']"
        title="Phóng to"
      >
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
        </svg>
      </button>

      <!-- Zoom Out -->
      <button 
        @click="$emit('zoomOut')" 
        :class="['p-3 rounded-xl border transition-all font-bold shadow-lg flex items-center justify-center',
                 isDarkMode 
                   ? 'bg-zinc-900/90 border-white/10 text-white hover:bg-zinc-800 hover:border-white/20 backdrop-blur-md' 
                   : 'bg-white border-blue-200 text-blue-700 hover:bg-blue-50 hover:border-blue-300 shadow-blue-100/80']"
        title="Thu nhỏ"
      >
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M20 12H4"></path>
        </svg>
      </button>

      <!-- Divider -->
      <div :class="['h-px mx-1.5', isDarkMode ? 'bg-white/10' : 'bg-blue-100']"></div>

      <!-- Clear Route Button -->
      <button 
        @click="$emit('clearRoute')"
        :class="['p-3 rounded-xl border transition-all shadow-lg flex items-center justify-center',
                  isDarkMode 
                    ? 'bg-zinc-900/90 border-white/10 text-gray-400 hover:bg-red-950/80 hover:border-red-500/30 hover:text-red-400 backdrop-blur-md' 
                    : 'bg-white border-blue-200 text-blue-400 hover:bg-red-50 hover:border-red-200 hover:text-red-500 shadow-blue-100/80']"
        title="Xóa đường đi"
      >
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  selectedCinema: Object,
  userLocation: Object,
  isDarkMode: Boolean
});

defineEmits(['getUserLocation', 'zoomIn', 'zoomOut', 'clearRoute']);
</script>

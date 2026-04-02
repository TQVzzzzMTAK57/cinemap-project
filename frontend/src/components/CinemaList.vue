<template>
  <div>
    <!-- Sort and Nearest Cinema Controls -->
    <div class="flex items-center justify-between gap-2 mb-4">
      <!-- Sort Dropdown -->
      <div class="flex-1">
        <label :class="['text-xs mb-1.5 block font-semibold', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Sắp xếp theo</label>
        <select 
          :value="sortBy"
          @change="$emit('update:sortBy', $event.target.value)"
          :class="['w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50 font-medium',
                   isDarkMode ? 'bg-zinc-800 border-white/10 text-white' : 'bg-white border-blue-200 text-blue-900 focus:border-blue-500']"
        >
          <option value="distance" :disabled="!userLocation">Khoảng cách</option>
          <option value="name">Tên (A-Z)</option>
          <option value="rating">Đánh giá cao nhất</option>
          <option value="brand">Thương hiệu</option>
        </select>
      </div>
      
      <!-- Nearest Cinema Button -->
      <button 
        v-if="nearestCinema"
        @click="$emit('zoomToNearestCinema')"
        :class="['flex items-center space-x-2 px-3 py-2 rounded-lg transition-all text-xs font-semibold mt-5 border shadow-sm',
                 isDarkMode 
                   ? 'bg-blue-600 hover:bg-blue-700 text-white border-blue-500' 
                   : 'bg-blue-600 hover:bg-blue-700 text-white border-blue-500 shadow-blue-200']"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path>
        </svg>
        <span>Gần nhất</span>
      </button>
    </div>
    
    <!-- Cinema List Items -->
    <div v-if="filteredCinemas.length > 0">
      <div 
        v-for="cinema in filteredCinemas" 
        :key="cinema.id" 
        @click="$emit('selectCinema', cinema)"
        :class="['group relative overflow-hidden rounded-xl cursor-pointer transition-all border mb-3',
                 selectedCinema?.id === cinema.id 
                   ? (isDarkMode 
                       ? 'bg-red-600/20 border-red-500/50 shadow-lg shadow-red-500/20' 
                       : 'bg-blue-600/10 border-blue-500 shadow-md shadow-blue-200/60 ring-1 ring-blue-400')
                   : (isDarkMode 
                       ? 'bg-white/5 border-white/10 hover:bg-white/10 hover:border-white/20' 
                       : 'bg-white border-blue-100 hover:bg-blue-50/60 hover:border-blue-300 shadow-sm')]">
        <div class="flex gap-3 p-3">
          <!-- Thumbnail -->
          <div class="relative w-16 h-16 rounded-lg overflow-hidden flex-shrink-0">
            <img :src="cinema.image" class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500" alt="">
            <div class="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
          </div>
          
          <!-- Info -->
          <div class="flex-1 min-w-0">
            <div class="flex items-start justify-between gap-2 mb-1">
              <div class="flex items-center gap-2">
                <span :class="['text-[9px] px-2 py-0.5 rounded font-bold text-white uppercase', cinema.brandColor]">
                  {{ cinema.brand }}
                </span>
                <!-- Nearest Cinema Badge -->
                <span v-if="nearestCinema && cinema.id === nearestCinema.id" 
                      :class="['text-[9px] px-2 py-0.5 rounded font-bold uppercase',
                               isDarkMode ? 'bg-blue-600 text-white animate-pulse' : 'bg-blue-600 text-white animate-pulse']">
                  Gần nhất
                </span>
              </div>
              <!-- Rating badge -->
              <span :class="['text-xs font-bold flex items-center flex-shrink-0',
                             isDarkMode ? 'text-yellow-400' : 'text-amber-500']">
                <svg class="w-3 h-3 mr-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"></path>
                </svg>
                {{ cinema.rating }}
              </span>
            </div>
            <h3 :class="['font-bold text-sm mb-1 line-clamp-1', isDarkMode ? 'text-zinc-100' : 'text-blue-900']">{{ cinema.name }}</h3>
            <p :class="['text-[10px] flex items-center gap-1', isDarkMode ? 'text-gray-400' : 'text-blue-500']">
              <svg class="w-3 h-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
              </svg>
              <span class="line-clamp-1">{{ cinema.address }}</span>
            </p>
            <div class="flex items-center gap-2 mt-1">
              <span class="flex h-1.5 w-1.5 rounded-full bg-green-500 animate-pulse"></span>
              <span :class="['text-[9px] font-bold uppercase', isDarkMode ? 'text-green-400' : 'text-green-600']">Đang mở</span>
              <!-- Distance Display -->
              <span v-if="cinema.distance !== undefined" 
                    :class="['text-[9px] font-semibold ml-auto', isDarkMode ? 'text-blue-400' : 'text-blue-600']">
                📍 {{ cinema.distance.toFixed(1) }}km
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Empty State -->
    <div v-else class="text-center py-10">
      <div :class="['rounded-full p-4 w-16 h-16 mx-auto flex items-center justify-center mb-3', 
                    isDarkMode ? 'bg-white/5' : 'bg-blue-50 border border-blue-100']">
        <svg :class="['w-8 h-8', isDarkMode ? 'text-gray-500' : 'text-blue-300']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
        </svg>
      </div>
      <p :class="['text-sm font-semibold mb-1', isDarkMode ? 'text-gray-300' : 'text-blue-800']">Không tìm thấy rạp nào</p>
      <p :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-blue-400']">Thử thay đổi bộ lọc hoặc từ khóa tìm kiếm</p>
      <button 
        @click="$emit('clearAllFilters')"
        :class="['mt-4 text-xs px-4 py-2 rounded-lg transition-all font-semibold border shadow-sm', 
                 isDarkMode 
                   ? 'bg-white/5 hover:bg-white/10 border-white/10 text-blue-400' 
                   : 'bg-blue-600 hover:bg-blue-700 text-white border-blue-500 shadow-blue-200']"
      >
        Xóa bộ lọc
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  filteredCinemas: Array,
  selectedCinema: Object,
  nearestCinema: Object,
  userLocation: Object,
  isDarkMode: Boolean,
  sortBy: String
});

defineEmits(['update:sortBy', 'selectCinema', 'zoomToNearestCinema', 'clearAllFilters']);
</script>

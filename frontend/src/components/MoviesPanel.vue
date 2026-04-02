<template>
  <Transition name="slide">
    <aside v-if="show"
           :class="['fixed right-0 top-16 bottom-0 w-full max-w-[420px] border-l z-[35] shadow-2xl flex flex-col overflow-hidden',
                    isDarkMode ? 'bg-zinc-950/95 border-white/10 backdrop-blur-2xl' : 'bg-white border-blue-100']">
      <div class="h-1 bg-gradient-to-r from-purple-600 via-pink-500 to-red-500 flex-shrink-0"></div>

      <!-- Header -->
      <div :class="['px-5 pt-4 pb-3 border-b flex items-center gap-3 flex-shrink-0',
                    isDarkMode ? 'border-white/10' : 'border-blue-100']">
        <div class="flex-1">
          <h2 :class="['text-lg font-black', isDarkMode ? 'text-white' : 'text-blue-900']">🎬 Phim đang chiếu</h2>
          <p :class="['text-xs mt-0.5', isDarkMode ? 'text-gray-400' : 'text-blue-500']">
            {{ nowShowing.length }} phim đang chiếu · {{ comingSoon.length }} sắp ra mắt
          </p>
        </div>
        <button @click="$emit('close')"
                :class="['p-2 rounded-full transition-all',
                         isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-blue-400 hover:text-blue-700 hover:bg-blue-50']">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Genre Filter -->
      <div class="flex gap-2 px-4 py-3 overflow-x-auto flex-shrink-0 no-scrollbar">
        <button v-for="genre in genreFilters" :key="genre.value"
                @click="activeGenre = genre.value"
                :class="['flex-shrink-0 px-3 py-1.5 rounded-full text-xs font-bold transition-all border',
                         activeGenre === genre.value
                           ? (isDarkMode ? 'bg-purple-600 border-purple-500 text-white' : 'bg-blue-600 border-blue-500 text-white')
                           : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10' : 'bg-blue-50 border-blue-200 text-blue-600 hover:bg-blue-100')]">
          {{ genre.label }}
        </button>
      </div>

      <!-- Content -->
      <div class="flex-1 overflow-y-auto custom-scrollbar px-4 pb-4">
        <!-- Loading -->
        <div v-if="isLoading" class="space-y-3 mt-2">
          <div v-for="i in 3" :key="i"
               :class="['rounded-2xl h-32 animate-pulse', isDarkMode ? 'bg-white/5' : 'bg-blue-50']"></div>
        </div>

        <template v-else>
          <!-- Now Showing -->
          <div class="mt-1">
            <h3 :class="['text-xs font-black uppercase tracking-wider mb-3 flex items-center gap-2',
                         isDarkMode ? 'text-gray-400' : 'text-blue-500']">
              <span class="w-2 h-2 rounded-full bg-emerald-500 inline-block animate-pulse"></span>
              Đang chiếu
            </h3>
            <div class="space-y-3">
              <div v-for="movie in filteredNowShowing" :key="movie.id"
                   @click="$emit('open-movie', movie)"
                   :class="['rounded-2xl border overflow-hidden cursor-pointer transition-all group hover:scale-[1.01]',
                            isDarkMode ? 'bg-white/5 border-white/10 hover:border-purple-500/40 hover:bg-white/8' : 'bg-white border-blue-100 hover:border-blue-300 shadow-sm hover:shadow-md']">
                <div class="flex gap-3 p-3">
                  <!-- Poster -->
                  <div class="w-[60px] h-[88px] rounded-xl overflow-hidden flex-shrink-0 relative">
                    <img :src="movie.poster" :alt="movie.title" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                         @error="$event.target.src='https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=200'" />
                    <div v-if="movie.is_3d" class="absolute top-1 right-1 text-[8px] font-black bg-purple-600 text-white px-1 rounded">3D</div>
                  </div>
                  <!-- Info -->
                  <div class="flex-1 min-w-0">
                    <div class="flex items-start justify-between gap-2 mb-1.5">
                      <h4 :class="['font-black text-sm line-clamp-2 leading-tight', isDarkMode ? 'text-white' : 'text-blue-900']">
                        {{ movie.title }}
                      </h4>
                    </div>
                    <p :class="['text-xs mb-2', isDarkMode ? 'text-gray-400' : 'text-blue-400']">
                      {{ movie.genre_display }} · {{ movie.duration_display }}
                    </p>
                    <!-- Rating stars -->
                    <div class="flex items-center gap-1 mb-2">
                      <div class="flex">
                        <svg v-for="i in 5" :key="i"
                             class="w-3 h-3"
                             :class="i <= Math.round(movie.rating) ? 'text-yellow-400' : (isDarkMode ? 'text-gray-700' : 'text-blue-200')"
                             fill="currentColor" viewBox="0 0 20 20">
                          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/>
                        </svg>
                      </div>
                      <span :class="['text-xs font-bold', isDarkMode ? 'text-yellow-400' : 'text-amber-500']">{{ movie.rating }}</span>
                      <span :class="['text-[10px]', isDarkMode ? 'text-gray-600' : 'text-blue-300']" v-if="movie.review_count">({{ movie.review_count }})</span>
                    </div>
                    <!-- Tags -->
                    <div class="flex items-center gap-1.5">
                      <span :class="['text-[9px] font-black px-1.5 py-0.5 rounded',
                                     isDarkMode ? 'bg-emerald-500/20 text-emerald-400' : 'bg-emerald-100 text-emerald-700']">Đang chiếu</span>
                      <span v-if="movie.age_rating" :class="['text-[9px] font-black px-1.5 py-0.5 rounded',
                                     isDarkMode ? 'bg-red-500/20 text-red-400' : 'bg-red-100 text-red-700']">{{ movie.age_rating }}</span>
                    </div>
                  </div>
                  <!-- Arrow -->
                  <svg :class="['w-4 h-4 flex-shrink-0 mt-1 transition-transform group-hover:translate-x-1',
                                isDarkMode ? 'text-gray-600' : 'text-blue-300']"
                       fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
                  </svg>
                </div>
              </div>
            </div>

            <!-- Empty -->
            <div v-if="filteredNowShowing.length === 0 && !isLoading"
                 :class="['text-center py-6 text-sm', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
              Không có phim nào trong thể loại này
            </div>
          </div>

          <!-- Coming Soon -->
          <div v-if="comingSoon.length > 0" class="mt-6">
            <h3 :class="['text-xs font-black uppercase tracking-wider mb-3 flex items-center gap-2',
                         isDarkMode ? 'text-gray-400' : 'text-blue-500']">
              <span class="w-2 h-2 rounded-full bg-amber-500 inline-block"></span>
              Sắp ra mắt
            </h3>
            <div class="space-y-3">
              <div v-for="movie in comingSoon" :key="movie.id"
                   @click="$emit('open-movie', movie)"
                   :class="['rounded-2xl border overflow-hidden cursor-pointer transition-all group hover:scale-[1.01] opacity-85 hover:opacity-100',
                            isDarkMode ? 'bg-white/3 border-white/5 hover:border-amber-500/30' : 'bg-amber-50/40 border-amber-100 hover:border-amber-300']">
                <div class="flex gap-3 p-3">
                  <div class="w-[60px] h-[88px] rounded-xl overflow-hidden flex-shrink-0 relative">
                    <img :src="movie.poster" :alt="movie.title" class="w-full h-full object-cover"
                         @error="$event.target.src='https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=200'" />
                    <div class="absolute inset-0 bg-black/30 flex items-center justify-center">
                      <span class="text-[8px] font-black text-white bg-amber-500 px-1 py-0.5 rounded">SẮP</span>
                    </div>
                  </div>
                  <div class="flex-1 min-w-0">
                    <h4 :class="['font-black text-sm line-clamp-2 mb-1', isDarkMode ? 'text-white' : 'text-blue-900']">{{ movie.title }}</h4>
                    <p :class="['text-xs mb-1', isDarkMode ? 'text-gray-400' : 'text-blue-400']">{{ movie.genre_display }}</p>
                    <p :class="['text-[10px] font-semibold', isDarkMode ? 'text-amber-400' : 'text-amber-600']">
                      📅 Khởi chiếu: {{ formatDate(movie.release_date) }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </template>
      </div>
    </aside>
  </Transition>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useCinemaData } from '../composables/useCinemaData';

const props = defineProps({ show: Boolean, isDarkMode: Boolean });
defineEmits(['close', 'open-movie']);

const { movies, fetchMovies } = useCinemaData();
const isLoading = ref(false);
const activeGenre = ref('all');

const genreFilters = [
  { label: 'Tất cả', value: 'all' },
  { label: '🎬 Hành động', value: 'action' },
  { label: '😂 Hài hước', value: 'comedy' },
  { label: '😍 Tình cảm', value: 'romance' },
  { label: '👻 Kinh dị', value: 'horror' },
  { label: '🎵 Âm nhạc', value: 'animation' },
  { label: '🔬 Khoa học', value: 'sci-fi' },
];

const nowShowing = computed(() => movies.value.filter(m => m.status === 'now_showing'));
const comingSoon = computed(() => movies.value.filter(m => m.status === 'coming_soon'));

const filteredNowShowing = computed(() => {
  if (activeGenre.value === 'all') return nowShowing.value;
  return nowShowing.value.filter(m => m.genre === activeGenre.value);
});

const formatDate = (d) => {
  if (!d) return '';
  const date = new Date(d);
  return `${date.getDate()}/${date.getMonth()+1}/${date.getFullYear()}`;
};

watch(() => props.show, async (val) => {
  if (val && movies.value.length === 0) {
    isLoading.value = true;
    await fetchMovies();
    isLoading.value = false;
  }
});
</script>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.slide-enter-from, .slide-leave-to { transform: translateX(100%); opacity: 0; }
.custom-scrollbar::-webkit-scrollbar { width: 3px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.no-scrollbar::-webkit-scrollbar { display: none; }
.no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
</style>

<template>
  <Transition name="modal">
    <div v-if="show && movie" class="fixed inset-0 z-[80] flex items-center justify-center p-4" @click.self="$emit('close')">
      <div class="absolute inset-0 bg-black/70 backdrop-blur-md"></div>

      <div :class="['relative w-full max-w-xl rounded-3xl border shadow-2xl overflow-hidden z-10 max-h-[90vh] flex flex-col',
                    isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-blue-100']">
        <!-- Top gradient bar -->
        <div class="h-1 bg-gradient-to-r from-red-600 via-orange-500 to-yellow-500 flex-shrink-0"></div>

        <!-- Close button -->
        <button @click="$emit('close')"
                :class="['absolute top-3 right-3 z-10 p-2 rounded-full transition-all',
                         isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-blue-400 hover:text-blue-700 hover:bg-blue-50']">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>

        <!-- Poster Header -->
        <div class="relative h-48 overflow-hidden flex-shrink-0">
          <img :src="movie.poster" :alt="movie.title"
               class="w-full h-full object-cover"
               @error="$event.target.src='https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600'" />
          <div :class="['absolute inset-0', isDarkMode ? 'bg-gradient-to-t from-zinc-900 via-zinc-900/50 to-transparent' : 'bg-gradient-to-t from-blue-900/90 via-blue-800/40 to-transparent']"></div>

          <!-- Overlay info -->
          <div class="absolute bottom-4 left-4 right-12">
            <div class="flex items-center gap-2 mb-2 flex-wrap">
              <span :class="['text-[10px] font-black px-2 py-1 rounded-full', movie.status === 'now_showing' ? 'bg-emerald-500 text-white' : 'bg-amber-500 text-white']">
                {{ movie.status_display }}
              </span>
              <span v-if="movie.is_3d" class="text-[10px] font-black px-2 py-1 rounded-full bg-purple-600 text-white">3D</span>
              <span v-if="movie.age_rating" class="text-[10px] font-black px-2 py-1 rounded-full bg-red-700 text-white">{{ movie.age_rating }}</span>
            </div>
            <h2 class="text-xl font-black text-white leading-tight line-clamp-2">{{ movie.title }}</h2>
            <p v-if="movie.original_title !== movie.title" class="text-xs text-white/60 mt-0.5 italic">{{ movie.original_title }}</p>
          </div>
        </div>

        <!-- Scrollable Content -->
        <div class="flex-1 overflow-y-auto custom-scrollbar p-5 space-y-4">
          <!-- Stats Row -->
          <div class="grid grid-cols-4 gap-2">
            <div v-for="stat in movieStats" :key="stat.label"
                 :class="['rounded-xl p-2.5 text-center border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
              <div :class="['text-base font-black', stat.color]">{{ stat.value }}</div>
              <div :class="['text-[9px] mt-0.5', isDarkMode ? 'text-gray-500' : 'text-blue-400']">{{ stat.label }}</div>
            </div>
          </div>

          <!-- Description -->
          <div v-if="movie.description">
            <h3 :class="['text-xs font-bold uppercase tracking-wider mb-2', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Nội dung</h3>
            <p :class="['text-sm leading-relaxed', isDarkMode ? 'text-gray-300' : 'text-blue-700', !showFullDesc ? 'desc-clamp' : '']">
              {{ movie.description }}
            </p>
            <button v-if="movie.description?.length > 200" @click="showFullDesc = !showFullDesc"
                    :class="['text-xs font-semibold mt-1', isDarkMode ? 'text-blue-400 hover:text-blue-300' : 'text-blue-600 hover:text-blue-800']">
              {{ showFullDesc ? 'Rút gọn ▲' : 'Xem thêm ▼' }}
            </button>
          </div>

          <!-- Cast & Director -->
          <div :class="['rounded-xl p-3 border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
            <div v-if="movie.director" class="flex items-start gap-3 mb-2">
              <span :class="['text-[10px] font-black uppercase tracking-wider flex-shrink-0 mt-0.5', isDarkMode ? 'text-gray-500' : 'text-blue-400']">Đạo diễn</span>
              <span :class="['text-xs font-semibold', isDarkMode ? 'text-white' : 'text-blue-900']">{{ movie.director }}</span>
            </div>
            <div v-if="movie.cast" class="flex items-start gap-3">
              <span :class="['text-[10px] font-black uppercase tracking-wider flex-shrink-0 mt-0.5', isDarkMode ? 'text-gray-500' : 'text-blue-400']">Diễn viên</span>
              <span :class="['text-xs', isDarkMode ? 'text-gray-300' : 'text-blue-700']">{{ movie.cast }}</span>
            </div>
          </div>

          <!-- Release dates -->
          <div :class="['flex gap-4 text-xs', isDarkMode ? 'text-gray-400' : 'text-blue-500']">
            <div v-if="movie.release_date">
              <span class="font-bold">Khởi chiếu:</span> {{ formatDate(movie.release_date) }}
            </div>
            <div v-if="movie.end_date">
              <span class="font-bold">Kết thúc:</span> {{ formatDate(movie.end_date) }}
            </div>
          </div>

          <!-- Showtimes for this movie (if cinema selected) -->
          <div v-if="showtimes.length > 0">
            <h3 :class="['text-xs font-bold uppercase tracking-wider mb-2', isDarkMode ? 'text-gray-400' : 'text-blue-600']">
              Suất chiếu hôm nay
            </h3>
            <div class="flex flex-wrap gap-2">
              <button v-for="st in showtimes" :key="st.id"
                      @click="$emit('book', st)"
                      :class="['text-xs px-3 py-2 rounded-xl font-bold border transition-all',
                               isDarkMode ? 'bg-white/5 border-white/10 text-white hover:bg-blue-600/30 hover:border-blue-500/50' : 'bg-blue-50 border-blue-200 text-blue-700 hover:bg-blue-100 hover:border-blue-400']">
                <div>{{ st.show_time?.slice(0,5) }}</div>
                <div :class="['text-[9px]', isDarkMode ? 'text-gray-500' : 'text-blue-400']">{{ st.price_display }}</div>
              </button>
            </div>
          </div>
        </div>

        <!-- Footer Actions -->
        <div :class="['p-4 border-t flex gap-3 flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-blue-100']">
          <a v-if="movie.trailer_url" :href="movie.trailer_url" target="_blank"
             :class="['flex-1 py-2.5 rounded-xl font-bold text-sm text-center transition-all border flex items-center justify-center gap-2',
                      isDarkMode ? 'border-red-500/50 text-red-400 hover:bg-red-500/10' : 'border-red-300 text-red-600 hover:bg-red-50']">
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z"/>
            </svg>
            Xem trailer
          </a>
          <button @click="$emit('find-cinemas', movie)"
                  :class="['flex-1 py-2.5 rounded-xl font-bold text-sm text-white transition-all shadow-lg',
                           'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 shadow-blue-500/30',
                           'flex items-center justify-center gap-2']">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
            </svg>
            Tìm rạp chiếu
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue';

const props = defineProps({
  show: Boolean,
  movie: Object,
  isDarkMode: Boolean,
  showtimes: { type: Array, default: () => [] },
});

defineEmits(['close', 'book', 'find-cinemas']);
const showFullDesc = ref(false);

const movieStats = computed(() => {
  if (!props.movie) return [];
  return [
    { label: 'Đánh giá', value: props.movie.rating || '—', color: 'text-yellow-400' },
    { label: 'Thời lượng', value: props.movie.duration_display || '—', color: 'text-blue-400' },
    { label: 'Thể loại', value: props.movie.genre_display || '—', color: 'text-purple-400' },
    { label: 'Lượt đánh giá', value: props.movie.review_count ? (props.movie.review_count > 999 ? (props.movie.review_count/1000).toFixed(1)+'k' : props.movie.review_count) : '—', color: 'text-emerald-400' },
  ];
});

const formatDate = (dateStr) => {
  if (!dateStr) return '';
  const d = new Date(dateStr);
  return `${d.getDate()}/${d.getMonth()+1}/${d.getFullYear()}`;
};
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from > div:last-child, .modal-leave-to > div:last-child { transform: scale(0.95) translateY(-10px); }
.custom-scrollbar::-webkit-scrollbar { width: 3px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.desc-clamp { display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; line-clamp: 4; }
</style>

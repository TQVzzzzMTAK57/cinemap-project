<template>
  <div class="relative w-full">
    <div class="relative">
      <svg :class="['absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 transition-colors', 
                    isFocused ? 'text-blue-400' : (isDarkMode ? 'text-gray-500' : 'text-blue-300')]"
           fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
      </svg>
      <input
        ref="inputRef"
        v-model="query"
        @input="onInput"
        @focus="isFocused = true; if(query.length >= 2) showResults = true"
        @blur="setTimeout(() => { isFocused = false; showResults = false; }, 200)"
        @keydown.esc="showResults = false; query = ''"
        @keydown.enter="onEnter"
        type="text"
        :placeholder="placeholder"
        :class="['w-full border rounded-xl pl-10 pr-10 py-2.5 text-sm focus:outline-none focus:ring-2 transition-all',
                 isDarkMode
                   ? 'bg-zinc-900/60 border-white/10 text-white placeholder-gray-500 focus:ring-blue-500/40 focus:border-blue-500/50'
                   : 'bg-white/20 border-white/30 text-white placeholder-blue-200 focus:ring-white/50 focus:border-white/60 backdrop-blur-sm']"
      />
      <!-- Clear button -->
      <button v-if="query" @click="clearQuery"
              :class="['absolute right-3 top-1/2 -translate-y-1/2 transition-colors',
                       isDarkMode ? 'text-gray-500 hover:text-gray-300' : 'text-white/60 hover:text-white']">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
        </svg>
      </button>
    </div>

    <!-- Search Results Dropdown -->
    <Transition name="dropdown">
      <div v-if="showResults && (results.cinemas.length > 0 || results.movies.length > 0 || isSearching)"
           :class="['absolute top-full left-0 right-0 mt-2 rounded-2xl border shadow-2xl overflow-hidden z-[200]',
                    isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-blue-100']">
        
        <!-- Loading -->
        <div v-if="isSearching" class="p-4 flex items-center gap-3">
          <svg class="w-4 h-4 animate-spin" :class="isDarkMode ? 'text-blue-400' : 'text-blue-600'" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
          </svg>
          <span :class="['text-sm', isDarkMode ? 'text-gray-400' : 'text-blue-500']">Đang tìm kiếm...</span>
        </div>

        <div v-else>
          <!-- Cinemas section -->
          <div v-if="results.cinemas.length > 0">
            <div :class="['px-4 py-2 text-[10px] font-black uppercase tracking-wider border-b',
                          isDarkMode ? 'text-gray-500 border-white/5' : 'text-blue-400 border-blue-50']">
              🎬 Rạp chiếu phim
            </div>
            <button v-for="cinema in results.cinemas" :key="'c-'+cinema.id"
                    @click="selectCinema(cinema)"
                    :class="['w-full flex items-center gap-3 px-4 py-3 transition-all text-left border-b last:border-0',
                             isDarkMode ? 'hover:bg-white/5 border-white/5' : 'hover:bg-blue-50 border-blue-50']">
              <div :class="['w-8 h-8 rounded-lg flex items-center justify-center text-[10px] font-black text-white flex-shrink-0',
                            getBrandGradient(cinema.brand_name)]">
                {{ cinema.brand_name?.charAt(0) }}
              </div>
              <div class="flex-1 min-w-0">
                <p :class="['text-sm font-bold truncate', isDarkMode ? 'text-white' : 'text-blue-900']">{{ cinema.name }}</p>
                <p :class="['text-xs truncate', isDarkMode ? 'text-gray-400' : 'text-blue-400']">{{ cinema.district }} · {{ cinema.address }}</p>
              </div>
              <span :class="['text-xs flex-shrink-0', isDarkMode ? 'text-yellow-400' : 'text-amber-500']">★ {{ cinema.rating }}</span>
            </button>
          </div>

          <!-- Movies section -->
          <div v-if="results.movies.length > 0">
            <div :class="['px-4 py-2 text-[10px] font-black uppercase tracking-wider border-b',
                          isDarkMode ? 'text-gray-500 border-white/5' : 'text-blue-400 border-blue-50']">
              🎥 Phim
            </div>
            <button v-for="movie in results.movies" :key="'m-'+movie.id"
                    @click="selectMovie(movie)"
                    :class="['w-full flex items-center gap-3 px-4 py-3 transition-all text-left border-b last:border-0',
                             isDarkMode ? 'hover:bg-white/5 border-white/5' : 'hover:bg-blue-50 border-blue-50']">
              <img :src="movie.poster" :alt="movie.title"
                   class="w-8 h-11 rounded-lg object-cover flex-shrink-0"
                   @error="$event.target.style.display='none'" />
              <div class="flex-1 min-w-0">
                <p :class="['text-sm font-bold truncate', isDarkMode ? 'text-white' : 'text-blue-900']">{{ movie.title }}</p>
                <p :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-blue-400']">{{ movie.genre_display }} · {{ movie.duration_display }}</p>
              </div>
              <span :class="['text-[10px] font-bold px-1.5 py-0.5 rounded flex-shrink-0',
                             movie.status === 'now_showing' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-amber-500/20 text-amber-400']">
                {{ movie.status_display }}
              </span>
            </button>
          </div>

          <!-- Places section (Geocoding) -->
          <div v-if="results.places?.length > 0">
            <div :class="['px-4 py-2 text-[10px] font-black uppercase tracking-wider border-b',
                          isDarkMode ? 'text-gray-500 border-white/5' : 'text-blue-400 border-blue-50']">
              📍 Địa điểm
            </div>
            <button v-for="place in results.places" :key="'p-'+place.place_id"
                    @click="selectPlace(place)"
                    :class="['w-full flex items-center gap-3 px-4 py-3 transition-all text-left border-b last:border-0',
                             isDarkMode ? 'hover:bg-white/5 border-white/5' : 'hover:bg-blue-50 border-blue-50']">
              <div class="w-8 h-8 rounded-lg bg-emerald-600/20 flex items-center justify-center text-sm flex-shrink-0">
                📍
              </div>
              <div class="flex-1 min-w-0">
                <p :class="['text-sm font-bold truncate', isDarkMode ? 'text-white' : 'text-blue-900']">{{ place.display_name.split(',')[0] }}</p>
                <p :class="['text-xs truncate', isDarkMode ? 'text-gray-400' : 'text-blue-400']">{{ place.display_name.split(',').slice(1,3).join(',') }}</p>
              </div>
            </button>
          </div>

          <!-- No results -->
          <div v-if="results.cinemas.length === 0 && results.movies.length === 0 && !results.places?.length && !isSearching"
               :class="['p-4 text-center text-sm', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
            Không tìm thấy kết quả cho "{{ query }}"
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';

const props = defineProps({
  isDarkMode: Boolean,
  placeholder: { type: String, default: 'Tìm kiếm rạp phim, phim...' },
});

const emit = defineEmits(['select-cinema', 'select-movie', 'select-place', 'update:query']);

const API_BASE = 'http://localhost:8001/api';
const NOMINATIM = 'https://nominatim.openstreetmap.org/search';
const query = ref('');
const isFocused = ref(false);
const showResults = ref(false);
const isSearching = ref(false);
const results = reactive({ cinemas: [], movies: [], places: [] });
let searchTimer = null;

const getBrandGradient = (brandName) => {
  const map = {
    'CGV': 'bg-gradient-to-br from-red-600 to-rose-700',
    'Lotte': 'bg-gradient-to-br from-pink-600 to-pink-700',
    'BHD': 'bg-gradient-to-br from-blue-700 to-blue-800',
    'Galaxy': 'bg-gradient-to-br from-yellow-600 to-amber-700',
    'Beta': 'bg-gradient-to-br from-orange-600 to-orange-700',
  };
  return map[brandName] || 'bg-gradient-to-br from-gray-600 to-gray-700';
};

const onInput = () => {
  emit('update:query', query.value);
  clearTimeout(searchTimer);
  if (query.value.length < 2) {
    showResults.value = false;
    results.cinemas = [];
    results.movies = [];
    return;
  }
  isSearching.value = true;
  showResults.value = true;
  searchTimer = setTimeout(async () => {
    try {
      const response = await fetch(`${API_BASE}/search/?q=${encodeURIComponent(query.value)}`);
      const data = await response.json();
      results.cinemas = data.cinemas || [];
      results.movies  = data.movies  || [];

      // Geocoding fallback: nếu ít kết quả, query Nominatim
      if (results.cinemas.length + results.movies.length < 3) {
        try {
          const geo = await fetch(
            `${NOMINATIM}?q=${encodeURIComponent(query.value + ' Hà Nội')}&format=json&limit=3&addressdetails=0`,
            { headers: { 'Accept-Language': 'vi' } }
          );
          results.places = await geo.json();
        } catch { results.places = []; }
      } else {
        results.places = [];
      }
    } catch {
      results.cinemas = [];
      results.movies  = [];
      results.places  = [];
    } finally {
      isSearching.value = false;
    }
  }, 400);
};

const selectCinema = (cinema) => {
  query.value = cinema.name;
  showResults.value = false;
  emit('select-cinema', cinema);
};

const selectMovie = (movie) => {
  showResults.value = false;
  emit('select-movie', movie);
};

const selectPlace = (place) => {
  query.value = place.display_name.split(',')[0];
  showResults.value = false;
  emit('select-place', { lat: parseFloat(place.lat), lng: parseFloat(place.lon), name: place.display_name });
};

const clearQuery = () => {
  query.value = '';
  showResults.value = false;
  results.cinemas = [];
  results.movies = [];
  emit('update:query', '');
};

const onEnter = () => {
  if (results.cinemas.length > 0) selectCinema(results.cinemas[0]);
  else if (results.movies.length > 0) selectMovie(results.movies[0]);
};
</script>

<style scoped>
.dropdown-enter-active, .dropdown-leave-active { transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1); }
.dropdown-enter-from, .dropdown-leave-to { opacity: 0; transform: translateY(-8px); }
</style>

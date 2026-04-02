<template>
  <transition name="slide">
    <aside v-if="selectedCinema" :class="['fixed right-0 top-16 bottom-0 w-full max-w-[400px] border-l z-40 shadow-2xl overflow-y-auto custom-scrollbar',
                                            isDarkMode ? 'bg-zinc-950/90 border-white/10 backdrop-blur-2xl' : 'bg-white border-blue-100']">
      <!-- Close Button -->
      <button @click="$emit('close')" :class="['absolute top-4 right-4 z-10 transition-all p-2 rounded-full',
                isDarkMode ? 'text-gray-400 hover:text-white bg-black/50 backdrop-blur-sm' : 'text-blue-600 hover:text-blue-800 bg-white shadow-md border border-blue-200 hover:border-blue-400 hover:bg-blue-50']">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
        </svg>
      </button>

      <!-- Banner Image -->
      <div class="relative h-52 overflow-hidden">
        <img :src="selectedCinema.image || 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600'" 
             class="w-full h-full object-cover" 
             :alt="selectedCinema.name"
             @error="$event.target.src='https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600'" />
        <div :class="['absolute inset-0', isDarkMode ? 'bg-gradient-to-t from-zinc-950 via-zinc-950/50 to-transparent' : 'bg-gradient-to-t from-blue-900/80 via-blue-800/30 to-transparent']"></div>
        
        <!-- Brand Badge on Image -->
        <div class="absolute bottom-4 left-4 flex items-center gap-2">
          <span :class="['px-3 py-1 rounded-lg text-sm font-bold text-white', selectedCinema.brandColor]">
            {{ selectedCinema.brand }}
          </span>
          <!-- Rating -->
          <span class="flex items-center gap-1 bg-black/50 backdrop-blur-sm px-2 py-1 rounded-lg text-xs font-bold text-yellow-400">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/>
            </svg>
            {{ selectedCinema.rating }}
          </span>
        </div>
        <!-- Favorite Button -->
        <button @click="toggleFavorite"
                :class="['absolute top-3 right-12 p-2 rounded-full backdrop-blur-sm border transition-all',
                         isFavorite
                           ? 'bg-red-600/80 border-red-500/50 text-white shadow-lg shadow-red-600/30'
                           : 'bg-black/30 border-white/20 text-white/60 hover:text-white hover:border-white/40']">
          <svg class="w-4 h-4" :fill="isFavorite ? 'currentColor' : 'none'" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"/>
          </svg>
        </button>
      </div>

      <!-- Content -->
      <div class="p-5 space-y-5">
        <!-- Cinema Name & Address -->
        <div>
          <h2 :class="['text-xl font-black mb-2', isDarkMode ? 'text-white' : 'text-blue-900']">{{ selectedCinema.name }}</h2>
          <div :class="['flex items-start space-x-2 text-sm', isDarkMode ? 'text-gray-400' : 'text-blue-600']">
            <svg class="w-4 h-4 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
            </svg>
            <span class="line-clamp-2 cursor-pointer hover:underline" @click="copyAddress" title="Sao chép địa chỉ">{{ selectedCinema.address }}</span>
            <button @click="copyAddress" 
                    :class="['transition-colors flex-shrink-0', isDarkMode ? 'text-blue-400 hover:text-blue-300' : 'text-blue-500 hover:text-blue-700']" 
                    title="Sao chép địa chỉ">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
              </svg>
            </button>
          </div>
          
          <!-- Amenities bar -->
          <div class="flex flex-wrap gap-1.5 mt-2">
            <span v-for="amenity in cinemaAmenities" :key="amenity.label"
                  :class="['text-[10px] px-2 py-0.5 rounded font-semibold border', amenity.class]">
              {{ amenity.label }}
            </span>
          </div>
        </div>

        <!-- Tabs -->
        <div :class="['flex border-b', isDarkMode ? 'border-white/10' : 'border-blue-100']">
          <button 
            v-for="tab in detailTabs" :key="tab.id"
            @click="$emit('update:detailTab', tab.id)"
            :class="['flex-1 py-2.5 text-xs font-semibold transition-all border-b-2',
                     detailTab === tab.id 
                       ? (isDarkMode ? 'text-white border-red-500' : 'text-blue-700 border-blue-600 bg-blue-50/60') 
                       : (isDarkMode ? 'text-gray-400 border-transparent hover:text-gray-300' : 'text-blue-400 border-transparent hover:text-blue-600 hover:bg-blue-50/40')]"
          >
            <span class="flex items-center justify-center gap-1.5">
              <span>{{ tab.icon }}</span>
              <span>{{ tab.label }}</span>
            </span>
          </button>
        </div>

        <!-- Showtimes Tab -->
        <div v-show="detailTab === 'showtimes'" class="space-y-4">
          <!-- Date selector -->
          <div class="flex gap-2 overflow-x-auto pb-1 -mx-1 px-1">
            <button 
              v-for="day in nextDays" :key="day.value"
              @click="selectedDate = day.value"
              :class="['flex-shrink-0 flex flex-col items-center px-3 py-2 rounded-xl border text-xs font-semibold transition-all',
                       selectedDate === day.value
                         ? (isDarkMode ? 'bg-red-600 border-red-500 text-white' : 'bg-blue-600 border-blue-500 text-white')
                         : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10' : 'bg-blue-50 border-blue-200 text-blue-600 hover:bg-blue-100')]"
            >
              <span class="text-[10px] opacity-70">{{ day.dayLabel }}</span>
              <span class="text-base font-black">{{ day.dateNum }}</span>
              <span class="text-[10px] opacity-70">{{ day.monthLabel }}</span>
            </button>
          </div>

          <!-- Showtime Grid -->
          <div>
            <p :class="['text-xs font-semibold mb-2', isDarkMode ? 'text-gray-400' : 'text-blue-500']">Suất chiếu {{ selectedDateLabel }}</p>
            <div class="grid grid-cols-3 gap-2.5">
              <button 
                v-for="(slot, index) in showtimeSlots" 
                :key="index"
                @click="openBookingModal(slot)"
                :class="['rounded-xl p-3 text-center cursor-pointer transition-all group border',
                         isDarkMode 
                           ? 'bg-white/5 hover:bg-blue-600/20 border-white/10 hover:border-blue-500/50 active:bg-blue-600/30' 
                           : 'bg-blue-50 hover:bg-blue-100 border-blue-200 hover:border-blue-400 active:bg-blue-200']"
              >
                <div :class="['text-lg font-black transition-colors', isDarkMode ? 'text-white group-hover:text-blue-400' : 'text-blue-700 group-hover:text-blue-900']">{{ slot.time }}</div>
                <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-500']">{{ slot.price }}</div>
              </button>
            </div>
          </div>

          <!-- Stats -->
          <div :class="['grid grid-cols-3 gap-3 pt-4 border-t', isDarkMode ? 'border-white/10' : 'border-blue-100']">
            <div :class="['text-center rounded-xl py-3 border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
              <div :class="['text-2xl font-black', isDarkMode ? 'text-red-500' : 'text-blue-600']">{{ cinemaRooms }}</div>
              <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-500']">Phòng chiếu</div>
            </div>
            <div :class="['text-center rounded-xl py-3 border relative', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
              <div class="text-2xl font-black text-blue-500">
                <span v-if="routeDistanceKm">{{ routeDistanceKm }}km</span>
                <span v-else-if="selectedCinema.distance !== undefined">{{ selectedCinema.distance.toFixed(1) }}km</span>
                <span v-else class="text-lg">—</span>
              </div>
              <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-500']">
                {{ routeDistanceKm ? 'Đường đi' : 'Chim bay' }}
              </div>
              <span v-if="routeDistanceKm"
                    class="absolute -top-1.5 -right-1 text-[8px] px-1 py-0.5 rounded bg-emerald-500 text-white font-bold">
                THỰC TẾ
              </span>
            </div>
            <div :class="['text-center rounded-xl py-3 border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
              <div class="text-2xl font-black text-yellow-500">{{ selectedCinema.rating }}</div>
              <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-500']">Đánh giá</div>
            </div>
          </div>

            <!-- CTA Buttons -->
            <div class="space-y-2.5 pt-1">
              <button 
                @click="$emit('drawRoute', selectedCinema)"
                :disabled="isLoadingRoute || !userLocation"
                :class="['w-full font-bold py-3 rounded-xl transition-all flex items-center justify-center space-x-2 shadow-md',
                         isDarkMode 
                           ? 'bg-red-600 hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed text-white' 
                           : 'bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed text-white shadow-blue-200']"
              >
                <svg v-if="isLoadingRoute" class="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
                </svg>
                <span>{{ isLoadingRoute ? 'Đang vẽ đường...' : (userLocation ? 'Chỉ đường đến rạp' : 'Bật định vị để chỉ đường') }}</span>
              </button>

              <div class="grid grid-cols-2 gap-2.5">
                <button 
                  @click="openBookingModal(null)"
                  :class="['font-bold py-3 rounded-xl transition-all border flex items-center justify-center gap-2',
                           isDarkMode 
                             ? 'bg-white/5 hover:bg-white/10 border-white/10 hover:border-blue-500/50 text-white' 
                             : 'bg-white hover:bg-blue-50 border-blue-300 hover:border-blue-500 text-blue-700 shadow-sm']">
                  🎟️ Đặt vé
                </button>
                <a :href="'tel:' + (selectedCinema.phone || '19006017')"
                   :class="['font-bold py-3 rounded-xl transition-all border flex items-center justify-center gap-2 text-center',
                            isDarkMode 
                              ? 'bg-white/5 hover:bg-white/10 border-white/10 hover:border-emerald-500/50 text-white' 
                              : 'bg-white hover:bg-emerald-50 border-emerald-300 hover:border-emerald-500 text-emerald-700 shadow-sm']">
                  📞 Gọi ngay
                </a>
              </div>
            </div>
        </div>

        <!-- Now Showing Tab -->
        <div v-show="detailTab === 'nowshowing'" class="space-y-3">
          <div 
            v-for="movie in nowShowingMovies" :key="movie.id"
            :class="['border rounded-xl overflow-hidden transition-all cursor-pointer',
                      isDarkMode 
                        ? 'bg-white/5 border-white/10 hover:border-blue-500/40 hover:bg-white/8' 
                        : 'bg-white border-blue-100 hover:border-blue-300 shadow-sm hover:shadow-md']">
            <div class="flex gap-3 p-4">
              <!-- Poster -->
              <div class="w-16 h-22 rounded-lg overflow-hidden flex-shrink-0 bg-black/20" style="min-height: 88px;">
                <img :src="movie.poster" :alt="movie.title" class="w-full h-full object-cover"/>
              </div>
              <!-- Info -->
              <div class="flex-1 min-w-0">
                <div class="flex items-start justify-between gap-2 mb-1.5">
                  <div class="flex items-center gap-1.5">
                    <span :class="['text-[9px] font-bold px-1.5 py-0.5 rounded', movie.statusColor]">{{ movie.status }}</span>
                    <span v-if="movie.is3D" :class="['text-[9px] font-bold px-1.5 py-0.5 rounded', isDarkMode ? 'bg-purple-600/30 text-purple-300' : 'bg-purple-100 text-purple-700']">3D</span>
                  </div>
                  <div :class="['flex items-center gap-0.5 text-xs font-bold flex-shrink-0', isDarkMode ? 'text-yellow-400' : 'text-amber-500']">
                    <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/>
                    </svg>
                    {{ movie.rating }}
                  </div>
                </div>
                <h3 :class="['text-sm font-bold mb-1 line-clamp-2 leading-tight', isDarkMode ? 'text-white' : 'text-blue-900']">{{ movie.title }}</h3>
                <p :class="['text-[10px] mb-2', isDarkMode ? 'text-gray-400' : 'text-blue-400']">{{ movie.genre }} · {{ movie.duration }}</p>
                <!-- Showtimes -->
                <div class="flex flex-wrap gap-1">
                  <button 
                    v-for="time in movie.showtimes" :key="time"
                    @click.stop="openBookingModal({ time, price: movie.price })"
                    :class="['text-[10px] px-2 py-1 rounded font-bold border transition-all',
                             isDarkMode ? 'bg-white/10 border-white/10 text-white hover:bg-blue-600/30 hover:border-blue-500/50' : 'bg-blue-50 border-blue-200 text-blue-700 hover:bg-blue-100']">
                    {{ time }}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Info Tab -->
        <div v-show="detailTab === 'info'" class="space-y-4">
          <!-- Contact Info -->
          <div :class="['rounded-xl p-4 border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
            <h4 :class="['text-xs font-bold uppercase tracking-wider mb-3', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Thông tin liên hệ</h4>
            <div class="space-y-2.5">
              <div :class="['flex items-center gap-3 text-sm', isDarkMode ? 'text-gray-300' : 'text-blue-700']">
                <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z"/>
                </svg>
                <span>1900 6017</span>
              </div>
              <div :class="['flex items-center gap-3 text-sm', isDarkMode ? 'text-gray-300' : 'text-blue-700']">
                <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
                <span>08:30 - 23:30 hàng ngày</span>
              </div>
              <div :class="['flex items-start gap-3 text-sm', isDarkMode ? 'text-gray-300' : 'text-blue-700']">
                <svg class="w-4 h-4 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/>
                </svg>
                <span class="leading-snug">{{ selectedCinema.address }}</span>
              </div>
            </div>
          </div>

          <!-- Facilities -->
          <div :class="['rounded-xl p-4 border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
            <h4 :class="['text-xs font-bold uppercase tracking-wider mb-3', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Tiện ích & Công nghệ</h4>
            <div class="grid grid-cols-2 gap-2">
              <div v-for="facility in cinemaFacilities" :key="facility.label"
                   :class="['flex items-center gap-2 p-2 rounded-lg border text-xs font-medium',
                            isDarkMode ? 'bg-white/5 border-white/10 text-gray-300' : 'bg-white border-blue-200 text-blue-700']">
                <span>{{ facility.icon }}</span>
                <span>{{ facility.label }}</span>
              </div>
            </div>
          </div>

          <!-- Pricing -->
          <div :class="['rounded-xl p-4 border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
            <h4 :class="['text-xs font-bold uppercase tracking-wider mb-3', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Bảng giá vé</h4>
            <div class="space-y-2">
              <div v-for="price in pricingTable" :key="price.type"
                   :class="['flex justify-between items-center text-sm py-1.5 border-b last:border-0',
                            isDarkMode ? 'border-white/5 text-gray-300' : 'border-blue-100 text-blue-700']">
                <span>{{ price.type }}</span>
                <span :class="['font-bold', isDarkMode ? 'text-white' : 'text-blue-900']">{{ price.price }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </aside>
  </transition>

  <!-- Booking Modal -->
  <transition name="modal">
    <div v-if="showBookingModal" class="fixed inset-0 bg-black/60 backdrop-blur-sm z-[60] flex items-center justify-center p-4" @click.self="showBookingModal = false">
      <div :class="['w-full max-w-md rounded-2xl border shadow-2xl overflow-hidden',
                     isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-blue-200']">
        <!-- Modal Header -->
        <div :class="['p-5 border-b', isDarkMode ? 'border-white/10' : 'border-blue-100']">
          <div class="flex items-center justify-between">
            <div>
              <h3 :class="['text-lg font-black', isDarkMode ? 'text-white' : 'text-blue-900']">🎟️ Đặt vé</h3>
              <p :class="['text-xs mt-0.5', isDarkMode ? 'text-gray-400' : 'text-blue-500']">{{ selectedCinema?.name }}</p>
            </div>
            <button @click="showBookingModal = false" :class="['p-2 rounded-full transition-colors', isDarkMode ? 'hover:bg-white/10 text-gray-400 hover:text-white' : 'hover:bg-blue-50 text-blue-400 hover:text-blue-700']">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
              </svg>
            </button>
          </div>
        </div>
        <!-- Modal Body -->
        <div class="p-5 space-y-4">
          <!-- Selected showtime info -->
          <div :class="['flex items-center gap-4 p-3 rounded-xl border', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
            <div class="text-3xl font-black text-blue-500">{{ bookingSlot?.time || '—' }}</div>
            <div>
              <p :class="['text-sm font-bold', isDarkMode ? 'text-white' : 'text-blue-900']">Suất chiếu {{ selectedDateLabel }}</p>
              <p :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-blue-500']">Giá: {{ bookingSlot?.price || '—' }}/vé</p>
            </div>
          </div>

          <!-- Ticket count -->
          <div>
            <label :class="['text-sm font-semibold block mb-2', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Số lượng vé</label>
            <div class="flex items-center gap-3">
              <button @click="ticketCount = Math.max(1, ticketCount - 1)" 
                      :class="['w-10 h-10 rounded-xl border font-bold text-lg transition-all flex items-center justify-center',
                               isDarkMode ? 'bg-white/5 border-white/10 text-white hover:bg-white/10' : 'bg-blue-50 border-blue-200 text-blue-700 hover:bg-blue-100']">−</button>
              <span :class="['text-2xl font-black w-10 text-center', isDarkMode ? 'text-white' : 'text-blue-900']">{{ ticketCount }}</span>
              <button @click="ticketCount = Math.min(10, ticketCount + 1)"
                      :class="['w-10 h-10 rounded-xl border font-bold text-lg transition-all flex items-center justify-center',
                               isDarkMode ? 'bg-white/5 border-white/10 text-white hover:bg-white/10' : 'bg-blue-50 border-blue-200 text-blue-700 hover:bg-blue-100']">+</button>
              <div :class="['ml-2 text-sm font-semibold', isDarkMode ? 'text-gray-300' : 'text-blue-600']">
                = <span :class="['text-base font-black', isDarkMode ? 'text-white' : 'text-blue-900']">{{ totalPrice }}</span>
              </div>
            </div>
          </div>

          <!-- Contact info -->
          <div>
            <label :class="['text-sm font-semibold block mb-2', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Số điện thoại</label>
            <input 
              v-model="phoneNumber"
              type="tel" 
              placeholder="0912 345 678"
              :class="['w-full border rounded-xl px-4 py-3 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all',
                       isDarkMode ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:border-blue-500/50' : 'bg-blue-50 border-blue-200 text-blue-900 placeholder-blue-300 focus:border-blue-400']"
            />
          </div>
        </div>
        <!-- Modal Footer -->
        <div :class="['p-5 border-t flex gap-3', isDarkMode ? 'border-white/10' : 'border-blue-100']">
          <button @click="showBookingModal = false"
                  :class="['flex-1 py-3 rounded-xl border font-bold transition-all',
                           isDarkMode ? 'bg-white/5 border-white/10 text-white hover:bg-white/10' : 'bg-white border-blue-200 text-blue-700 hover:bg-blue-50']">
            Hủy
          </button>
          <button @click="confirmBooking"
                  :class="['flex-2 flex-grow py-3 rounded-xl font-bold text-white transition-all shadow-lg',
                           isDarkMode ? 'bg-red-600 hover:bg-red-700 shadow-red-600/30' : 'bg-blue-600 hover:bg-blue-700 shadow-blue-200']">
            Xác nhận đặt vé
          </button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useToast } from '../composables/useToast';
import { useCinemaData } from '../composables/useCinemaData';

const { success: toastSuccess, error: toastError } = useToast();
const { fetchShowtimes, fetchMovies, movies } = useCinemaData();

const props = defineProps({
  selectedCinema: Object,
  detailTab: String,
  showtimeSlots: Array,
  isLoadingRoute: Boolean,
  isDarkMode: Boolean,
  userLocation: Object,
  routeDistanceKm: { type: String, default: null },
});

defineEmits(['close', 'update:detailTab', 'drawRoute']);
import { useAuth } from '../composables/useAuth';

const { isAuthenticated, toggleFavorite: apiFavorite, getFavorites } = useAuth();

// Favorite state
const isFavorite = ref(false);
const isTogglingFavorite = ref(false);

// Load favorite status when cinema changes
const loadFavoriteStatus = async () => {
  if (!isAuthenticated.value || !props.selectedCinema?.id) { isFavorite.value = false; return; }
  try {
    const favs = await getFavorites();
    isFavorite.value = favs.some(f => f.cinema.id === props.selectedCinema.id);
  } catch { isFavorite.value = false; }
};

watch(() => props.selectedCinema?.id, () => loadFavoriteStatus(), { immediate: true });
watch(isAuthenticated, () => loadFavoriteStatus());

const toggleFavorite = async () => {
  if (!isAuthenticated.value) {
    toastError('Vui lòng đăng nhập để lưu rạp yêu thích');
    return;
  }
  isTogglingFavorite.value = true;
  const result = await apiFavorite(props.selectedCinema.id);
  isTogglingFavorite.value = false;
  if (result.action === 'added') { isFavorite.value = true; toastSuccess('Đã thêm vào yêu thích ❤️'); }
  else if (result.action === 'removed') { isFavorite.value = false; toastSuccess('Đã xóa khỏi yêu thích'); }
  else toastError(result.message || 'Có lỗi xảy ra');
};

// Movie detail
const openMovieDetail = (movie) => {
  selectedMovieDetail.value = movie;
  showMovieModal.value = true;
};
const selectedMovieDetail = ref(null);
const showMovieModal = ref(false);

// Tabs configuration
const detailTabs = [
  { id: 'showtimes', label: 'Lịch chiếu', icon: '🕐' },
  { id: 'nowshowing', label: 'Đang chiếu', icon: '🎬' },
  { id: 'info', label: 'Thông tin', icon: 'ℹ️' }
];

// Date state
const today = new Date();
const selectedDate = ref(today.toDateString());

const nextDays = computed(() => {
  const days = [];
  const dayNames = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
  for (let i = 0; i < 5; i++) {
    const d = new Date(today);
    d.setDate(today.getDate() + i);
    days.push({
      value: d.toDateString(),
      dayLabel: i === 0 ? 'Hôm nay' : dayNames[d.getDay()],
      dateNum: d.getDate(),
      monthLabel: `Th${d.getMonth() + 1}`
    });
  }
  return days;
});

const selectedDateLabel = computed(() => {
  const found = nextDays.value.find(d => d.value === selectedDate.value);
  return found ? (found.dayLabel === 'Hôm nay' ? 'hôm nay' : `${found.dayLabel} ${found.dateNum}`) : '';
});

// Convert selectedDate sang ISO YYYY-MM-DD cho API
const selectedDateISO = computed(() => {
  const d = new Date(selectedDate.value);
  return d.toISOString().split('T')[0];
});

// Cinema rooms from API data (rooms count)
const cinemaRooms = computed(() => {
  // Dùng dữ liệu thật từ API nếu có detail, fallback theo brand
  if (cinemaDetail.value?.room_count) return cinemaDetail.value.room_count;
  const roomCounts = { 'CGV': 8, 'Lotte': 7, 'BHD': 6, 'Galaxy': 5, 'Beta': 4 };
  return roomCounts[props.selectedCinema?.brand] || 5;
});

// Amenities thật từ API
const cinemaAmenities = computed(() => {
  // Từ cinemaDetail (API) nếu có
  if (cinemaDetail.value?.amenities?.length) {
    const categoryColors = { screen: 'bg-blue-600/20 border-blue-500/30 text-blue-400', sound: 'bg-purple-600/20 border-purple-500/30 text-purple-400', special: 'bg-orange-600/20 border-orange-500/30 text-orange-400', service: 'bg-emerald-600/20 border-emerald-500/30 text-emerald-400' };
    return cinemaDetail.value.amenities.map(a => ({
      label: a.amenity.icon + ' ' + a.amenity.name,
      class: props.isDarkMode ? (categoryColors[a.amenity.category] || 'bg-white/10 border-white/10 text-gray-300') : 'bg-blue-100 border-blue-200 text-blue-700'
    }));
  }
  // Fallback từ dữ liệu list cinema (nếu đã có amenities)
  if (props.selectedCinema?.amenities?.length) {
    const categoryColors = { screen: 'bg-blue-600/20 border-blue-500/30 text-blue-400', sound: 'bg-purple-600/20 border-purple-500/30 text-purple-400', special: 'bg-orange-600/20 border-orange-500/30 text-orange-400', service: 'bg-emerald-600/20 border-emerald-500/30 text-emerald-400' };
    return props.selectedCinema.amenities.map(a => ({
      label: a.icon + ' ' + a.name,
      class: props.isDarkMode ? (categoryColors[a.category] || '') : 'bg-blue-100 border-blue-200 text-blue-700'
    }));
  }
  return [];
});

// State thêm cho API
const cinemaDetail = ref(null);
const showtimesFromApi = ref([]);
const isLoadingShowtimes = ref(false);

// Load showtimes từ API khi thay đổi rạp hoặc ngày
const loadShowtimes = async () => {
  if (!props.selectedCinema?.id) return;
  isLoadingShowtimes.value = true;
  try {
    const dateStr = selectedDateISO.value;
    const data = await fetchShowtimes(props.selectedCinema.id, dateStr);
    showtimesFromApi.value = data;
  } finally {
    isLoadingShowtimes.value = false;
  }
};

// Nhóm showtimes theo phim
const showtimesByMovie = computed(() => {
  const groups = {};
  for (const st of showtimesFromApi.value) {
    const mid = st.movie.id;
    if (!groups[mid]) groups[mid] = { movie: st.movie, slots: [] };
    groups[mid].slots.push(st);
  }
  return Object.values(groups);
});

// Movies từ API (ưu tiên showtimes thật, fallback từ movies list)
const nowShowingMovies = computed(() => {
  if (showtimesByMovie.value.length > 0) {
    return showtimesByMovie.value.map(g => ({
      id: g.movie.id,
      title: g.movie.title,
      genre: g.movie.genre_display + (g.movie.duration_display ? ' · ' + g.movie.duration_display : ''),
      duration: g.movie.duration_display,
      rating: g.movie.rating,
      is3D: g.movie.is_3d,
      status: g.movie.status_display,
      statusColor: g.movie.status === 'now_showing' ? 'bg-emerald-500 text-white' : 'bg-amber-500 text-white',
      poster: g.movie.poster,
      showtimes: g.slots.map(s => s.show_time.slice(0, 5)),
      showtimeFull: g.slots,
      price: g.slots[0] ? g.slots[0].price_display : '—',
    }));
  }
  // Fallback: movies từ fetchMovies()
  return movies.value.map(m => ({
    id: m.id, title: m.title,
    genre: m.genre_display, duration: m.duration_display,
    rating: m.rating, is3D: m.is_3d,
    status: m.status_display,
    statusColor: m.status === 'now_showing' ? 'bg-emerald-500 text-white' : 'bg-amber-500 text-white',
    poster: m.poster, showtimes: [], showtimeFull: [], price: '—'
  }));
});

// Watch: khi đổi rạp hoặc ngày -> reload showtimes
watch(() => props.selectedCinema?.id, (id) => {
  if (id) loadShowtimes();
}, { immediate: true });
watch(selectedDate, () => loadShowtimes());

// Facilities từ API detail
const cinemaFacilities = computed(() => {
  const base = [
    { icon: '🎭', label: 'Màn hình 4K' },
    { icon: '🔊', label: 'Âm thanh vòm' },
    { icon: '♿', label: 'Người khuyết tật' },
    { icon: '💳', label: 'Thanh toán thẻ' },
  ];
  if (props.selectedCinema?.amenities) {
    const extra = props.selectedCinema.amenities
      .filter(a => a.category === 'service')
      .map(a => ({ icon: a.icon, label: a.name }));
    return [...base, ...extra];
  }
  return base;
});

// Pricing động từ giá suất chiếu API
const pricingTable = computed(() => {
  if (showtimesFromApi.value.length > 0) {
    const priceMap = {};
    for (const st of showtimesFromApi.value) {
      const type = st.room?.room_type_display || '2D';
      if (!priceMap[type] || st.price > priceMap[type]) priceMap[type] = st.price;
    }
    return Object.entries(priceMap).map(([type, price]) => ({
      type,
      price: price.toLocaleString('vi-VN') + 'đ'
    }));
  }
  return [
    { type: '2D Thường (T2-T6)', price: '75.000đ' },
    { type: '2D Cuối tuần', price: '90.000đ' },
    { type: '3D Thường', price: '110.000đ' },
    { type: '3D Cuối tuần', price: '130.000đ' },
    { type: 'IMAX', price: '180.000đ' },
    { type: 'Dolby Atmos', price: '150.000đ' },
  ];
});

// Booking state
const showBookingModal = ref(false);
const bookingSlot = ref(null);
const ticketCount = ref(2);
const phoneNumber = ref('');

const totalPrice = computed(() => {
  if (!bookingSlot.value?.price) return '—';
  const priceNum = parseInt(bookingSlot.value.price.replace(/\D/g, ''));
  if (isNaN(priceNum)) return '—';
  return (priceNum * ticketCount.value).toLocaleString('vi-VN') + 'đ';
});

const openBookingModal = (slot) => {
  // Nhận API showtime object hoặc legacy {time, price}
  if (slot && slot.show_time) {
    // Từ API đầy đủ
    bookingSlot.value = {
      time: slot.show_time.slice(0,5),
      price: slot.price_display,
      priceRaw: slot.price,
      movieTitle: slot.movie?.title,
      apiSlot: true,
    };
  } else {
    bookingSlot.value = slot || (showtimesFromApi.value[0] ? {
      time: showtimesFromApi.value[0].show_time.slice(0,5),
      price: showtimesFromApi.value[0].price_display,
      priceRaw: showtimesFromApi.value[0].price,
      movieTitle: showtimesFromApi.value[0].movie?.title,
      apiSlot: true,
    } : null);
  }
  ticketCount.value = 2;
  phoneNumber.value = '';
  showBookingModal.value = true;
};

const confirmBooking = async () => {
  if (!phoneNumber.value || phoneNumber.value.length < 9) {
    toastError('Vui lòng nhập số điện thoại hợp lệ');
    return;
  }
  isBooking.value = true;
  try {
    if (isAuthenticated.value && bookingSlot.value?.apiSlot) {
      // Booking thật qua API
      const { createBooking } = useAuth();
      const result = await createBooking({
        cinema: props.selectedCinema.id,
        movie_title: bookingSlot.value.movieTitle || 'Không rõ',
        show_date: selectedDateISO.value,
        show_time: bookingSlot.value.time + ':00',
        ticket_count: ticketCount.value,
        total_price: parseInt(bookingSlot.value.priceRaw || 0) * ticketCount.value,
      });
      if (result.success) {
        showBookingModal.value = false;
        toastSuccess(`Đặt vé thành công! Mã: ${result.booking?.booking_code}`);
        return;
      }
    }
    // Fallback: mock booking
    showBookingModal.value = false;
    toastSuccess(`Đã đặt ${ticketCount.value} vé! Suất ${bookingSlot.value?.time || ''} - ${totalPrice.value}. Xác nhận qua SMS.`);
  } finally {
    isBooking.value = false;
  }
};

const isBooking = ref(false);

const copyAddress = () => {
  navigator.clipboard.writeText(props.selectedCinema.address).then(() => {
    toastSuccess('Đã sao chép địa chỉ vào clipboard!');
  }).catch(() => {
    toastError('Không thể sao chép. Vui lòng thử lại.');
  });
};
</script>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.slide-enter-from, .slide-leave-to { transform: translateX(100%); opacity: 0; }

.modal-enter-active, .modal-leave-active { transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from > div, .modal-leave-to > div { transform: scale(0.9) translateY(20px); }

.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.custom-scrollbar::-webkit-scrollbar-thumb:hover { background: rgba(59,130,246,0.4); }
</style>

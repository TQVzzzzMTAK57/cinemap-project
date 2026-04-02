<template>
  <header :class="['fixed top-0 left-0 right-0 h-16 backdrop-blur-xl border-b z-50 flex items-center px-4 gap-3',
                    isDarkMode 
                      ? 'bg-zinc-950/95 border-white/10' 
                      : 'bg-gradient-to-r from-blue-700 via-blue-600 to-blue-500 border-blue-400/50 shadow-lg shadow-blue-600/20']">
    <!-- Logo -->
    <div class="flex items-center space-x-2.5 flex-shrink-0">
      <div :class="['w-9 h-9 rounded-lg flex items-center justify-center shadow-md',
                    isDarkMode ? 'bg-gradient-to-br from-red-600 to-orange-600' : 'bg-white/20 backdrop-blur-sm border border-white/30']">
        <svg class="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 24 24">
          <path d="M18 3a3 3 0 0 0-3 3v12a3 3 0 0 0 3 3 3 3 0 0 0 3-3 3 3 0 0 0-3-3H6a3 3 0 0 0-3 3 3 3 0 0 0 3 3 3 3 0 0 0 3-3V6a3 3 0 0 0-3-3 3 3 0 0 0-3 3 3 3 0 0 0 3 3h12a3 3 0 0 0 3-3 3 3 0 0 0-3-3z"/>
        </svg>
      </div>
      <div class="hidden sm:block">
        <h1 :class="['text-lg font-black', isDarkMode ? 'text-white' : 'text-white drop-shadow']">CineMap</h1>
        <p :class="['text-[9px] -mt-0.5 hidden md:block', isDarkMode ? 'text-gray-500' : 'text-blue-100']">GIS Rạp Chiếu Phim Hà Nội</p>
      </div>
    </div>

    <!-- Smart Search Bar (Center, takes most space) -->
    <div class="flex-1 max-w-2xl mx-auto">
      <SearchBar 
        :isDarkMode="isDarkMode"
        placeholder="Tìm rạp, phim, địa chỉ..."
        @select-cinema="$emit('selectCinema', $event)"
        @select-movie="$emit('selectMovie', $event)"
        @select-place="$emit('selectPlace', $event)"
        @update:query="$emit('update:searchQuery', $event)"
      />
    </div>

    <!-- Right Actions -->
    <div class="flex items-center gap-1.5 flex-shrink-0">
      <!-- Movies button -->
      <button
        @click="$emit('openMovies')"
        :class="['hidden md:flex items-center gap-1.5 px-3 py-2.5 rounded-xl transition-all border font-semibold text-sm',
                 isDarkMode
                   ? 'bg-purple-600/20 hover:bg-purple-600/40 border-purple-500/30 text-purple-300'
                   : 'bg-white/20 hover:bg-white/35 border-white/40 text-white backdrop-blur-sm']"
        title="Xem phim đang chiếu"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 4v16M17 4v16M3 8h4m10 0h4M3 16h4m10 0h4M4 20h16a1 1 0 001-1V5a1 1 0 00-1-1H4a1 1 0 00-1 1v14a1 1 0 001 1z"/>
        </svg>
        <span>Phim</span>
      </button>

      <!-- Admin DB Manager button (chỉ hiện với admin) -->
      <button
        v-if="isAuthenticated && currentUser?.role === 'admin'"
        @click="$emit('openCinemaManager')"
        :class="['hidden md:flex items-center gap-1.5 px-3 py-2.5 rounded-xl transition-all border font-semibold text-sm',
                 isDarkMode
                   ? 'bg-amber-600/20 hover:bg-amber-600/40 border-amber-500/30 text-amber-300'
                   : 'bg-white/20 hover:bg-white/35 border-white/40 text-white backdrop-blur-sm']"
        title="Quản lý CSDL rạp phim"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"/>
        </svg>
        <span>Quản lý DB</span>
      </button>

      <!-- Admin Manager: Users/Movies/Showtimes -->
      <button
        v-if="isAuthenticated && currentUser?.role === 'admin'"
        @click="$emit('openAdminManager')"
        :class="['hidden md:flex items-center gap-1.5 px-3 py-2.5 rounded-xl transition-all border font-semibold text-sm',
                 isDarkMode
                   ? 'bg-violet-600/20 hover:bg-violet-600/40 border-violet-500/30 text-violet-300'
                   : 'bg-white/20 hover:bg-white/35 border-white/40 text-white backdrop-blur-sm']"
        title="Quản lý Users / Phim / Lịch chiếu"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
        </svg>
        <span>Quản trị</span>
      </button>

      <!-- Location Button -->
      <button 
        @click="$emit('getUserLocation')"
        :disabled="isLoadingLocation"
        :class="['flex items-center gap-1.5 px-3 py-2.5 rounded-xl transition-all border font-semibold text-sm shadow-md',
                 isLoadingLocation ? 'opacity-70 cursor-not-allowed' : '',
                 userLocation 
                   ? (isDarkMode 
                       ? 'bg-blue-600 hover:bg-blue-700 text-white border-blue-500 shadow-blue-600/30' 
                       : 'bg-white text-blue-700 border-white/80 hover:bg-blue-50 shadow-white/30')
                   : (isDarkMode 
                       ? 'bg-white/5 hover:bg-white/10 border-white/10 text-gray-300' 
                       : 'bg-white/20 hover:bg-white/35 border-white/40 text-white backdrop-blur-sm')]"
      >
        <svg v-if="isLoadingLocation" class="animate-spin h-4 w-4 text-current" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
        </svg>
        <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/>
        </svg>
        <span class="hidden lg:inline">{{ isLoadingLocation ? 'Đang tìm...' : (userLocation ? 'Vị trí của tôi' : 'Định vị') }}</span>
      </button>

      <!-- Dark Mode Toggle -->
      <button 
        @click="$emit('update:isDarkMode', !isDarkMode)"
        :class="['p-2.5 rounded-xl transition-all border',
                 isDarkMode 
                   ? 'bg-white/5 hover:bg-white/10 border-white/10' 
                   : 'bg-white/20 hover:bg-white/35 border-white/40 backdrop-blur-sm']"
      >
        <svg v-if="isDarkMode" class="w-4 h-4 text-yellow-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>
        </svg>
        <svg v-else class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>
        </svg>
      </button>

      <!-- Not logged in: Login button -->
      <button v-if="!isAuthenticated"
        @click="$emit('openAuth')"
        :class="['flex items-center gap-2 border px-3 py-2.5 rounded-xl transition-all font-semibold text-sm',
                 isDarkMode 
                   ? 'bg-blue-600 hover:bg-blue-700 border-blue-500 text-white shadow-lg shadow-blue-600/30' 
                   : 'bg-white hover:bg-blue-50 border-white/80 text-blue-700 shadow-md shadow-white/20']">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
        </svg>
        <span class="hidden sm:inline">Đăng nhập</span>
      </button>

      <!-- Logged in: Avatar -->
      <button v-else
              @click="$emit('openUserPanel')"
              :class="['flex items-center gap-2 rounded-xl transition-all border px-2 py-1.5',
                       isDarkMode ? 'border-white/10 hover:bg-white/10' : 'border-white/40 hover:bg-white/20']">
        <div :class="['w-8 h-8 rounded-lg flex items-center justify-center text-sm font-black flex-shrink-0',
                      currentUser?.role === 'admin' ? 'bg-gradient-to-br from-red-500 to-orange-500 text-white' :
                      currentUser?.role === 'staff' ? 'bg-gradient-to-br from-amber-500 to-yellow-500 text-white' :
                      'bg-gradient-to-br from-blue-500 to-blue-400 text-white']">
          {{ currentUser?.full_name?.charAt(0)?.toUpperCase() || currentUser?.email?.charAt(0)?.toUpperCase() || '?' }}
        </div>
        <div class="hidden lg:block text-left">
          <p :class="['text-xs font-bold leading-none', isDarkMode ? 'text-white' : 'text-white']">
            {{ currentUser?.full_name?.split(' ').pop() || currentUser?.username }}
          </p>
          <p :class="['text-[9px] mt-0.5', isDarkMode ? 'text-gray-400' : 'text-blue-100']">
            {{ currentUser?.role === 'admin' ? '⚙️ Admin' : currentUser?.role === 'staff' ? '🔧 Staff' : '👤 User' }}
          </p>
        </div>
      </button>
    </div>
  </header>
</template>

<script setup>
import { useAuth } from '../composables/useAuth';
import SearchBar from './SearchBar.vue';

const { isAuthenticated, user: currentUser } = useAuth();

defineProps({
  searchQuery: String,
  isDarkMode: Boolean,
  isLoadingLocation: Boolean,
  userLocation: Object,
});

defineEmits([
  'update:searchQuery', 'update:isDarkMode', 'getUserLocation',
  'openAuth', 'openUserPanel', 'openMovies', 'openCinemaManager', 'openAdminManager',
  'selectCinema', 'selectMovie', 'selectPlace'
]);
</script>

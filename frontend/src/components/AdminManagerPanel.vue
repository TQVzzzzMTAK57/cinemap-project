<template>
  <Transition name="slide-up">
    <div v-if="show" class="fixed inset-0 z-[90] flex flex-col">
      <div class="absolute inset-0 bg-black/60 backdrop-blur-sm" @click="$emit('close')"></div>
      <div :class="['relative mx-auto w-full max-w-7xl h-[96vh] mt-[2vh] rounded-2xl border shadow-2xl flex flex-col overflow-hidden',
                    isDarkMode ? 'bg-zinc-950 border-white/10' : 'bg-gray-50 border-blue-100']">
        <div class="h-1 bg-gradient-to-r from-violet-600 via-blue-500 to-cyan-400 flex-shrink-0"></div>

        <!-- Header -->
        <div :class="['flex items-center gap-4 px-6 py-3 border-b flex-shrink-0',
                      isDarkMode ? 'border-white/10 bg-zinc-900/60' : 'border-gray-200 bg-white']">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-violet-600 to-blue-600 flex items-center justify-center">
            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
            </svg>
          </div>
          <div>
            <h2 :class="['text-base font-black', isDarkMode ? 'text-white' : 'text-gray-900']">Trung tâm Quản trị</h2>
            <p :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-gray-400']">Quản lý toàn bộ hệ thống CineMap</p>
          </div>

          <!-- Stats pills -->
          <div class="flex items-center gap-2 ml-2">
            <div v-for="s in quickStats" :key="s.label" :class="['px-2.5 py-1 rounded-lg text-center', isDarkMode ? 'bg-white/5' : 'bg-gray-100']">
              <div :class="['text-sm font-black', s.color]">{{ s.value }}</div>
              <div class="text-[9px] text-gray-500">{{ s.label }}</div>
            </div>
          </div>

          <!-- Tabs -->
          <div :class="['ml-auto flex items-center gap-1 p-1 rounded-xl', isDarkMode ? 'bg-white/5' : 'bg-gray-100']">
            <button v-for="tab in tabs" :key="tab.id" @click="activeTab = tab.id"
                    :class="['flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-semibold transition-all',
                             activeTab === tab.id
                               ? (isDarkMode ? 'bg-white/15 text-white shadow' : 'bg-white text-gray-900 shadow')
                               : (isDarkMode ? 'text-gray-400 hover:text-white' : 'text-gray-500 hover:text-gray-700')]">
              <span>{{ tab.icon }}</span>{{ tab.label }}
              <span :class="['text-[10px] font-black px-1.5 rounded-full', tab.badgeClass]">{{ tab.count }}</span>
            </button>
          </div>

          <button @click="$emit('close')" :class="['p-2 rounded-xl', isDarkMode ? 'hover:bg-white/10 text-gray-400' : 'hover:bg-gray-100 text-gray-500']">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
          </button>
        </div>

        <!-- Content -->
        <div class="flex-1 overflow-hidden">
          <UsersTab v-if="activeTab==='users'" :isDarkMode="isDarkMode" @stats-updated="loadStats"/>
          <MoviesTab v-if="activeTab==='movies'" :isDarkMode="isDarkMode" @stats-updated="loadStats"/>
          <ShowtimesTab v-if="activeTab==='showtimes'" :isDarkMode="isDarkMode"/>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import UsersTab from './admin/UsersTab.vue';
import MoviesTab from './admin/MoviesTab.vue';
import ShowtimesTab from './admin/ShowtimesTab.vue';
import { useAuth } from '../composables/useAuth';

const props = defineProps({ show: Boolean, isDarkMode: Boolean });
const emit = defineEmits(['close']);

const API = 'http://localhost:8001/api';
const { accessToken } = useAuth();
const activeTab = ref('users');
const statsData = ref({});

const tabs = computed(() => [
  { id: 'users', label: 'Người dùng', icon: '👤', count: statsData.value?.users?.total ?? '…', badgeClass: 'bg-blue-500/20 text-blue-400' },
  { id: 'movies', label: 'Phim', icon: '🎬', count: (statsData.value?.movies?.now_showing ?? 0) + (statsData.value?.movies?.coming_soon ?? 0), badgeClass: 'bg-purple-500/20 text-purple-400' },
  { id: 'showtimes', label: 'Lịch chiếu', icon: '🕐', count: statsData.value?.bookings?.total ?? '…', badgeClass: 'bg-emerald-500/20 text-emerald-400' },
]);

const quickStats = computed(() => [
  { label: 'Users', value: statsData.value?.users?.total ?? '—', color: 'text-blue-400' },
  { label: 'Phim', value: (statsData.value?.movies?.now_showing ?? 0) + (statsData.value?.movies?.coming_soon ?? 0), color: 'text-purple-400' },
  { label: 'Bookings', value: statsData.value?.bookings?.total ?? '—', color: 'text-emerald-400' },
]);

const loadStats = async () => {
  try {
    const r = await fetch(`${API}/admin-api/stats/`, { headers: { Authorization: `Bearer ${accessToken.value}` } });
    if (r.ok) statsData.value = await r.json();
  } catch {}
};

watch(() => props.show, v => { if (v) { loadStats(); activeTab.value = 'users'; } });
</script>

<style scoped>
.slide-up-enter-active, .slide-up-leave-active { transition: all 0.35s cubic-bezier(0.4,0,0.2,1); }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(30px) scale(0.98); }
</style>

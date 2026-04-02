<template>
  <Transition name="slide">
    <aside v-if="show"
           :class="['fixed right-0 top-16 bottom-0 w-full max-w-[400px] border-l z-40 shadow-2xl overflow-y-auto custom-scrollbar flex flex-col',
                    isDarkMode ? 'bg-zinc-950/95 border-white/10 backdrop-blur-2xl' : 'bg-white border-blue-100']">

      <!-- Header gradient bar -->
      <div class="h-1 bg-gradient-to-r from-blue-600 via-purple-500 to-pink-500 flex-shrink-0"></div>

      <!-- Close Button -->
      <button @click="$emit('close')"
              :class="['absolute top-5 right-4 p-2 rounded-full transition-all z-10',
                       isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-blue-400 hover:text-blue-700 hover:bg-blue-50']">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
        </svg>
      </button>

      <!-- Profile Header -->
      <div :class="['p-5 flex-shrink-0', isDarkMode ? 'bg-gradient-to-b from-zinc-900 to-transparent' : 'bg-gradient-to-b from-blue-50 to-transparent']">
        <div class="flex items-center gap-4">
          <!-- Avatar -->
          <div class="relative">
            <div :class="['w-16 h-16 rounded-2xl flex items-center justify-center text-2xl font-black flex-shrink-0 shadow-lg',
                          roleGradient]">
              {{ user?.full_name?.charAt(0)?.toUpperCase() || user?.email?.charAt(0)?.toUpperCase() || '?' }}
            </div>
            <!-- Role badge -->
            <span :class="['absolute -bottom-1 -right-1 text-[9px] font-black px-1.5 py-0.5 rounded-full border text-white',
                           user?.role === 'admin' ? 'bg-red-600 border-red-700' :
                           user?.role === 'staff' ? 'bg-amber-600 border-amber-700' : 'bg-blue-600 border-blue-700']">
              {{ user?.role === 'admin' ? 'ADMIN' : user?.role === 'staff' ? 'STAFF' : 'USER' }}
            </span>
          </div>
          <div class="flex-1 min-w-0">
            <h3 :class="['font-black text-lg truncate', isDarkMode ? 'text-white' : 'text-blue-900']">
              {{ user?.full_name || user?.username }}
            </h3>
            <p :class="['text-sm truncate', isDarkMode ? 'text-gray-400' : 'text-blue-500']">{{ user?.email }}</p>
            <div class="flex items-center gap-3 mt-1">
              <span :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
                {{ user?.favorites_count || 0 }} yêu thích
              </span>
              <span :class="['text-xs', isDarkMode ? 'text-gray-600' : 'text-blue-200']">•</span>
              <span :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
                {{ user?.bookings_count || 0 }} vé đã đặt
              </span>
            </div>
          </div>
        </div>

        <!-- Panel Tabs -->
        <div :class="['flex mt-4 rounded-xl p-1 gap-1 flex-wrap', isDarkMode ? 'bg-white/5' : 'bg-blue-50']">
          <button v-for="tab in panelTabs" :key="tab.id"
                  @click="activeTab = tab.id"
                  :class="['flex-1 px-2 py-2 rounded-lg text-xs font-bold transition-all flex items-center justify-center gap-1 min-w-[60px]',
                           activeTab === tab.id
                             ? (isDarkMode ? 'bg-white/15 text-white shadow' : 'bg-white text-blue-700 shadow-sm')
                             : (isDarkMode ? 'text-gray-400 hover:text-gray-200' : 'text-blue-400 hover:text-blue-600')]">
            <span>{{ tab.icon }}</span>
            <span>{{ tab.label }}</span>
          </button>
        </div>
      </div>

      <!-- Tab Content -->
      <div class="flex-1 overflow-y-auto custom-scrollbar p-4">

        <!-- ── PROFILE TAB ── -->
        <div v-if="activeTab === 'profile'" class="space-y-4">
          <div :class="['rounded-2xl border p-4', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50/60 border-blue-100']">
            <h4 :class="['text-xs font-bold uppercase tracking-wider mb-3', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Thông tin cá nhân</h4>
            <div class="space-y-3">
              <div class="grid grid-cols-2 gap-2">
                <div>
                  <label :class="labelClass">Họ</label>
                  <input v-model="profileForm.last_name" :class="inputClass" placeholder="Nguyễn" />
                </div>
                <div>
                  <label :class="labelClass">Tên</label>
                  <input v-model="profileForm.first_name" :class="inputClass" placeholder="Văn A" />
                </div>
              </div>
              <div>
                <label :class="labelClass">Số điện thoại</label>
                <input v-model="profileForm.phone" :class="inputClass" placeholder="0901234567" />
              </div>
              <div>
                <label :class="labelClass">Ngày sinh</label>
                <input v-model="profileForm.date_of_birth" type="date" :class="inputClass" />
              </div>
              <button @click="saveProfile" :disabled="isSavingProfile"
                      :class="['w-full py-2.5 rounded-xl font-bold text-sm text-white transition-all',
                               'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800',
                               'shadow-md shadow-blue-500/20 disabled:opacity-60']">
                {{ isSavingProfile ? 'Đang lưu...' : 'Lưu thông tin' }}
              </button>
            </div>
          </div>

          <!-- Change Password -->
          <div :class="['rounded-2xl border p-4', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50/60 border-blue-100']">
            <h4 :class="['text-xs font-bold uppercase tracking-wider mb-3', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Đổi mật khẩu</h4>
            <div class="space-y-2">
              <input v-model="pwForm.old_password" type="password" :class="inputClass" placeholder="Mật khẩu hiện tại" />
              <input v-model="pwForm.new_password" type="password" :class="inputClass" placeholder="Mật khẩu mới" />
              <input v-model="pwForm.new_password2" type="password" :class="inputClass" placeholder="Xác nhận mật khẩu mới" />
              <button @click="savePassword"
                      :class="['w-full py-2.5 rounded-xl font-bold text-sm text-white transition-all',
                               'bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-700 hover:to-orange-700',
                               'shadow-md shadow-amber-500/20']">
                Đổi mật khẩu
              </button>
            </div>
          </div>
        </div>

        <!-- ── FAVORITES TAB ── -->
        <div v-else-if="activeTab === 'favorites'" class="space-y-3">
          <div v-if="isLoadingFavorites" class="space-y-2">
            <div v-for="i in 3" :key="i" :class="['rounded-xl h-16 animate-pulse', isDarkMode ? 'bg-white/5' : 'bg-blue-50']"></div>
          </div>
          <div v-else-if="favorites.length === 0"
               :class="['text-center py-12', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
            <div class="text-4xl mb-2">❤️</div>
            <p class="text-sm font-medium">Chưa có rạp yêu thích</p>
            <p class="text-xs mt-1">Nhấn vào icon trái tim để lưu rạp</p>
          </div>
          <div v-else v-for="fav in favorites" :key="fav.id"
               :class="['rounded-xl border p-3 flex items-center gap-3 cursor-pointer transition-all hover:scale-[1.01]',
                        isDarkMode ? 'bg-white/5 border-white/10 hover:bg-white/10' : 'bg-blue-50/60 border-blue-100 hover:bg-blue-100']"
               @click="$emit('select-cinema', fav.cinema)">
            <img :src="fav.cinema.image || ''" :alt="fav.cinema.name" class="w-12 h-12 rounded-lg object-cover flex-shrink-0"
                 @error="$event.target.src='https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=100'" />
            <div class="flex-1 min-w-0">
              <p :class="['font-bold text-sm truncate', isDarkMode ? 'text-white' : 'text-blue-900']">{{ fav.cinema.name }}</p>
              <p :class="['text-xs truncate', isDarkMode ? 'text-gray-400' : 'text-blue-500']">{{ fav.cinema.address }}</p>
            </div>
            <button @click.stop="removeFavorite(fav.cinema.id)"
                    :class="['p-1.5 rounded-lg transition-all', isDarkMode ? 'text-red-400 hover:bg-red-500/20' : 'text-red-500 hover:bg-red-50']">
              <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clip-rule="evenodd"/>
              </svg>
            </button>
          </div>
        </div>

        <!-- ── BOOKINGS TAB ── -->
        <div v-else-if="activeTab === 'bookings'" class="space-y-3">
          <div v-if="isLoadingBookings" class="space-y-2">
            <div v-for="i in 3" :key="i" :class="['rounded-xl h-20 animate-pulse', isDarkMode ? 'bg-white/5' : 'bg-blue-50']"></div>
          </div>
          <div v-else-if="bookings.length === 0"
               :class="['text-center py-12', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
            <div class="text-4xl mb-2">🎟️</div>
            <p class="text-sm font-medium">Chưa có lịch sử đặt vé</p>
          </div>
          <div v-else v-for="b in bookings" :key="b.id"
               :class="['rounded-xl border p-3', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50/60 border-blue-100']">
            <div class="flex items-start justify-between mb-2">
              <div>
                <p :class="['font-bold text-sm', isDarkMode ? 'text-white' : 'text-blue-900']">{{ b.movie_title }}</p>
                <p :class="['text-xs mt-0.5', isDarkMode ? 'text-gray-400' : 'text-blue-500']">{{ b.cinema_name }}</p>
              </div>
              <span :class="['text-[10px] font-black px-2 py-1 rounded-full',
                             b.status === 'confirmed' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' :
                             b.status === 'cancelled' ? 'bg-red-500/20 text-red-400 border border-red-500/30' :
                             'bg-amber-500/20 text-amber-400 border border-amber-500/30']">
                {{ b.status_display }}
              </span>
            </div>
            <div :class="['flex items-center justify-between text-xs', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
              <span>{{ b.show_date }} {{ b.show_time?.slice(0,5) }}</span>
              <span>{{ b.ticket_count }} vé · <strong :class="isDarkMode ? 'text-yellow-400' : 'text-blue-700'">{{ b.total_price_display }}</strong></span>
            </div>
            <div :class="['text-[10px] mt-1.5 font-mono', isDarkMode ? 'text-gray-600' : 'text-blue-300']">
              Mã: {{ b.booking_code }}
            </div>
          </div>
        </div>

        <!-- ── ADMIN TAB ── -->
        <div v-else-if="activeTab === 'admin'" class="space-y-4">
          <!-- Stats cards -->
          <div v-if="adminStats" class="grid grid-cols-2 gap-2">
            <div :class="statCardClass" v-for="s in statItems" :key="s.label">
              <div :class="['text-xl font-black', s.color]">{{ s.value }}</div>
              <div :class="['text-[10px] font-medium mt-0.5', isDarkMode ? 'text-gray-500' : 'text-blue-400']">{{ s.label }}</div>
            </div>
          </div>

          <!-- User Management -->
          <div :class="['rounded-2xl border p-4', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50/60 border-blue-100']">
            <div class="flex items-center justify-between mb-3">
              <h4 :class="['text-xs font-bold uppercase tracking-wider', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Quản lý người dùng</h4>
              <span :class="['text-xs px-2 py-0.5 rounded-full', isDarkMode ? 'bg-white/10 text-gray-300' : 'bg-blue-100 text-blue-700']">
                {{ adminUsers.length }} users
              </span>
            </div>
            <!-- Search -->
            <input v-model="adminSearch" :class="inputClass + ' mb-3'" placeholder="Tìm kiếm email, username..." @input="searchUsers" />
            <!-- User list -->
            <div class="space-y-2 max-h-64 overflow-y-auto custom-scrollbar">
              <div v-for="u in adminUsers" :key="u.id"
                   :class="['rounded-xl border p-2.5 flex items-center gap-2.5',
                            isDarkMode ? 'bg-white/5 border-white/5' : 'bg-white border-blue-100']">
                <div :class="['w-8 h-8 rounded-lg flex items-center justify-center text-xs font-black flex-shrink-0',
                              u.role === 'admin' ? 'bg-red-600/20 text-red-400' :
                              u.role === 'staff' ? 'bg-amber-600/20 text-amber-400' : 'bg-blue-600/20 text-blue-400']">
                  {{ u.email?.charAt(0)?.toUpperCase() }}
                </div>
                <div class="flex-1 min-w-0">
                  <p :class="['text-xs font-bold truncate', isDarkMode ? 'text-white' : 'text-blue-900']">{{ u.full_name || u.username }}</p>
                  <p :class="['text-[10px] truncate', isDarkMode ? 'text-gray-500' : 'text-blue-400']">{{ u.email }}</p>
                </div>
                <!-- Role selector -->
                <select v-if="u.id !== currentUser?.id"
                        :value="u.role"
                        @change="changeUserRole(u, $event.target.value)"
                        :class="['text-[10px] border rounded-lg px-1.5 py-1 font-bold focus:outline-none',
                                 isDarkMode ? 'bg-zinc-800 border-white/10 text-gray-300' : 'bg-white border-blue-200 text-blue-700']">
                  <option value="user">User</option>
                  <option value="staff">Staff</option>
                  <option value="admin">Admin</option>
                </select>
                <!-- Toggle active -->
                <button v-if="u.id !== currentUser?.id"
                        @click="toggleUserActive(u)"
                        :class="['p-1 rounded-lg text-[10px] font-bold transition-all',
                                 u.is_active
                                   ? (isDarkMode ? 'bg-emerald-500/20 text-emerald-400 hover:bg-red-500/20 hover:text-red-400' : 'bg-emerald-100 text-emerald-600 hover:bg-red-100 hover:text-red-600')
                                   : (isDarkMode ? 'bg-red-500/20 text-red-400 hover:bg-emerald-500/20 hover:text-emerald-400' : 'bg-red-100 text-red-600 hover:bg-emerald-100 hover:text-emerald-600')]"
                        :title="u.is_active ? 'Vô hiệu hóa' : 'Kích hoạt'">
                  {{ u.is_active ? '✓' : '✗' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Logout Button -->
      <div :class="['p-4 border-t flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-blue-100']">
        <button @click="handleLogout"
                :class="['w-full py-3 rounded-xl font-bold text-sm transition-all border flex items-center justify-center gap-2',
                         isDarkMode ? 'border-red-500/30 text-red-400 hover:bg-red-500/10' : 'border-red-200 text-red-500 hover:bg-red-50']">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"/>
          </svg>
          Đăng xuất
        </button>
      </div>
    </aside>
  </Transition>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useAuth } from '../composables/useAuth';
import { useToast } from '../composables/useToast';

const props = defineProps({ show: Boolean, isDarkMode: Boolean });
const emit = defineEmits(['close', 'select-cinema', 'logged-out']);

const { user: currentUser, logout, updateProfile, changePassword, getFavorites, toggleFavorite, getBookings, adminGetUsers, adminUpdateUser, adminGetStats } = useAuth();
const { success: toastSuccess, error: toastError } = useToast();

const user = currentUser;

// Tabs - hiển thị admin tab nếu có role
const panelTabs = computed(() => {
  const tabs = [
    { id: 'profile', label: 'Hồ sơ', icon: '👤' },
    { id: 'favorites', label: 'Yêu thích', icon: '❤️' },
    { id: 'bookings', label: 'Lịch sử', icon: '🎟️' },
  ];
  if (user.value?.role === 'admin' || user.value?.is_superuser) {
    tabs.push({ id: 'admin', label: 'Admin', icon: '⚙️' });
  }
  return tabs;
});

const activeTab = ref('profile');

// Profile form
const profileForm = ref({ first_name: '', last_name: '', phone: '', date_of_birth: '' });
const isSavingProfile = ref(false);
const pwForm = ref({ old_password: '', new_password: '', new_password2: '' });

// Favorites
const favorites = ref([]);
const isLoadingFavorites = ref(false);

// Bookings
const bookings = ref([]);
const isLoadingBookings = ref(false);

// Admin
const adminUsers = ref([]);
const adminStats = ref(null);
const adminSearch = ref('');

// Computed styles
const inputClass = computed(() =>
  `w-full border rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-blue-500/40 transition-all ` +
  (props.isDarkMode
    ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:border-blue-500/50'
    : 'bg-white border-blue-200 text-blue-900 placeholder-blue-300 focus:border-blue-500')
);
const labelClass = computed(() =>
  `text-[10px] font-bold block mb-1 uppercase tracking-wider ` + (props.isDarkMode ? 'text-gray-500' : 'text-blue-500')
);
const statCardClass = computed(() =>
  `rounded-xl border p-3 text-center ` + (props.isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100')
);

const roleGradient = computed(() => {
  const role = user.value?.role;
  if (role === 'admin') return 'bg-gradient-to-br from-red-500 to-orange-500 text-white';
  if (role === 'staff') return 'bg-gradient-to-br from-amber-500 to-yellow-500 text-white';
  return 'bg-gradient-to-br from-blue-600 to-blue-400 text-white';
});

const statItems = computed(() => {
  if (!adminStats.value) return [];
  return [
    { label: 'Tổng users', value: adminStats.value.users.total, color: 'text-blue-400' },
    { label: 'Users mới hôm nay', value: adminStats.value.users.new_today, color: 'text-emerald-400' },
    { label: 'Phim đang chiếu', value: adminStats.value.movies.now_showing, color: 'text-purple-400' },
    { label: 'Vé đã đặt', value: adminStats.value.bookings.total, color: 'text-yellow-400' },
  ];
});

// Init profile form when user loads
watch(user, (u) => {
  if (u) {
    profileForm.value = {
      first_name: u.first_name || '',
      last_name: u.last_name || '',
      phone: u.phone || '',
      date_of_birth: u.date_of_birth || '',
    };
  }
}, { immediate: true });

// Load data when tab changes
watch(activeTab, async (tab) => {
  if (tab === 'favorites' && favorites.value.length === 0) await loadFavorites();
  if (tab === 'bookings' && bookings.value.length === 0) await loadBookings();
  if (tab === 'admin') await loadAdminData();
});

// Load when panel opens
watch(() => props.show, async (val) => {
  if (val) {
    activeTab.value = 'profile';
    await loadFavorites();
  }
});

const loadFavorites = async () => {
  isLoadingFavorites.value = true;
  favorites.value = await getFavorites();
  isLoadingFavorites.value = false;
};

const loadBookings = async () => {
  isLoadingBookings.value = true;
  bookings.value = await getBookings();
  isLoadingBookings.value = false;
};

const loadAdminData = async () => {
  [adminUsers.value, adminStats.value] = await Promise.all([
    adminGetUsers(),
    adminGetStats(),
  ]);
};

const saveProfile = async () => {
  isSavingProfile.value = true;
  const result = await updateProfile(profileForm.value);
  isSavingProfile.value = false;
  if (result.success) toastSuccess(result.message);
  else toastError(result.error);
};

const savePassword = async () => {
  const result = await changePassword(pwForm.value);
  if (result.success) {
    toastSuccess(result.message);
    pwForm.value = { old_password: '', new_password: '', new_password2: '' };
  } else {
    toastError(result.error);
  }
};

const removeFavorite = async (cinemaId) => {
  const result = await toggleFavorite(cinemaId);
  if (result.action === 'removed') {
    favorites.value = favorites.value.filter(f => f.cinema.id !== cinemaId);
    toastSuccess(result.message);
  }
};

const changeUserRole = async (u, newRole) => {
  const result = await adminUpdateUser(u.id, { role: newRole });
  if (result.user) {
    u.role = result.user.role;
    toastSuccess(`Đã cập nhật quyền ${result.user.full_name || result.user.email}`);
  }
};

const toggleUserActive = async (u) => {
  const result = await adminUpdateUser(u.id, { is_active: !u.is_active });
  if (result.user) {
    u.is_active = result.user.is_active;
    toastSuccess(u.is_active ? 'Đã kích hoạt tài khoản' : 'Đã vô hiệu hóa tài khoản');
  }
};

let searchTimer = null;
const searchUsers = () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(async () => {
    adminUsers.value = await adminGetUsers({ search: adminSearch.value });
  }, 400);
};

const handleLogout = async () => {
  await logout();
  toastSuccess('Đã đăng xuất thành công!');
  emit('logged-out');
  emit('close');
};
</script>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.slide-enter-from, .slide-leave-to { transform: translateX(100%); opacity: 0; }
.custom-scrollbar::-webkit-scrollbar { width: 3px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
</style>

<template>
  <div class="flex h-full overflow-hidden">
    <!-- Left: Showtimes list -->
    <div :class="['flex flex-col overflow-hidden', showForm ? 'w-[55%]' : 'w-full']">
      <!-- Toolbar -->
      <div :class="['flex flex-wrap items-center gap-2 px-5 py-3 border-b flex-shrink-0', isDarkMode ? 'border-white/10 bg-zinc-900/30' : 'border-gray-100 bg-white']">
        <select v-model="fCinema" @change="load" :class="inCls + ' flex-1 min-w-[140px] text-xs'">
          <option value="">Tất cả rạp</option>
          <option v-for="c in cinemas" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select>
        <select v-model="fMovie" @change="load" :class="inCls + ' flex-1 min-w-[140px] text-xs'">
          <option value="">Tất cả phim</option>
          <option v-for="m in movies" :key="m.id" :value="m.id">{{ m.title }}</option>
        </select>
        <input v-model="fDate" @change="load" type="date" :class="inCls + ' text-xs'" />
        <button @click="openAdd" class="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold text-white bg-emerald-600 hover:bg-emerald-700 transition-all whitespace-nowrap">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/></svg>
          Thêm lịch chiếu
        </button>
        <button @click="openBulk" class="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 transition-all whitespace-nowrap">
          📋 Thêm nhiều
        </button>
        <span :class="['text-xs whitespace-nowrap', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ showtimes.length }} suất</span>
      </div>

      <!-- Showtimes table -->
      <div class="flex-1 overflow-y-auto custom-scrollbar">
        <div v-if="loading" class="p-8 text-center"><div class="w-7 h-7 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin mx-auto"></div></div>
        <table v-else class="w-full text-sm">
          <thead>
            <tr :class="['text-xs sticky top-0 z-10', isDarkMode ? 'bg-zinc-900 text-gray-400 border-b border-white/10' : 'bg-gray-100 text-gray-500 border-b border-gray-200']">
              <th class="px-4 py-2.5 text-left">Phim</th>
              <th class="px-4 py-2.5 text-left hidden lg:table-cell">Rạp</th>
              <th class="px-4 py-2.5 text-center">Ngày chiếu</th>
              <th class="px-4 py-2.5 text-center">Giờ</th>
              <th class="px-4 py-2.5 text-center">Phòng</th>
              <th class="px-4 py-2.5 text-center">Giá</th>
              <th class="px-4 py-2.5 text-center">Ghế</th>
              <th class="px-4 py-2.5 text-center">TT</th>
              <th class="px-4 py-2.5 text-center">Xóa</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in showtimes" :key="s.id"
                :class="['border-b', isDarkMode ? 'border-white/5 hover:bg-white/3' : 'border-gray-100 hover:bg-gray-50']">
              <td class="px-4 py-2">
                <div class="flex items-center gap-2">
                  <img :src="s.movie_poster" class="w-7 h-9 rounded object-cover bg-black/20" @error="$event.target.style.display='none'" />
                  <span :class="['text-xs font-medium line-clamp-2 max-w-[120px]', isDarkMode ? 'text-gray-200' : 'text-gray-700']">{{ s.movie_title }}</span>
                </div>
              </td>
              <td class="px-4 py-2 hidden lg:table-cell">
                <span :class="['text-xs line-clamp-1 max-w-[120px]', isDarkMode ? 'text-gray-400' : 'text-gray-500']">{{ s.cinema_name }}</span>
              </td>
              <td class="px-4 py-2 text-center">
                <span :class="['text-xs font-medium', isDarkMode ? 'text-gray-300' : 'text-gray-700']">{{ s.show_date }}</span>
              </td>
              <td class="px-4 py-2 text-center">
                <span class="text-xs font-bold text-emerald-400">{{ s.show_time?.slice(0,5) }}</span>
              </td>
              <td class="px-4 py-2 text-center">
                <span :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-500']">{{ s.room_name || '—' }}</span>
              </td>
              <td class="px-4 py-2 text-center">
                <span :class="['text-xs font-semibold', isDarkMode ? 'text-blue-300' : 'text-blue-600']">{{ s.price_display }}</span>
              </td>
              <td class="px-4 py-2 text-center">
                <span :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-500']">{{ s.available_seats }}</span>
              </td>
              <td class="px-4 py-2 text-center">
                <button @click="toggleShowtime(s)"
                        :class="['text-[10px] font-bold px-2 py-0.5 rounded-full transition-all',
                                 s.is_active ? 'bg-emerald-500/20 text-emerald-400' : 'bg-gray-500/20 text-gray-400']">
                  {{ s.is_active ? 'ON' : 'OFF' }}
                </button>
              </td>
              <td class="px-4 py-2 text-center">
                <button @click="deleteShowtime(s.id)" :class="['p-1 rounded-lg text-base leading-none', isDarkMode ? 'hover:bg-white/10' : 'hover:bg-gray-100']">🗑️</button>
              </td>
            </tr>
            <tr v-if="showtimes.length === 0 && !loading">
              <td colspan="9" class="py-10 text-center text-sm text-gray-500">Không có lịch chiếu nào</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Form panel -->
    <div v-if="showForm" :class="['w-[45%] border-l flex flex-col', isDarkMode ? 'border-white/10 bg-zinc-900' : 'border-gray-200 bg-white']">
      <div :class="['flex items-center gap-2 px-5 py-3.5 border-b flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-gray-100']">
        <span>{{ isBulk ? '📋' : '🕐' }}</span>
        <h3 :class="['text-sm font-black flex-1', isDarkMode ? 'text-white' : 'text-gray-900']">{{ isBulk ? 'Thêm lịch chiếu hàng loạt' : 'Thêm suất chiếu' }}</h3>
        <button @click="showForm = false" :class="['p-1.5 rounded-lg text-xs', isDarkMode ? 'hover:bg-white/10 text-gray-400' : 'hover:bg-gray-100 text-gray-400']">✕</button>
      </div>

      <div class="flex-1 overflow-y-auto custom-scrollbar p-5 space-y-3.5">
        <div v-if="formError" class="p-2.5 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-xs">{{ formError }}</div>

        <!-- Common fields -->
        <div>
          <label :class="lCls">Rạp chiếu *</label>
          <select v-model="form.cinema" @change="loadRooms" :class="inCls">
            <option value="">-- Chọn rạp --</option>
            <option v-for="c in cinemas" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>
        <div>
          <label :class="lCls">Phim *</label>
          <select v-model="form.movie" :class="inCls">
            <option value="">-- Chọn phim --</option>
            <option v-for="m in movies" :key="m.id" :value="m.id">{{ m.title }}</option>
          </select>
        </div>
        <div>
          <label :class="lCls">Phòng chiếu</label>
          <select v-model="form.room" :class="inCls">
            <option value="">-- Không chọn phòng --</option>
            <option v-for="r in rooms" :key="r.id" :value="r.id">{{ r.name }} ({{ r.room_type_display }})</option>
          </select>
        </div>

        <!-- Single mode -->
        <template v-if="!isBulk">
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label :class="lCls">Ngày chiếu *</label>
              <input v-model="form.show_date" type="date" :class="inCls" />
            </div>
            <div>
              <label :class="lCls">Giờ chiếu *</label>
              <input v-model="form.show_time" type="time" :class="inCls" />
            </div>
          </div>
        </template>

        <!-- Bulk mode -->
        <template v-else>
          <div>
            <label :class="lCls">Các ngày chiếu (chọn nhiều)</label>
            <div class="flex flex-wrap gap-2 mt-1">
              <button v-for="d in nextDays" :key="d.value" @click="toggleDate(d.value)"
                      :class="['text-xs px-2.5 py-1.5 rounded-lg border font-medium transition-all',
                               bulkDates.includes(d.value)
                                 ? 'bg-emerald-600 border-emerald-500 text-white'
                                 : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400' : 'bg-gray-100 border-gray-200 text-gray-600')]">
                {{ d.label }}
              </button>
            </div>
          </div>
          <div>
            <label :class="lCls">Các giờ chiếu (chọn nhiều)</label>
            <div class="flex flex-wrap gap-2 mt-1">
              <button v-for="t in timeSlots" :key="t" @click="toggleTime(t)"
                      :class="['text-xs px-2.5 py-1.5 rounded-lg border font-medium transition-all',
                               bulkTimes.includes(t)
                                 ? 'bg-blue-600 border-blue-500 text-white'
                                 : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400' : 'bg-gray-100 border-gray-200 text-gray-600')]">
                {{ t }}
              </button>
            </div>
          </div>
        </template>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label :class="lCls">Giá vé (VNĐ)</label>
            <input v-model.number="form.price" type="number" step="5000" :class="inCls" />
          </div>
          <div>
            <label :class="lCls">Số ghế</label>
            <input v-model.number="form.available_seats" type="number" :class="inCls" />
          </div>
        </div>

        <!-- Preview bulk -->
        <div v-if="isBulk && bulkDates.length > 0 && bulkTimes.length > 0"
             :class="['p-3 rounded-xl border text-xs', isDarkMode ? 'bg-emerald-500/5 border-emerald-500/20 text-emerald-400' : 'bg-emerald-50 border-emerald-200 text-emerald-700']">
          Sẽ tạo <strong>{{ bulkDates.length * bulkTimes.length }}</strong> suất chiếu ({{ bulkDates.length }} ngày × {{ bulkTimes.length }} giờ)
        </div>
      </div>

      <div :class="['px-5 py-3.5 border-t flex gap-3 flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-gray-100']">
        <button @click="showForm = false" :class="['flex-1 py-2 rounded-xl border text-sm font-bold', isDarkMode ? 'border-white/10 text-gray-300' : 'border-gray-200 text-gray-600']">Hủy</button>
        <button @click="save" :disabled="saving" class="flex-1 py-2 rounded-xl text-sm font-bold text-white bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50">
          {{ saving ? '⏳...' : isBulk ? '📋 Tạo hàng loạt' : '+ Thêm suất chiếu' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useAuth } from '../../composables/useAuth';
import { useToast } from '../../composables/useToast';

const props = defineProps({ isDarkMode: Boolean });
const API = 'http://localhost:8001/api';
const { accessToken } = useAuth();
const { success: ok, error: toastErr } = useToast();

const showtimes = ref([]);
const cinemas = ref([]);
const movies = ref([]);
const rooms = ref([]);
const loading = ref(false);
const saving = ref(false);
const fCinema = ref('');
const fMovie = ref('');
const fDate = ref('');
const showForm = ref(false);
const isBulk = ref(false);
const formError = ref('');
const bulkDates = ref([]);
const bulkTimes = ref([]);

const emptyForm = () => ({ cinema: '', movie: '', room: '', show_date: '', show_time: '', price: 90000, available_seats: 100 });
const form = ref(emptyForm());

const hdrs = computed(() => ({ 'Content-Type': 'application/json', Authorization: `Bearer ${accessToken.value}` }));
const inCls = computed(() => ['w-full px-3 py-2 rounded-xl border text-sm focus:outline-none transition-all', props.isDarkMode ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:ring-1 focus:ring-emerald-500/40' : 'bg-white border-gray-200 text-gray-900'].join(' '));
const lCls = computed(() => ['text-xs font-bold block mb-1', props.isDarkMode ? 'text-gray-400' : 'text-gray-600'].join(' '));

// Next 14 days
const nextDays = computed(() => {
  const arr = [];
  const dNames = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
  for (let i = 0; i < 14; i++) {
    const d = new Date(); d.setDate(d.getDate() + i);
    const val = d.toISOString().split('T')[0];
    arr.push({ value: val, label: (i === 0 ? 'Hôm nay' : dNames[d.getDay()]) + ' ' + d.getDate() + '/' + (d.getMonth()+1) });
  }
  return arr;
});

const timeSlots = ['08:00', '09:30', '10:00', '11:30', '13:00', '14:30', '16:00', '17:30', '19:00', '19:30', '20:00', '21:30', '22:00'];

const toggleDate = (d) => { const i = bulkDates.value.indexOf(d); if (i >= 0) bulkDates.value.splice(i, 1); else bulkDates.value.push(d); };
const toggleTime = (t) => { const i = bulkTimes.value.indexOf(t); if (i >= 0) bulkTimes.value.splice(i, 1); else bulkTimes.value.push(t); };

const load = async () => {
  loading.value = true;
  try {
    const p = new URLSearchParams();
    if (fCinema.value) p.set('cinema_id', fCinema.value);
    if (fMovie.value) p.set('movie_id', fMovie.value);
    if (fDate.value) p.set('date', fDate.value);
    const r = await fetch(`${API}/admin/showtimes/?${p}`, { headers: hdrs.value });
    const d = await r.json();
    showtimes.value = d.results || [];
  } finally { loading.value = false; }
};

const loadMeta = async () => {
  const [rc, rm] = await Promise.all([
    fetch(`${API}/cinemas/`).then(r => r.json()),
    fetch(`${API}/movies/`).then(r => r.json()),
  ]);
  cinemas.value = rc || [];
  movies.value = rm || [];
};

const loadRooms = async () => {
  if (!form.value.cinema) { rooms.value = []; return; }
  const r = await fetch(`${API}/admin/cinemas/${form.value.cinema}/rooms/`, { headers: hdrs.value });
  rooms.value = await r.json() || [];
};

const openAdd = () => { form.value = emptyForm(); isBulk.value = false; formError.value = ''; bulkDates.value = []; bulkTimes.value = []; showForm.value = true; };
const openBulk = () => { form.value = emptyForm(); isBulk.value = true; formError.value = ''; bulkDates.value = []; bulkTimes.value = []; showForm.value = true; };

const save = async () => {
  formError.value = '';
  if (!form.value.cinema || !form.value.movie) { formError.value = 'Chọn rạp và phim'; return; }
  saving.value = true;
  try {
    let r;
    if (isBulk.value) {
      if (!bulkDates.value.length || !bulkTimes.value.length) { formError.value = 'Chọn ít nhất 1 ngày và 1 giờ'; return; }
      r = await fetch(`${API}/admin/showtimes/bulk/`, { method: 'POST', headers: hdrs.value, body: JSON.stringify({ cinema: form.value.cinema, movie: form.value.movie, room: form.value.room || null, dates: bulkDates.value, times: bulkTimes.value, price: form.value.price, available_seats: form.value.available_seats }) });
    } else {
      if (!form.value.show_date || !form.value.show_time) { formError.value = 'Chọn ngày và giờ chiếu'; return; }
      r = await fetch(`${API}/admin/showtimes/`, { method: 'POST', headers: hdrs.value, body: JSON.stringify({ ...form.value, room: form.value.room || null }) });
    }
    const d = await r.json();
    if (r.ok || r.status === 201) { ok(d.message || 'Đã thêm lịch chiếu!'); showForm.value = false; await load(); }
    else formError.value = d.error || Object.values(d).flat().join('; ');
  } catch { formError.value = 'Lỗi kết nối'; } finally { saving.value = false; }
};

const toggleShowtime = async (s) => {
  const r = await fetch(`${API}/admin/showtimes/${s.id}/`, { method: 'PUT', headers: hdrs.value, body: JSON.stringify({ is_active: !s.is_active }) });
  if (r.ok) { s.is_active = !s.is_active; ok('Đã cập nhật'); }
};

const deleteShowtime = async (id) => {
  if (!confirm('Xóa suất chiếu này?')) return;
  const r = await fetch(`${API}/admin/showtimes/${id}/`, { method: 'DELETE', headers: hdrs.value });
  if (r.ok) { ok('Đã xóa suất chiếu'); await load(); }
  else toastErr('Không thể xóa');
};

onMounted(() => { load(); loadMeta(); });
</script>
<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
</style>

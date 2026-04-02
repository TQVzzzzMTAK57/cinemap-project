<template>
  <div class="flex h-full overflow-hidden">
    <!-- Table -->
    <div :class="['flex flex-col overflow-hidden', showForm ? 'w-[55%]' : 'w-full']">
      <div :class="['flex items-center gap-3 px-5 py-3 border-b flex-shrink-0', isDarkMode ? 'border-white/10 bg-zinc-900/30' : 'border-gray-100 bg-white']">
        <div class="relative flex-1 max-w-xs">
          <svg class="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
          <input v-model="search" @input="debounce" type="text" placeholder="Tìm tên, đạo diễn..." :class="inCls + ' pl-8 text-xs'" />
        </div>
        <select v-model="filterStatus" @change="load" :class="inCls + ' text-xs'">
          <option value="">Tất cả trạng thái</option>
          <option value="now_showing">Đang chiếu</option>
          <option value="coming_soon">Sắp chiếu</option>
          <option value="ended">Đã kết thúc</option>
        </select>
        <select v-model="filterGenre" @change="load" :class="inCls + ' text-xs'">
          <option value="">Tất cả thể loại</option>
          <option v-for="g in genres" :key="g.value" :value="g.value">{{ g.label }}</option>
        </select>
        <button @click="openAdd" class="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold text-white bg-purple-600 hover:bg-purple-700 transition-all">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/></svg>
          Thêm phim
        </button>
        <span :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ movies.length }} phim</span>
      </div>

      <div class="flex-1 overflow-y-auto custom-scrollbar">
        <div v-if="loading" class="p-8 text-center"><div class="w-7 h-7 border-2 border-purple-500 border-t-transparent rounded-full animate-spin mx-auto"></div></div>
        <table v-else class="w-full text-sm">
          <thead>
            <tr :class="['text-xs sticky top-0 z-10', isDarkMode ? 'bg-zinc-900 text-gray-400 border-b border-white/10' : 'bg-gray-100 text-gray-500 border-b border-gray-200']">
              <th class="px-4 py-2.5 text-left">Phim</th>
              <th class="px-4 py-2.5 text-center">Thể loại</th>
              <th class="px-4 py-2.5 text-center">Thời lượng</th>
              <th class="px-4 py-2.5 text-center">Rating</th>
              <th class="px-4 py-2.5 text-center">Trạng thái</th>
              <th class="px-4 py-2.5 text-center">Thao tác</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in movies" :key="m.id"
                :class="['border-b transition-all', isDarkMode ? 'border-white/5 hover:bg-white/3' : 'border-gray-100 hover:bg-gray-50']">
              <td class="px-4 py-2.5">
                <div class="flex items-center gap-2.5">
                  <img :src="m.poster" class="w-9 h-12 rounded-lg object-cover flex-shrink-0 bg-black/20" @error="$event.target.style.display='none'" />
                  <div>
                    <p :class="['text-sm font-semibold line-clamp-1', isDarkMode ? 'text-white' : 'text-gray-900']">{{ m.title }}</p>
                    <p :class="['text-xs line-clamp-1', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ m.director || m.original_title || '—' }}</p>
                  </div>
                </div>
              </td>
              <td class="px-4 py-2.5 text-center">
                <span :class="['text-xs font-medium px-2 py-0.5 rounded-lg', isDarkMode ? 'bg-white/10 text-gray-300' : 'bg-gray-100 text-gray-600']">{{ m.genre_display }}</span>
              </td>
              <td :class="['px-4 py-2.5 text-center text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-500']">{{ m.duration_display }}</td>
              <td class="px-4 py-2.5 text-center text-xs font-bold text-yellow-400">⭐ {{ m.rating }}</td>
              <td class="px-4 py-2.5 text-center">
                <span :class="['text-[10px] font-bold px-2 py-0.5 rounded-full', statusBadge(m.status)]">{{ m.status_display }}</span>
              </td>
              <td class="px-4 py-2.5">
                <div class="flex items-center justify-center gap-1">
                  <button @click="openEdit(m)" :class="iBtnCls" title="Sửa">✏️</button>
                  <button @click="confirmDel(m)" :class="iBtnCls" title="Xóa">🗑️</button>
                </div>
              </td>
            </tr>
            <tr v-if="movies.length === 0 && !loading">
              <td colspan="6" class="py-10 text-center text-sm text-gray-500">Không có phim nào</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Form panel -->
    <div v-if="showForm" :class="['w-[45%] border-l flex flex-col', isDarkMode ? 'border-white/10 bg-zinc-900' : 'border-gray-200 bg-white']">
      <div :class="['flex items-center gap-2 px-5 py-3.5 border-b flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-gray-100']">
        <span class="text-base">{{ formMode === 'add' ? '🎬' : '✏️' }}</span>
        <h3 :class="['text-sm font-black flex-1', isDarkMode ? 'text-white' : 'text-gray-900']">{{ formMode === 'add' ? 'Thêm phim mới' : 'Sửa: ' + form.title }}</h3>
        <button @click="showForm = false" :class="['p-1.5 rounded-lg text-xs', isDarkMode ? 'hover:bg-white/10 text-gray-400' : 'hover:bg-gray-100 text-gray-400']">✕</button>
      </div>

      <div class="flex-1 overflow-y-auto custom-scrollbar p-5 space-y-3">
        <div v-if="formError" class="p-2.5 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-xs">{{ formError }}</div>

        <div>
          <label :class="lCls">Tên phim *</label>
          <input v-model="form.title" type="text" :class="inCls" placeholder="Avengers: Doomsday" />
        </div>
        <div>
          <label :class="lCls">Tên gốc</label>
          <input v-model="form.original_title" type="text" :class="inCls" />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label :class="lCls">Thể loại</label>
            <select v-model="form.genre" :class="inCls">
              <option v-for="g in genres" :key="g.value" :value="g.value">{{ g.label }}</option>
            </select>
          </div>
          <div>
            <label :class="lCls">Thời lượng (phút)</label>
            <input v-model.number="form.duration_minutes" type="number" :class="inCls" min="1" max="500" />
          </div>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label :class="lCls">Trạng thái</label>
            <select v-model="form.status" :class="inCls">
              <option value="now_showing">Đang chiếu</option>
              <option value="coming_soon">Sắp chiếu</option>
              <option value="ended">Đã kết thúc</option>
            </select>
          </div>
          <div>
            <label :class="lCls">Giới hạn tuổi</label>
            <select v-model="form.age_rating" :class="inCls">
              <option value="P">P (Mọi lứa tuổi)</option>
              <option value="T13">T13 (13+)</option>
              <option value="T16">T16 (16+)</option>
              <option value="T18">T18 (18+)</option>
              <option value="C">C (Cấm chiếu)</option>
            </select>
          </div>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label :class="lCls">Rating (0-10)</label>
            <input v-model.number="form.rating" type="number" step="0.1" min="0" max="10" :class="inCls" />
          </div>
          <div>
            <label :class="lCls">Lượt đánh giá</label>
            <input v-model.number="form.review_count" type="number" :class="inCls" />
          </div>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label :class="lCls">Ngày khởi chiếu</label>
            <input v-model="form.release_date" type="date" :class="inCls" />
          </div>
          <div>
            <label :class="lCls">Ngày kết thúc</label>
            <input v-model="form.end_date" type="date" :class="inCls" />
          </div>
        </div>
        <div>
          <label :class="lCls">Đạo diễn</label>
          <input v-model="form.director" type="text" :class="inCls" placeholder="Anthony Russo" />
        </div>
        <div>
          <label :class="lCls">Diễn viên (cách nhau bởi dấu phẩy)</label>
          <input v-model="form.cast" type="text" :class="inCls" placeholder="Robert Downey Jr., Chris Evans" />
        </div>
        <div>
          <label :class="lCls">URL poster</label>
          <input v-model="form.poster" type="url" :class="inCls" placeholder="https://..." />
          <img v-if="form.poster" :src="form.poster" class="mt-2 w-24 rounded-lg object-cover" @error="$event.target.style.display='none'" />
        </div>
        <div>
          <label :class="lCls">URL trailer (YouTube)</label>
          <input v-model="form.trailer_url" type="url" :class="inCls" />
        </div>
        <div>
          <label :class="lCls">Nội dung phim</label>
          <textarea v-model="form.description" rows="3" :class="inCls" placeholder="Tóm tắt nội dung..."></textarea>
        </div>
        <div class="flex items-center gap-2">
          <button @click="form.is_3d = !form.is_3d" :class="['relative w-9 h-5 rounded-full transition-all', form.is_3d ? 'bg-purple-500' : 'bg-gray-600']">
            <div :class="['absolute top-0.5 w-4 h-4 rounded-full bg-white shadow transition-all', form.is_3d ? 'left-4' : 'left-0.5']"></div>
          </button>
          <span :class="['text-xs', isDarkMode ? 'text-gray-300' : 'text-gray-600']">Có bản chiếu 3D</span>
        </div>
      </div>

      <div :class="['px-5 py-3.5 border-t flex gap-3 flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-gray-100']">
        <button @click="showForm = false" :class="['flex-1 py-2 rounded-xl border text-sm font-bold', isDarkMode ? 'border-white/10 text-gray-300' : 'border-gray-200 text-gray-600']">Hủy</button>
        <button @click="save" :disabled="saving" class="flex-1 py-2 rounded-xl text-sm font-bold text-white bg-purple-600 hover:bg-purple-700 disabled:opacity-50">
          {{ saving ? '⏳...' : formMode === 'add' ? '+ Thêm phim' : '💾 Lưu' }}
        </button>
      </div>
    </div>

    <!-- Delete confirm -->
    <Transition name="modal">
      <div v-if="delTarget" class="fixed inset-0 z-[100] flex items-center justify-center p-4">
        <div class="absolute inset-0 bg-black/70" @click="delTarget = null"></div>
        <div :class="['relative w-full max-w-sm rounded-2xl border p-6 text-center', isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-gray-200']">
          <div class="text-4xl mb-3">🎬</div>
          <h3 :class="['text-base font-black mb-2', isDarkMode ? 'text-white' : 'text-gray-900']">Xóa phim?</h3>
          <p :class="['text-sm mb-4', isDarkMode ? 'text-gray-400' : 'text-gray-600']">Xóa <strong>"{{ delTarget.title }}"</strong> và toàn bộ lịch chiếu liên quan?</p>
          <div class="flex gap-3">
            <button @click="delTarget = null" :class="['flex-1 py-2 rounded-xl border text-sm font-bold', isDarkMode ? 'border-white/10 text-gray-300' : 'border-gray-200 text-gray-600']">Hủy</button>
            <button @click="doDelete" :disabled="saving" class="flex-1 py-2 rounded-xl text-sm font-bold text-white bg-red-600 hover:bg-red-700 disabled:opacity-50">{{ saving ? '...' : 'Xóa' }}</button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useAuth } from '../../composables/useAuth';
import { useToast } from '../../composables/useToast';

const props = defineProps({ isDarkMode: Boolean });
const emit = defineEmits(['stats-updated']);
const API = 'http://localhost:8001/api';
const { accessToken } = useAuth();
const { success: ok, error: toastErr } = useToast();

const movies = ref([]);
const loading = ref(false);
const saving = ref(false);
const search = ref('');
const filterStatus = ref('');
const filterGenre = ref('');
const showForm = ref(false);
const formMode = ref('add');
const formError = ref('');
const delTarget = ref(null);

const genres = [
  { value: 'action', label: 'Hành động' }, { value: 'comedy', label: 'Hài' },
  { value: 'drama', label: 'Tâm lý' }, { value: 'horror', label: 'Kinh dị' },
  { value: 'animation', label: 'Hoạt hình' }, { value: 'sci_fi', label: 'Khoa học viễn tưởng' },
  { value: 'romance', label: 'Tình cảm' }, { value: 'thriller', label: 'Giật gân' },
  { value: 'documentary', label: 'Tài liệu' }, { value: 'family', label: 'Gia đình' },
];

const emptyForm = () => ({ title: '', original_title: '', genre: 'action', duration_minutes: 120, rating: 7.5, review_count: 0, status: 'now_showing', poster: '', trailer_url: '', description: '', release_date: '', end_date: '', is_3d: false, age_rating: 'T18', director: '', cast: '' });
const form = ref(emptyForm());

const hdrs = computed(() => ({ 'Content-Type': 'application/json', Authorization: `Bearer ${accessToken.value}` }));
const inCls = computed(() => ['w-full px-3 py-2 rounded-xl border text-sm focus:outline-none transition-all', props.isDarkMode ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:ring-1 focus:ring-purple-500/40' : 'bg-white border-gray-200 text-gray-900 focus:ring-1 focus:ring-purple-300'].join(' '));
const lCls = computed(() => ['text-xs font-bold block mb-1', props.isDarkMode ? 'text-gray-400' : 'text-gray-600'].join(' '));
const iBtnCls = computed(() => ['p-1.5 rounded-lg text-base leading-none transition-all', props.isDarkMode ? 'hover:bg-white/10' : 'hover:bg-gray-100'].join(' '));

const statusBadge = (s) => ({ now_showing: 'bg-emerald-500/20 text-emerald-400', coming_soon: 'bg-amber-500/20 text-amber-400', ended: 'bg-gray-500/20 text-gray-400' }[s] || '');

let timer = null;
const debounce = () => { clearTimeout(timer); timer = setTimeout(load, 400); };

const load = async () => {
  loading.value = true;
  try {
    const p = new URLSearchParams();
    if (search.value) p.set('search', search.value);
    if (filterStatus.value) p.set('status', filterStatus.value);
    if (filterGenre.value) p.set('genre', filterGenre.value);
    const r = await fetch(`${API}/admin/movies/?${p}`, { headers: hdrs.value });
    const d = await r.json();
    movies.value = d.results || [];
  } finally { loading.value = false; }
};

const openAdd = () => { form.value = emptyForm(); formMode.value = 'add'; formError.value = ''; showForm.value = true; };
const openEdit = (m) => { form.value = { ...m }; formMode.value = 'edit'; formError.value = ''; showForm.value = true; };

const save = async () => {
  if (!form.value.title) { formError.value = 'Nhập tên phim'; return; }
  saving.value = true; formError.value = '';
  try {
    const url = formMode.value === 'add' ? `${API}/admin/movies/` : `${API}/admin/movies/${form.value.id}/`;
    const r = await fetch(url, { method: formMode.value === 'add' ? 'POST' : 'PUT', headers: hdrs.value, body: JSON.stringify(form.value) });
    const d = await r.json();
    if (r.ok) { ok(formMode.value === 'add' ? 'Đã thêm phim!' : 'Đã cập nhật phim!'); showForm.value = false; await load(); emit('stats-updated'); }
    else formError.value = Object.values(d).flat().join('; ');
  } catch { formError.value = 'Lỗi kết nối'; } finally { saving.value = false; }
};

const confirmDel = (m) => { delTarget.value = m; };
const doDelete = async () => {
  saving.value = true;
  const r = await fetch(`${API}/admin/movies/${delTarget.value.id}/`, { method: 'DELETE', headers: hdrs.value });
  saving.value = false;
  if (r.ok) { ok('Đã xóa phim!'); delTarget.value = null; await load(); emit('stats-updated'); }
  else { const d = await r.json(); toastErr(d.error || 'Lỗi'); delTarget.value = null; }
};

onMounted(load);
</script>
<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.modal-enter-active, .modal-leave-active { transition: opacity 0.2s; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
</style>

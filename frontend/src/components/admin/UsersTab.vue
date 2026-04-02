<template>
  <div class="flex h-full overflow-hidden">
    <!-- Table panel -->
    <div :class="['flex flex-col overflow-hidden', showForm ? 'w-[58%]' : 'w-full']">
      <!-- Toolbar -->
      <div :class="['flex items-center gap-3 px-5 py-3 border-b flex-shrink-0', isDarkMode ? 'border-white/10 bg-zinc-900/30' : 'border-gray-100 bg-white']">
        <div class="relative flex-1 max-w-sm">
          <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
          <input v-model="search" @input="debounceLoad" type="text" placeholder="Tìm email, tên..."
                 :class="inputCls + ' pl-9 text-xs'" />
        </div>
        <select v-model="filterRole" @change="loadUsers" :class="inputCls + ' text-xs'">
          <option value="">Tất cả role</option>
          <option value="admin">Admin</option>
          <option value="staff">Staff</option>
          <option value="user">User</option>
        </select>
        <select v-model="filterActive" @change="loadUsers" :class="inputCls + ' text-xs'">
          <option value="">Tất cả</option>
          <option value="true">Đang active</option>
          <option value="false">Đã khóa</option>
        </select>
        <button @click="openAdd" class="ml-auto flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 transition-all">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/></svg>
          Thêm user
        </button>
        <span :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ users.length }} user</span>
      </div>

      <!-- List -->
      <div class="flex-1 overflow-y-auto custom-scrollbar">
        <div v-if="loading" class="p-8 text-center">
          <div class="w-7 h-7 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-2"></div>
        </div>
        <table v-else class="w-full text-sm">
          <thead>
            <tr :class="['text-xs sticky top-0 z-10', isDarkMode ? 'bg-zinc-900 text-gray-400 border-b border-white/10' : 'bg-gray-100 text-gray-500 border-b border-gray-200']">
              <th class="px-4 py-2.5 text-left">Người dùng</th>
              <th class="px-4 py-2.5 text-center">Role</th>
              <th class="px-4 py-2.5 text-center hidden lg:table-cell">Ngày tạo</th>
              <th class="px-4 py-2.5 text-center">Trạng thái</th>
              <th class="px-4 py-2.5 text-center">Thao tác</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id"
                :class="['border-b transition-all', isDarkMode ? 'border-white/5 hover:bg-white/3' : 'border-gray-100 hover:bg-gray-50']">
              <td class="px-4 py-2.5">
                <div class="flex items-center gap-2.5">
                  <div class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-black text-white flex-shrink-0"
                       :style="{ background: avatarColor(u.email) }">
                    {{ (u.full_name || u.username || u.email).charAt(0).toUpperCase() }}
                  </div>
                  <div>
                    <p :class="['text-sm font-semibold', isDarkMode ? 'text-white' : 'text-gray-900']">{{ u.full_name || u.username }}</p>
                    <p :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ u.email }}</p>
                  </div>
                </div>
              </td>
              <td class="px-4 py-2.5 text-center">
                <span :class="['text-xs font-bold px-2 py-0.5 rounded-full', roleBadge(u.role)]">{{ u.role }}</span>
              </td>
              <td class="px-4 py-2.5 text-center hidden lg:table-cell">
                <span :class="['text-xs', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ formatDate(u.date_joined) }}</span>
              </td>
              <td class="px-4 py-2.5 text-center">
                <button @click="toggleUser(u)"
                        :class="['text-[10px] font-bold px-2 py-0.5 rounded-full transition-all',
                                 u.is_active ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400']">
                  {{ u.is_active ? '● Active' : '○ Khóa' }}
                </button>
              </td>
              <td class="px-4 py-2.5">
                <div class="flex items-center justify-center gap-1">
                  <button @click="openEdit(u)" :class="iconBtn" title="Sửa">✏️</button>
                  <button @click="openReset(u)" :class="iconBtn" title="Reset mật khẩu">🔑</button>
                  <button @click="confirmDel(u)" :class="iconBtn" title="Xóa">🗑️</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Form panel -->
    <div v-if="showForm" :class="['w-[42%] border-l flex flex-col', isDarkMode ? 'border-white/10 bg-zinc-900' : 'border-gray-200 bg-white']">
      <div :class="['flex items-center gap-2 px-5 py-3.5 border-b flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-gray-100']">
        <span class="text-base">{{ formMode === 'add' ? '➕' : formMode === 'edit' ? '✏️' : '🔑' }}</span>
        <h3 :class="['text-sm font-black flex-1', isDarkMode ? 'text-white' : 'text-gray-900']">
          {{ formMode === 'add' ? 'Thêm người dùng' : formMode === 'edit' ? 'Sửa: ' + form.username : 'Reset mật khẩu: ' + form.email }}
        </h3>
        <button @click="showForm = false" :class="['p-1.5 rounded-lg text-xs', isDarkMode ? 'hover:bg-white/10 text-gray-400' : 'hover:bg-gray-100 text-gray-400']">✕</button>
      </div>

      <div class="flex-1 overflow-y-auto custom-scrollbar p-5 space-y-3.5">
        <div v-if="formError" class="p-2.5 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-xs">{{ formError }}</div>

        <template v-if="formMode !== 'reset'">
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label :class="lblCls">Email *</label>
              <input v-model="form.email" type="email" :class="inputCls" placeholder="user@email.com" :disabled="formMode === 'edit'" />
            </div>
            <div>
              <label :class="lblCls">Username *</label>
              <input v-model="form.username" type="text" :class="inputCls" :disabled="formMode === 'edit'" />
            </div>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label :class="lblCls">Họ</label>
              <input v-model="form.first_name" type="text" :class="inputCls" />
            </div>
            <div>
              <label :class="lblCls">Tên</label>
              <input v-model="form.last_name" type="text" :class="inputCls" />
            </div>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label :class="lblCls">Điện thoại</label>
              <input v-model="form.phone" type="text" :class="inputCls" />
            </div>
            <div>
              <label :class="lblCls">Role</label>
              <select v-model="form.role" :class="inputCls">
                <option value="user">User</option>
                <option value="staff">Staff</option>
                <option value="admin">Admin</option>
              </select>
            </div>
          </div>
          <div v-if="formMode === 'add'">
            <label :class="lblCls">Mật khẩu *</label>
            <input v-model="form.password" type="password" :class="inputCls" placeholder="Tối thiểu 8 ký tự" />
          </div>
          <div class="flex items-center gap-3 mt-1">
            <button @click="form.is_active = !form.is_active" :class="['relative w-9 h-5 rounded-full transition-all flex-shrink-0', form.is_active ? 'bg-emerald-500' : 'bg-gray-600']">
              <div :class="['absolute top-0.5 w-4 h-4 rounded-full bg-white shadow transition-all', form.is_active ? 'left-4' : 'left-0.5']"></div>
            </button>
            <span :class="['text-xs', isDarkMode ? 'text-gray-300' : 'text-gray-600']">{{ form.is_active ? 'Tài khoản hoạt động' : 'Đã khóa' }}</span>
          </div>
          <div class="flex items-center gap-3">
            <button @click="form.is_verified = !form.is_verified" :class="['relative w-9 h-5 rounded-full transition-all flex-shrink-0', form.is_verified ? 'bg-blue-500' : 'bg-gray-600']">
              <div :class="['absolute top-0.5 w-4 h-4 rounded-full bg-white shadow transition-all', form.is_verified ? 'left-4' : 'left-0.5']"></div>
            </button>
            <span :class="['text-xs', isDarkMode ? 'text-gray-300' : 'text-gray-600']">{{ form.is_verified ? 'Đã xác thực email' : 'Chưa xác thực' }}</span>
          </div>
        </template>

        <!-- Reset password form -->
        <template v-else>
          <p :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-500']">Để trống để tự động tạo mật khẩu ngẫu nhiên.</p>
          <div>
            <label :class="lblCls">Mật khẩu mới</label>
            <input v-model="form.new_password" type="text" :class="inputCls" placeholder="Để trống = tự tạo" />
          </div>
          <div v-if="resetResult" class="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30">
            <p class="text-xs text-emerald-400 font-bold mb-1">Mật khẩu mới:</p>
            <code class="text-emerald-300 text-sm font-mono">{{ resetResult }}</code>
            <p class="text-xs text-gray-500 mt-1">Sao chép và gửi cho người dùng qua kênh bảo mật.</p>
          </div>
        </template>
      </div>

      <div :class="['px-5 py-3.5 border-t flex gap-3 flex-shrink-0', isDarkMode ? 'border-white/10' : 'border-gray-100']">
        <button @click="showForm = false" :class="['flex-1 py-2 rounded-xl border text-sm font-bold', isDarkMode ? 'border-white/10 text-gray-300 hover:bg-white/5' : 'border-gray-200 text-gray-600 hover:bg-gray-50']">Hủy</button>
        <button @click="saveForm" :disabled="saving" :class="['flex-1 py-2 rounded-xl text-sm font-bold text-white transition-all disabled:opacity-50', formMode === 'reset' ? 'bg-amber-600 hover:bg-amber-700' : 'bg-blue-600 hover:bg-blue-700']">
          {{ saving ? '⏳...' : formMode === 'add' ? '+ Tạo tài khoản' : formMode === 'edit' ? '💾 Lưu' : '🔑 Reset' }}
        </button>
      </div>
    </div>

    <!-- Confirm delete dialog -->
    <Transition name="modal">
      <div v-if="delTarget" class="fixed inset-0 z-[100] flex items-center justify-center p-4">
        <div class="absolute inset-0 bg-black/70" @click="delTarget = null"></div>
        <div :class="['relative w-full max-w-sm rounded-2xl border shadow-2xl p-6 text-center', isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-gray-200']">
          <div class="w-12 h-12 mx-auto mb-3 rounded-full bg-red-500/20 flex items-center justify-center text-2xl">⚠️</div>
          <h3 :class="['text-base font-black mb-2', isDarkMode ? 'text-white' : 'text-gray-900']">Xác nhận xóa</h3>
          <p :class="['text-sm mb-4', isDarkMode ? 'text-gray-400' : 'text-gray-600']">Xóa tài khoản <strong>{{ delTarget.email }}</strong>?</p>
          <div class="flex gap-3">
            <button @click="delTarget = null" :class="['flex-1 py-2 rounded-xl border text-sm font-bold', isDarkMode ? 'border-white/10 text-gray-300' : 'border-gray-200 text-gray-600']">Hủy</button>
            <button @click="deleteUser" :disabled="saving" class="flex-1 py-2 rounded-xl text-sm font-bold text-white bg-red-600 hover:bg-red-700 disabled:opacity-50">{{ saving ? '...' : 'Xóa' }}</button>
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
const { success: ok, error: err } = useToast();

const users = ref([]);
const loading = ref(false);
const saving = ref(false);
const search = ref('');
const filterRole = ref('');
const filterActive = ref('');
const showForm = ref(false);
const formMode = ref('add');
const formError = ref('');
const delTarget = ref(null);
const resetResult = ref('');

const emptyForm = () => ({ email: '', username: '', first_name: '', last_name: '', phone: '', role: 'user', password: '', is_active: true, is_verified: false, new_password: '' });
const form = ref(emptyForm());

const headers = computed(() => ({ 'Content-Type': 'application/json', Authorization: `Bearer ${accessToken.value}` }));
const inputCls = computed(() => ['w-full px-3 py-2 rounded-xl border text-sm focus:outline-none focus:ring-2 transition-all',
  props.isDarkMode ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:ring-blue-500/30' : 'bg-white border-gray-200 text-gray-900 focus:ring-blue-300'].join(' '));
const lblCls = computed(() => ['text-xs font-bold block mb-1', props.isDarkMode ? 'text-gray-400' : 'text-gray-600'].join(' '));
const iconBtn = computed(() => ['p-1.5 rounded-lg text-base leading-none transition-all', props.isDarkMode ? 'hover:bg-white/10' : 'hover:bg-gray-100'].join(' '));

let timer = null;
const debounceLoad = () => { clearTimeout(timer); timer = setTimeout(loadUsers, 400); };

const loadUsers = async () => {
  loading.value = true;
  try {
    const p = new URLSearchParams();
    if (search.value) p.set('search', search.value);
    if (filterRole.value) p.set('role', filterRole.value);
    if (filterActive.value) p.set('is_active', filterActive.value);
    const r = await fetch(`${API}/admin-api/users/?${p}`, { headers: headers.value });
    const d = await r.json();
    users.value = d.results || d || [];
  } finally { loading.value = false; }
};

const openAdd = () => { form.value = emptyForm(); formMode.value = 'add'; formError.value = ''; resetResult.value = ''; showForm.value = true; };
const openEdit = (u) => { form.value = { ...u, password: '', new_password: '' }; formMode.value = 'edit'; formError.value = ''; resetResult.value = ''; showForm.value = true; };
const openReset = (u) => { form.value = { ...emptyForm(), email: u.email, id: u.id }; formMode.value = 'reset'; formError.value = ''; resetResult.value = ''; showForm.value = true; };

const saveForm = async () => {
  formError.value = ''; saving.value = true;
  try {
    if (formMode.value === 'reset') {
      const r = await fetch(`${API}/admin-api/users/${form.value.id}/reset-password/`, { method: 'POST', headers: headers.value, body: JSON.stringify({ new_password: form.value.new_password || '' }) });
      const d = await r.json();
      if (r.ok) { resetResult.value = d.new_password; ok('Đã reset mật khẩu!'); }
      else formError.value = d.error || 'Lỗi';
      return;
    }
    let r;
    if (formMode.value === 'add') {
      if (!form.value.email || !form.value.username || !form.value.password) { formError.value = 'Điền đủ email, username, mật khẩu'; return; }
      r = await fetch(`${API}/admin-api/users/`, { method: 'POST', headers: headers.value, body: JSON.stringify(form.value) });
    } else {
      r = await fetch(`${API}/admin-api/users/${form.value.id}/`, { method: 'PUT', headers: headers.value, body: JSON.stringify(form.value) });
    }
    const d = await r.json();
    if (r.ok) { ok(d.message || 'Thành công!'); showForm.value = false; await loadUsers(); emit('stats-updated'); }
    else formError.value = d.error || JSON.stringify(d);
  } catch (e) { formError.value = 'Lỗi kết nối'; } finally { saving.value = false; }
};

const toggleUser = async (u) => {
  const r = await fetch(`${API}/admin-api/users/${u.id}/toggle/`, { method: 'POST', headers: headers.value });
  if (r.ok) { u.is_active = !u.is_active; ok(u.is_active ? 'Đã kích hoạt tài khoản' : 'Đã khóa tài khoản'); }
};

const confirmDel = (u) => { delTarget.value = u; };
const deleteUser = async () => {
  saving.value = true;
  const r = await fetch(`${API}/admin-api/users/${delTarget.value.id}/`, { method: 'DELETE', headers: headers.value });
  saving.value = false;
  if (r.ok) { ok('Đã xóa người dùng'); delTarget.value = null; await loadUsers(); emit('stats-updated'); }
  else { const d = await r.json(); err(d.error || 'Không thể xóa'); delTarget.value = null; }
};

const roleBadge = (role) => ({ admin: 'bg-red-500/20 text-red-400', staff: 'bg-amber-500/20 text-amber-400', user: 'bg-blue-500/20 text-blue-400' }[role] || 'bg-gray-500/20 text-gray-400');
const avatarColor = (email) => { const h = [...(email || '')].reduce((a, c) => a + c.charCodeAt(0), 0); const colors = ['#6366f1','#8b5cf6','#06b6d4','#10b981','#f59e0b','#ef4444','#ec4899']; return colors[h % colors.length]; };
const formatDate = (d) => d ? new Date(d).toLocaleDateString('vi-VN') : '—';

onMounted(loadUsers);
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.modal-enter-active, .modal-leave-active { transition: opacity 0.2s; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
</style>

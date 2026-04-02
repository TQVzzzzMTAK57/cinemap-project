<template>
  <Teleport to="body">
    <Transition name="attr-table-modal">
      <div v-if="show"
         :class="['fixed inset-0 z-[9980] flex items-center justify-center p-6', isDarkMode ? 'bg-black/50 backdrop-blur-sm' : 'bg-white/70 backdrop-blur-[1px]']"
           @click.self="$emit('close')">

        <!-- Modal panel -->
        <div :class="['w-full max-w-5xl rounded-2xl border shadow-2xl overflow-hidden flex flex-col backdrop-blur-xl',
                      isDarkMode ? 'bg-zinc-950/98 border-white/10' : 'bg-white border-gray-300']"
             style="max-height: 80vh;">

          <!-- ── Header ── -->
          <div :class="['flex items-center justify-between px-5 py-3 border-b flex-shrink-0',
                  isDarkMode ? 'border-white/10' : 'border-gray-200']"
               :style="{ borderLeftColor: layerColor, borderLeftWidth: '4px' }">
            <div class="flex items-center gap-3">
              <span class="text-xl">{{ layerIcon }}</span>
              <div>
                <h2 :class="['text-sm font-bold', isDarkMode ? 'text-white' : 'text-gray-900']">Bảng thuộc tính — {{ layerName }}</h2>
                <p :class="['text-[11px]', isDarkMode ? 'text-gray-500' : 'text-gray-500']">
                  {{ filteredFeatures.length.toLocaleString() }} / {{ features.length.toLocaleString() }} đối tượng
                  <span v-if="searchQuery" class="text-emerald-400 ml-1">(đang lọc)</span>
                </p>
              </div>
            </div>
            <div class="flex items-center gap-2">
              <!-- Search -->
              <div class="relative">
                 <svg :class="['absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 pointer-events-none', isDarkMode ? 'text-gray-500' : 'text-gray-400']"
                     fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
                </svg>
                <input v-model="searchQuery"
                       type="text"
                       placeholder="Tìm kiếm..."
                       :class="['w-48 pl-8 pr-3 py-1.5 rounded-lg text-xs border focus:outline-none transition-all',
                                isDarkMode
                                  ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:border-white/30'
                                  : 'bg-white border-gray-300 text-gray-900 placeholder-gray-400 focus:border-blue-400']"/>
              </div>
              <!-- Close -->
              <button @click="$emit('close')"
                      :class="['p-1.5 rounded-lg transition-all', isDarkMode ? 'text-gray-500 hover:text-white hover:bg-white/10' : 'text-gray-500 hover:text-gray-900 hover:bg-gray-100']">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
                </svg>
              </button>
            </div>
          </div>

          <!-- ── Table ── -->
          <div :class="['flex-1 overflow-auto custom-scroll', isDarkMode ? 'scroll-theme-dark' : 'scroll-theme-light']" @wheel.stop>
            <table class="w-full text-xs border-collapse">
              <thead :class="['sticky top-0 z-10', isDarkMode ? 'bg-zinc-900' : 'bg-gray-50']">
                <tr>
                  <th v-for="col in columns" :key="col.key"
                      :class="['text-left px-3 py-2 text-[10px] font-bold uppercase tracking-wider border-b whitespace-nowrap cursor-pointer select-none transition-all',
                               isDarkMode ? 'text-gray-500 border-white/10 hover:text-gray-300' : 'text-gray-500 border-gray-200 hover:text-gray-700']"
                      :style="{ minWidth: col.width || 'auto' }"
                      @click="sort(col.key)">
                    {{ col.label }}
                    <span v-if="sortKey === col.key" class="ml-1 text-emerald-400">
                      {{ sortDir === 'asc' ? '↑' : '↓' }}
                    </span>
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(feature, idx) in pagedFeatures" :key="feature.gid || idx"
                    :class="[
                      'border-b transition-all cursor-pointer',
                      isDarkMode ? 'border-white/5 hover:bg-white/5' : 'border-gray-100 hover:bg-gray-50',
                      selectedIdx === (currentPage * pageSize + idx) ? 'bg-emerald-500/10' : ''
                    ]"
                    @click="selectedIdx = currentPage * pageSize + idx">
                  <td v-for="col in columns" :key="col.key"
                      :class="['px-3 py-1.5 whitespace-nowrap max-w-[200px] overflow-hidden text-ellipsis', isDarkMode ? 'text-gray-300' : 'text-gray-700']"
                      :title="String(feature[col.key] ?? '')">

                    <!-- fclass badge -->
                    <template v-if="col.key === 'fclass' && feature[col.key]">
                      <span class="inline-flex items-center gap-1">
                        <span class="w-2 h-2 rounded-full flex-shrink-0"
                              :style="{ background: fclassColor(feature[col.key]) }"></span>
                        {{ fclassLabel(feature[col.key]) }}
                      </span>
                    </template>

                    <!-- maxspeed -->
                    <template v-else-if="col.key === 'maxspeed' && feature[col.key]">
                      <span :class="['font-mono', isDarkMode ? 'text-amber-400' : 'text-amber-600']">{{ feature[col.key] }} km/h</span>
                    </template>

                    <!-- tên đường (highlight) -->
                    <template v-else-if="col.key === 'name'">
                      <span class="font-medium" :class="feature[col.key] ? (isDarkMode ? 'text-white' : 'text-gray-900') : 'text-gray-500 italic'">
                        {{ feature[col.key] || '(Không có tên)' }}
                      </span>
                    </template>

                    <!-- default -->
                    <template v-else>
                      <span :class="(feature[col.key] === null || feature[col.key] === undefined || feature[col.key] === '') ? 'text-gray-500 italic' : ''">
                        {{ feature[col.key] !== null && feature[col.key] !== undefined && feature[col.key] !== '' ? feature[col.key] : '–' }}
                      </span>
                    </template>

                  </td>
                </tr>

                <!-- Empty state -->
                <tr v-if="pagedFeatures.length === 0">
                  <td :colspan="columns.length" :class="['px-4 py-8 text-center', isDarkMode ? 'text-gray-600' : 'text-gray-500']">
                    Không tìm thấy đối tượng nào
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- ── Pagination ── -->
          <div :class="['flex items-center justify-between px-5 py-2.5 border-t flex-shrink-0', isDarkMode ? 'border-white/10 bg-zinc-950' : 'border-gray-200 bg-gray-50']">
            <div :class="['text-[11px]', isDarkMode ? 'text-gray-600' : 'text-gray-500']">
              Trang {{ currentPage + 1 }} / {{ totalPages }} •
              Hiển thị {{ pagedFeatures.length }} trong {{ filteredFeatures.length.toLocaleString() }} bản ghi
            </div>
            <div class="flex items-center gap-1">
              <button @click="currentPage = 0" :disabled="currentPage === 0"
                      :class="['px-2 py-1 rounded text-[11px] disabled:opacity-30 transition-all', isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200']">«</button>
              <button @click="currentPage--" :disabled="currentPage === 0"
                      :class="['px-2 py-1 rounded text-[11px] disabled:opacity-30 transition-all', isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200']">‹</button>

              <span v-for="p in visiblePages" :key="p">
                <button v-if="p !== '...'"
                        @click="currentPage = p"
                        class="w-7 h-7 rounded text-[11px] transition-all font-medium"
                  :class="currentPage === p ? 'bg-emerald-600 text-white' : (isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-200')">
                  {{ p + 1 }}
                </button>
                <span v-else :class="['px-1 text-[11px]', isDarkMode ? 'text-gray-600' : 'text-gray-500']">...</span>
              </span>

              <button @click="currentPage++" :disabled="currentPage >= totalPages - 1"
                      :class="['px-2 py-1 rounded text-[11px] disabled:opacity-30 transition-all', isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200']">›</button>
              <button @click="currentPage = totalPages - 1" :disabled="currentPage >= totalPages - 1"
                      :class="['px-2 py-1 rounded text-[11px] disabled:opacity-30 transition-all', isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200']">»</button>
            </div>
          </div>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch } from 'vue';

const props = defineProps({
  show: Boolean,
  isDarkMode: { type: Boolean, default: true },
  layerType: String,   // 'roads' | 'junctions' | 'cinema'
  features: { type: Array, default: () => [] },
});
defineEmits(['close']);

const PAGE_SIZE = 50;
const searchQuery = ref('');
const currentPage = ref(0);
const selectedIdx = ref(-1);
const sortKey = ref('gid');
const sortDir = ref('asc');

// Reset page khi search thay đổi
watch(searchQuery, () => { currentPage.value = 0; });
watch(() => props.show, (v) => { if (v) { searchQuery.value = ''; currentPage.value = 0; selectedIdx.value = -1; } });

// ── Config theo layer type ──────────────────────────
const ROAD_COLUMNS = [
  { key: 'gid',      label: 'GID',            width: '60px' },
  { key: 'name',     label: 'Tên đường',       width: '180px' },
  { key: 'fclass',   label: 'Phân loại',       width: '140px' },
  { key: 'maxspeed', label: 'Tốc độ (km/h)',   width: '100px' },
  { key: 'oneway',   label: 'Một chiều',       width: '80px' },
];
const JUNCTION_COLUMNS = [
  { key: 'gid',         label: 'GID',       width: '80px' },
  { key: 'junction_id', label: 'Mã nút',    width: '120px' },
];
const CINEMA_COLUMNS = [
  { key: 'id',       label: 'ID',         width: '60px' },
  { key: 'name',     label: 'Tên rạp',    width: '200px' },
  { key: 'brand',    label: 'Thương hiệu',width: '100px' },
  { key: 'address',  label: 'Địa chỉ',    width: '260px' },
  { key: 'district', label: 'Quận',       width: '100px' },
  { key: 'rating',   label: 'Đánh giá',   width: '80px' },
];

const columns = computed(() => {
  if (props.layerType === 'roads') return ROAD_COLUMNS;
  if (props.layerType === 'junctions') return JUNCTION_COLUMNS;
  return CINEMA_COLUMNS;
});

const layerName = computed(() => ({
  roads: 'Mạng lưới đường bộ',
  junctions: 'Nút giao thông',
  cinema: 'Rạp chiếu phim',
}[props.layerType] || 'Layer'));

const layerIcon = computed(() => ({
  roads: '🛣️', junctions: '⬡', cinema: '🎬',
}[props.layerType] || '📍'));

const layerColor = computed(() => ({
  roads: '#f0c040', junctions: '#8b5cf6', cinema: '#dc2626',
}[props.layerType] || '#6272a4'));

// ── fclass helpers ──────────────────────────────────
const FCLASS_LABELS = {
  motorway: 'Cao tốc/Vành đai', trunk: 'Vành đai lớn',
  primary: 'Quốc lộ', secondary: 'Tỉnh lộ', tertiary: 'Đường nhánh',
  residential: 'Dân sinh', service: 'Dịch vụ',
  unclassified: 'Chưa phân loại', footway: 'Đi bộ', cycleway: 'Xe đạp',
};
const FCLASS_COLORS = {
  motorway: '#ff2d55', trunk: '#ff6b00', primary: '#f0c040',
  secondary: '#2ecc71', tertiary: '#1abc9c', residential: '#bd93f9',
  default: '#6272a4',
};
const fclassLabel = (fc) => FCLASS_LABELS[fc] || fc;
const fclassColor = (fc) => FCLASS_COLORS[fc] || FCLASS_COLORS.default;

// ── Search filter ───────────────────────────────────
const filteredFeatures = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return sortedFeatures.value;
  return sortedFeatures.value.filter(f =>
    columns.value.some(col => {
      const v = f[col.key];
      return v !== null && v !== undefined && String(v).toLowerCase().includes(q);
    })
  );
});

// ── Sort ────────────────────────────────────────────
const sortedFeatures = computed(() => {
  const arr = [...props.features];
  if (!sortKey.value) return arr;
  return arr.sort((a, b) => {
    const av = a[sortKey.value] ?? '', bv = b[sortKey.value] ?? '';
    const cmp = typeof av === 'number' ? av - bv : String(av).localeCompare(String(bv), 'vi');
    return sortDir.value === 'asc' ? cmp : -cmp;
  });
});

const sort = (key) => {
  if (sortKey.value === key) sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc';
  else { sortKey.value = key; sortDir.value = 'asc'; }
  currentPage.value = 0;
};

// ── Pagination ──────────────────────────────────────
const pageSize = PAGE_SIZE;
const totalPages = computed(() => Math.max(1, Math.ceil(filteredFeatures.value.length / pageSize)));
const pagedFeatures = computed(() => {
  const start = currentPage.value * pageSize;
  return filteredFeatures.value.slice(start, start + pageSize);
});
const visiblePages = computed(() => {
  const total = totalPages.value;
  const cur = currentPage.value;
  if (total <= 7) return Array.from({ length: total }, (_, i) => i);
  const pages = [];
  if (cur > 2) { pages.push(0); if (cur > 3) pages.push('...'); }
  for (let i = Math.max(0, cur - 1); i <= Math.min(total - 1, cur + 1); i++) pages.push(i);
  if (cur < total - 3) { if (cur < total - 4) pages.push('...'); pages.push(total - 1); }
  return pages;
});
</script>

<style scoped>
.attr-table-modal-enter-active { transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1); }
.attr-table-modal-leave-active { transition: all 0.2s ease-in; }
.attr-table-modal-enter-from  { opacity: 0; transform: scale(0.95); }
.attr-table-modal-leave-to    { opacity: 0; transform: scale(0.95); }

.custom-scroll::-webkit-scrollbar { width: 5px; height: 5px; }
.custom-scroll::-webkit-scrollbar-track { background: transparent; }
.scroll-theme-dark::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.12); border-radius: 3px; }
.scroll-theme-dark::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.2); }
.scroll-theme-light::-webkit-scrollbar-thumb { background: rgba(100,116,139,0.35); border-radius: 3px; }
.scroll-theme-light::-webkit-scrollbar-thumb:hover { background: rgba(100,116,139,0.55); }
</style>

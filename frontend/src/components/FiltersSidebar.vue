<template>
  <aside :class="['fixed left-0 top-16 bottom-0 w-full max-w-[320px] border-r flex flex-col z-20 shadow-2xl transition-all duration-300',
                   isDarkMode ? 'bg-zinc-950/80 border-white/10 backdrop-blur-xl' : 'bg-white border-blue-100']">

    <!-- ── Tab Switcher ── -->
    <div :class="['flex border-b', isDarkMode ? 'border-white/10' : 'border-blue-100']">

      <!-- Tab: Bộ lọc -->
      <button @click="$emit('update:activeTab', 'filters')"
              :class="tabClass('filters')">
        <span class="flex items-center justify-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"/>
          </svg>
          <span>Bộ lọc</span>
          <span v-if="activeFilterCount > 0"
                :class="['text-[9px] font-black px-1.5 py-0.5 rounded-full', isDarkMode ? 'bg-red-500 text-white' : 'bg-blue-600 text-white']">
            {{ activeFilterCount }}
          </span>
        </span>
      </button>

      <!-- Tab: Danh sách -->
      <button @click="$emit('update:activeTab', 'list')"
              :class="tabClass('list')">
        <span class="flex items-center justify-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 10h16M4 14h16M4 18h16"/>
          </svg>
          <span>Rạp</span>
          <span v-if="isLoading" class="w-3 h-3 rounded-full border-2 border-current border-t-transparent animate-spin opacity-60"></span>
          <span v-else :class="['text-[9px] font-black px-1.5 py-0.5 rounded-full', isDarkMode ? 'bg-white/10 text-gray-300' : 'bg-blue-100 text-blue-700']">
            {{ filteredCinemas.length }}
          </span>
        </span>
      </button>

      <!-- Tab: Layers -->
      <button @click="$emit('update:activeTab', 'layers')"
              :class="tabClass('layers')">
        <span class="flex items-center justify-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
          </svg>
          <span>Layers</span>
          <span v-if="activeLayerCount > 0"
                class="text-[9px] font-black px-1.5 py-0.5 rounded-full bg-emerald-500 text-white">
            {{ activeLayerCount }}
          </span>
        </span>
      </button>

    </div>

    <!-- ── Content Area ── -->
    <div class="flex-1 overflow-y-auto custom-scrollbar">

      <!-- ── Filters Tab ── -->
      <div v-show="activeTab === 'filters'" class="p-4 space-y-6">
        <!-- Statistics Cards -->
        <div class="grid grid-cols-3 gap-2">
          <div :class="['rounded-xl p-3 text-center border',
                         isDarkMode ? 'bg-gradient-to-br from-red-600/20 to-red-600/5 border-red-500/30' : 'bg-gradient-to-br from-blue-600 to-blue-500 border-blue-400']">
            <div :class="['text-2xl font-black', 'text-white']">{{ filteredCinemas.length }}</div>
            <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-100']">Tổng rạp</div>
          </div>
          <div :class="['rounded-xl p-3 text-center border',
                         isDarkMode ? 'bg-gradient-to-br from-emerald-600/20 to-emerald-600/5 border-emerald-500/30' : 'bg-gradient-to-br from-blue-500 to-blue-400 border-blue-300']">
            <div :class="['text-2xl font-black', 'text-white']">{{ openCount }}</div>
            <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-100']">Đang mở</div>
          </div>
          <div :class="['rounded-xl p-3 text-center border',
                         isDarkMode ? 'bg-gradient-to-br from-yellow-600/20 to-yellow-600/5 border-yellow-500/30' : 'bg-gradient-to-br from-blue-400 to-blue-300 border-blue-200']">
            <div :class="['text-2xl font-black', 'text-white']">{{ avgRating }}</div>
            <div :class="['text-[10px] mt-1 font-medium', isDarkMode ? 'text-gray-400' : 'text-blue-50']">Đánh giá TB</div>
          </div>
        </div>

        <!-- Cinema Brands Filter -->
        <div>
          <div class="flex items-center justify-between mb-3">
            <div class="flex items-center space-x-2">
              <svg :class="['w-4 h-4', isDarkMode ? 'text-gray-400' : 'text-blue-500']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/>
              </svg>
              <h3 :class="['text-xs font-bold uppercase tracking-wider', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Cụm rạp</h3>
            </div>
            <button v-if="hasActiveFilters" @click="$emit('clearAllFilters')"
                    :class="['text-xs font-semibold flex items-center gap-1 transition-colors px-2 py-1 rounded-lg border',
                             isDarkMode ? 'text-red-400 hover:text-red-300 border-red-500/30 hover:bg-red-500/10' : 'text-blue-500 hover:text-blue-700 border-blue-200 hover:bg-blue-50']">
              <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
              </svg>
              Xóa lọc
            </button>
          </div>
          <div class="flex flex-wrap gap-2">
            <button v-for="brand in availableBrands" :key="brand.name"
                    @click="$emit('toggleFilter', 'brand', brand.name)"
                    :class="['px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border flex items-center gap-1.5',
                             selectedFilters.brands.includes(brand.name)
                               ? (isDarkMode ? 'bg-red-600 border-red-500 text-white shadow-sm' : 'bg-blue-600 border-blue-500 text-white shadow-sm')
                               : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10 hover:text-white' : 'bg-white border-blue-200 text-blue-600 hover:bg-blue-50 hover:border-blue-400')]">
              {{ brand.name }}
              <span :class="['text-[9px] opacity-60', selectedFilters.brands.includes(brand.name) ? 'text-white' : '']">({{ brand.count }})</span>
            </button>
          </div>
        </div>

        <!-- Districts Filter -->
        <div>
          <div class="flex items-center space-x-2 mb-3">
            <svg :class="['w-4 h-4', isDarkMode ? 'text-gray-400' : 'text-blue-500']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/>
            </svg>
            <h3 :class="['text-xs font-bold uppercase tracking-wider', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Quận / Huyện</h3>
          </div>
          <div class="flex flex-wrap gap-2">
            <button v-for="district in allDistricts" :key="district"
                    @click="$emit('toggleFilter', 'district', district)"
                    :class="['px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border',
                             selectedFilters.districts.includes(district)
                               ? (isDarkMode ? 'bg-red-600 border-red-500 text-white shadow-sm' : 'bg-blue-600 border-blue-500 text-white shadow-sm')
                               : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10 hover:text-white' : 'bg-white border-blue-200 text-blue-600 hover:bg-blue-50 hover:border-blue-400')]">
              {{ district }}
            </button>
          </div>
        </div>

        <!-- Radius Filter -->
        <div v-if="userLocation">
          <div class="flex items-center space-x-2 mb-3">
            <svg :class="['w-4 h-4', isDarkMode ? 'text-gray-400' : 'text-blue-500']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
            </svg>
            <h3 :class="['text-xs font-bold uppercase tracking-wider', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Bán kính từ vị trí</h3>
          </div>
          <div class="flex flex-wrap gap-2">
            <button @click="$emit('update:radiusFilter', null)"
                    :class="['px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border',
                             radiusFilter === null
                               ? (isDarkMode ? 'bg-red-600 border-red-500 text-white shadow-sm' : 'bg-blue-600 border-blue-500 text-white shadow-sm')
                               : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10 hover:text-white' : 'bg-white border-blue-200 text-blue-600 hover:bg-blue-50 hover:border-blue-400')]">
              Tất cả
            </button>
            <button v-for="radius in [1, 2, 3, 5, 10]" :key="radius"
                    @click="$emit('update:radiusFilter', radius)"
                    :class="['px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border',
                             radiusFilter === radius
                               ? (isDarkMode ? 'bg-red-600 border-red-500 text-white shadow-sm' : 'bg-blue-600 border-blue-500 text-white shadow-sm')
                               : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10 hover:text-white' : 'bg-white border-blue-200 text-blue-600 hover:bg-blue-50 hover:border-blue-400')]">
              {{ radius }}km
            </button>
            <button @click="$emit('showRadiusDialog')"
                    :class="['px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border',
                             isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10 hover:text-white' : 'bg-white border-blue-200 text-blue-600 hover:bg-blue-50 hover:border-blue-400']">
              Tùy chỉnh...
            </button>
          </div>
          <p v-if="radiusFilter" :class="['text-xs mt-2', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
            Hiển thị rạp trong vòng {{ radiusFilter }}km từ vị trí của bạn
          </p>
        </div>
        <div v-else :class="['rounded-xl p-4 border text-center', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
          <div class="text-2xl mb-2">📍</div>
          <p :class="['text-xs font-semibold mb-2', isDarkMode ? 'text-gray-300' : 'text-blue-700']">Bật định vị để lọc theo khoảng cách</p>
          <p :class="['text-[10px]', isDarkMode ? 'text-gray-500' : 'text-blue-400']">Sử dụng nút "Bật định vị" trên thanh tìm kiếm</p>
        </div>
      </div>

      <!-- ── Danh sách Tab ── -->
      <div v-show="activeTab === 'list'" class="p-4 space-y-3">
        <div v-if="isLoading" class="space-y-3">
          <div v-for="i in 4" :key="i"
               :class="['rounded-xl border p-3 animate-pulse', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
            <div class="flex gap-3">
              <div :class="['w-16 h-16 rounded-lg flex-shrink-0', isDarkMode ? 'bg-white/10' : 'bg-blue-200']"></div>
              <div class="flex-1 space-y-2">
                <div :class="['h-3 rounded w-3/4', isDarkMode ? 'bg-white/10' : 'bg-blue-200']"></div>
                <div :class="['h-2 rounded w-full', isDarkMode ? 'bg-white/5' : 'bg-blue-100']"></div>
                <div :class="['h-2 rounded w-1/2', isDarkMode ? 'bg-white/5' : 'bg-blue-100']"></div>
              </div>
            </div>
          </div>
        </div>
        <CinemaList v-else
          :filteredCinemas="filteredCinemas"
          :selectedCinema="selectedCinema"
          :nearestCinema="nearestCinema"
          :userLocation="userLocation"
          :isDarkMode="isDarkMode"
          :sortBy="sortBy"
          @update:sortBy="$emit('update:sortBy', $event)"
          @selectCinema="$emit('selectCinema', $event)"
          @zoomToNearestCinema="$emit('zoomToNearestCinema')"
          @clearAllFilters="$emit('clearAllFilters')"
        />
      </div>

      <!-- ── Layers Tab ── -->
      <div v-show="activeTab === 'layers'" class="p-3 space-y-2">

        <!-- Section header -->
        <div class="flex items-center gap-2 px-1 py-1">
          <div class="w-6 h-6 rounded-lg bg-emerald-500/20 flex items-center justify-center">
            <svg class="w-3.5 h-3.5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
            </svg>
          </div>
          <h2 :class="['text-xs font-bold uppercase tracking-wider', isDarkMode ? 'text-gray-300' : 'text-gray-600']">
            Quản lý Layer
          </h2>
          <span :class="['ml-auto text-[10px] font-medium px-1.5 py-0.5 rounded-full',
                          isDarkMode ? 'bg-white/10 text-gray-400' : 'bg-gray-100 text-gray-500']">
            Click phải để xem thêm
          </span>
        </div>

        <!-- Layer items -->
        <LayerItem id="layer-cinema" layerKey="cinema"
          :isDarkMode="isDarkMode" label="Rạp chiếu phim" description="31 rạp tại Hà Nội"
          icon="🎬" color="#dc2626" :active="layers.cinema" :loading="false"
          @toggle="$emit('toggle-layer', 'cinema')"
          @layer-action="$emit('layer-action', $event)"
        />

        <LayerItem id="layer-roads" layerKey="roads"
          :isDarkMode="isDarkMode" label="Mạng lưới đường bộ" :description="roadsDesc"
          icon="🛣️" color="#f0c040" :active="layers.roads" :loading="isLoadingRoads"
          @toggle="$emit('toggle-layer', 'roads')"
          @layer-action="$emit('layer-action', $event)"
        />

        <!-- Road type filter -->
        <Transition name="fade">
          <div v-if="layers.roads" class="ml-4 pl-3 border-l-2 border-white/20 space-y-1">
            <div class="flex items-center justify-between mb-2">
              <p :class="['text-[10px] font-semibold uppercase tracking-wider', isDarkMode ? 'text-gray-500' : 'text-blue-400']">
                Lọc loại đường
              </p>
              <span :class="['text-[9px]', isDarkMode ? 'text-gray-600' : 'text-blue-300']">LOD tự động theo zoom</span>
            </div>
            <div class="grid grid-cols-2 gap-1">
              <button v-for="rt in roadTypes" :key="rt.value"
                      @click="$emit('toggle-road-type', rt.value)"
                      class="px-2 py-1 rounded-lg text-[10px] font-bold transition-all border flex items-center gap-1.5"
                      :style="selectedRoadTypes.includes(rt.value)
                        ? { background: rt.color + '33', borderColor: rt.color + '88', color: rt.color }
                        : { borderColor: 'rgba(255,255,255,0.1)', color: 'rgba(150,150,150,0.7)' }">
                <span class="w-2 h-2 rounded-full flex-shrink-0" :style="{ background: rt.color }"></span>
                {{ rt.label }}
              </button>
            </div>
          </div>
        </Transition>

        <LayerItem id="layer-junctions" layerKey="junctions"
          :isDarkMode="isDarkMode" label="Nút giao thông" :description="junctionsDesc"
          icon="⬡" color="#8b5cf6" :active="layers.junctions" :loading="isLoadingJunctions"
          @toggle="$emit('toggle-layer', 'junctions')"
          @layer-action="$emit('layer-action', $event)"
        />

        <!-- Legend -->
        <div :class="['rounded-xl border p-3 mt-2 space-y-1.5', isDarkMode ? 'bg-white/3 border-white/8' : 'bg-gray-50 border-gray-200']">
          <p :class="['text-[10px] font-bold uppercase tracking-wider mb-2', isDarkMode ? 'text-gray-500' : 'text-gray-400']">Chú giải</p>
          <div v-for="leg in legend" :key="leg.label" class="flex items-center gap-2">
            <component :is="leg.shape === 'line' ? 'div' : leg.shape === 'dash' ? 'div' : 'div'"
                       class="flex-shrink-0"
                       :style="leg.style"></component>
            <span :class="['text-[10px]', isDarkMode ? 'text-gray-400' : 'text-gray-600']">{{ leg.label }}</span>
          </div>
          <p :class="['text-[9px] mt-2 pt-2 border-t', isDarkMode ? 'text-gray-600 border-white/10' : 'text-gray-400 border-gray-200']">
            ☛ Click phải → xem thuộc tính đối tượng
          </p>
        </div>

      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue';
import CinemaList from './CinemaList.vue';
import LayerItem from './LayerItem.vue';

const props = defineProps({
  activeTab: String,
  filteredCinemas: { type: Array, default: () => [] },
  selectedCinema: Object,
  nearestCinema: Object,
  selectedFilters: Object,
  radiusFilter: { type: Number, default: null },
  userLocation: Object,
  isDarkMode: Boolean,
  sortBy: String,
  searchQuery: String,
  isLoading: Boolean,
  // GIS layer props
  layers: { type: Object, default: () => ({ cinema: true, roads: false, junctions: false }) },
  isLoadingRoads: Boolean,
  isLoadingJunctions: Boolean,
  roadsCount: { type: Number, default: 0 },
  junctionsCount: { type: Number, default: 0 },
  selectedRoadTypes: { type: Array, default: () => [] },
});

defineEmits([
  'update:activeTab',
  'toggleFilter', 'clearAllFilters', 'update:radiusFilter', 'showRadiusDialog',
  'update:sortBy', 'selectCinema', 'zoomToNearestCinema',
  // Layer events
  'toggle-layer', 'toggle-road-type', 'layer-action',
]);

// ── Tab class helper ────────────────────────────────
const tabClass = (tab) => {
  const base = 'flex-1 py-2.5 text-xs font-semibold transition-all border-b-2';
  const active = props.isDarkMode
    ? 'text-white border-emerald-500 bg-white/5'
    : 'text-blue-700 border-blue-600 bg-blue-50';
  const inactive = props.isDarkMode
    ? 'text-gray-400 border-transparent hover:text-gray-300 hover:bg-white/5'
    : 'text-blue-400 border-transparent hover:text-blue-600 hover:bg-blue-50/60';
  return [base, props.activeTab === tab ? active : inactive];
};

// ── Road type filter config ────────────────────────
const roadTypes = [
  { value: 'motorway',   label: 'Vành đai/CT',  color: '#ff2d55' },
  { value: 'trunk',      label: 'Vành đai lớn', color: '#ff6b00' },
  { value: 'primary',    label: 'Quốc lộ',      color: '#f0c040' },
  { value: 'secondary',  label: 'Tỉnh lộ',      color: '#2ecc71' },
  { value: 'tertiary',   label: 'Đường nhánh',  color: '#1abc9c' },
  { value: 'residential',label: 'Dân cư',       color: '#bd93f9' },
  { value: 'service',    label: 'Dịch vụ',      color: '#6272a4' },
  { value: 'footway',    label: 'Khác',          color: '#f1fa8c' },
];

// ── Descriptions ────────────────────────────────────
const roadsDesc = computed(() =>
  props.roadsCount > 0 ? `${props.roadsCount.toLocaleString()} tuyến đường` : 'Giao thông Hà Nội'
);
const junctionsDesc = computed(() =>
  props.junctionsCount > 0 ? `${props.junctionsCount.toLocaleString()} nút giao` : 'Giao lộ Hà Nội'
);

// ── Active layer count badge ─────────────────────────
const activeLayerCount = computed(() => Object.values(props.layers).filter(Boolean).length);

// ── Legend items ─────────────────────────────────────
const legend = [
  { label: 'Vành đai / Cao tốc', shape: 'line', style: 'width:20px;height:3px;background:#ff2d55;border-radius:2px' },
  { label: 'Quốc lộ',            shape: 'line', style: 'width:20px;height:2px;background:#f0c040;border-radius:2px' },
  { label: 'Tỉnh lộ / Đường nhánh', shape: 'line', style: 'width:20px;height:2px;background:#2ecc71;border-radius:2px' },
  { label: 'Đường dân cư',       shape: 'dash', style: 'width:20px;height:1px;background:repeating-linear-gradient(90deg,#bd93f9 0,#bd93f9 4px,transparent 4px,transparent 8px)' },
  { label: 'Nút giao thông (zoom ≥ 14)', shape: 'dot', style: 'width:10px;height:10px;border-radius:50%;background:rgba(139,92,246,0.85);flex-shrink:0' },
  { label: 'Rạp chiếu phim',     shape: 'dot', style: 'width:10px;height:10px;border-radius:50%;background:#dc2626;flex-shrink:0' },
];

// ── Filters computed ────────────────────────────────
const allDistricts = ['Hoàn Kiếm', 'Ba Đình', 'Đống Đa', 'Hai Bà Trưng', 'Hoàng Mai', 'Thanh Xuân', 'Cầu Giấy', 'Long Biên', 'Tây Hồ', 'Nam Từ Liêm', 'Bắc Từ Liêm', 'Hà Đông'];
const availableBrands = computed(() => {
  const brands = ['CGV', 'Lotte', 'BHD', 'Galaxy', 'Beta', 'Khác'];
  return brands.map(name => ({
    name,
    count: props.filteredCinemas.filter(c =>
      name === 'Khác' ? !['CGV', 'Lotte', 'BHD', 'Galaxy', 'Beta'].includes(c.brand) : c.brand === name
    ).length
  })).filter(b => b.count > 0 || props.selectedFilters?.brands?.includes(b.name));
});
const activeFilterCount = computed(() =>
  (props.selectedFilters?.brands?.length || 0) +
  (props.selectedFilters?.districts?.length || 0) +
  (props.radiusFilter ? 1 : 0) +
  (props.searchQuery ? 1 : 0)
);
const openCount = computed(() => props.filteredCinemas.filter(c => c.rating >= 3.5).length);
const avgRating = computed(() => {
  if (!props.filteredCinemas.length) return '—';
  return (props.filteredCinemas.reduce((a, c) => a + (c.rating || 0), 0) / props.filteredCinemas.length).toFixed(1);
});
const hasActiveFilters = computed(() =>
  (props.selectedFilters?.brands?.length > 0) ||
  (props.selectedFilters?.districts?.length > 0) ||
  props.radiusFilter !== null || !!props.searchQuery
);
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.custom-scrollbar::-webkit-scrollbar-thumb:hover { background: rgba(59,130,246,0.5); }
.fade-enter-active, .fade-leave-active { transition: all 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: translateY(-4px); }
</style>

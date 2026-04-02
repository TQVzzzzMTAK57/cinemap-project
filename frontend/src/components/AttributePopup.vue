<template>
  <Transition name="attr-pop">
    <div v-if="show && feature"
         :style="{ left: `${pos.x}px`, top: `${pos.y}px` }"
          :class="['fixed z-[9999] w-72 rounded-2xl border shadow-2xl overflow-hidden backdrop-blur-xl',
             isDarkMode ? 'bg-zinc-950/98 border-white/15' : 'bg-white border-gray-300']"
         @click.stop>

      <!-- Header -->
      <div :class="['flex items-center justify-between px-4 py-2.5 border-b', isDarkMode ? 'border-white/10' : 'border-gray-200']"
           :style="{ background: `${headerColor}22`, borderLeftColor: headerColor, borderLeftWidth: '3px' }">
        <div class="flex items-center gap-2">
          <span class="text-base">{{ featureIcon }}</span>
          <div>
            <p :class="['text-xs font-bold', isDarkMode ? 'text-white' : 'text-gray-900']">{{ featureType }}</p>
            <p :class="['text-[10px]', isDarkMode ? 'text-gray-400' : 'text-gray-600']">{{ featureSubtype }}</p>
          </div>
        </div>
        <button @click="$emit('close')" :class="['p-1 rounded-lg transition-all', isDarkMode ? 'text-gray-500 hover:text-white hover:bg-white/10' : 'text-gray-500 hover:text-gray-900 hover:bg-gray-100']">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Attributes table -->
      <div :class="['p-3 max-h-72 overflow-y-auto custom-scroll', isDarkMode ? 'scroll-dark' : 'scroll-light']">
        <table class="w-full text-xs">
          <tbody>
            <tr v-for="(val, key) in displayProps" :key="key"
                :class="['border-b last:border-0 transition-all', isDarkMode ? 'border-white/5 hover:bg-white/5' : 'border-gray-100 hover:bg-gray-50']">
              <td :class="['py-1.5 pr-2 font-semibold whitespace-nowrap align-top w-1/3', isDarkMode ? 'text-gray-400' : 'text-gray-600']">{{ key }}</td>
              <td :class="['py-1.5 break-words', isDarkMode ? 'text-white' : 'text-gray-900']">
                <span v-if="val !== null && val !== '' && val !== undefined">{{ val }}</span>
                <span :class="['italic', isDarkMode ? 'text-gray-600' : 'text-gray-400']">–</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Footer -->
      <div :class="['px-4 py-2 border-t flex items-center gap-1.5', isDarkMode ? 'border-white/5 bg-white/3' : 'border-gray-100 bg-gray-50']">
        <svg :class="['w-3 h-3 flex-shrink-0', isDarkMode ? 'text-gray-500' : 'text-gray-400']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span :class="['text-[10px]', isDarkMode ? 'text-gray-500' : 'text-gray-500']">Click chuột phải để chọn đối tượng khác</span>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  show: Boolean,
  isDarkMode: { type: Boolean, default: true },
  feature: Object,    // OL Feature object
  pos: { type: Object, default: () => ({ x: 0, y: 0 }) },
});
defineEmits(['close']);

// FCLASS → display labels
const FCLASS_LABELS = {
  motorway:      'Đường cao tốc / Vành đai',
  trunk:         'Đường vành đai lớn',
  primary:       'Quốc lộ',
  secondary:     'Tỉnh lộ / Đường chính',
  tertiary:      'Đường nhánh cấp 3',
  residential:   'Đường dân sinh',
  service:       'Đường dịch vụ / Nội bộ',
  unclassified:  'Đường chưa phân loại',
  footway:       'Đường bộ hành',
  cycleway:      'Làn xe đạp',
  pedestrian:    'Khu đi bộ',
  living_street: 'Phố sinh thái',
  track:         'Đường mòn',
  steps:         'Cầu thang / Bậc thang',
  motorway_link: 'Nút lên/xuống cao tốc',
  trunk_link:    'Nút kết nối vành đai',
  path:          'Lối đi',
};

const FCLASS_COLORS = {
  motorway:     '#ff2d55',
  trunk:        '#ff6b00',
  primary:      '#f0c040',
  secondary:    '#2ecc71',
  tertiary:     '#1abc9c',
  residential:  '#95a5a6',
  service:      '#7f8c8d',
  default:      '#bdc3c7',
};

const featureIcon = computed(() => {
  if (!props.feature) return '📍';
  const t = props.feature.get('fclass');
  if (!t) return '⬡';  // junction
  if (['motorway', 'trunk'].includes(t)) return '🛣️';
  if (['primary', 'secondary'].includes(t)) return '🚗';
  if (t === 'footway' || t === 'pedestrian') return '🚶';
  return '🏙️';
});

const featureType = computed(() => {
  if (!props.feature) return '';
  const fc = props.feature.get('fclass');
  if (!fc) return 'Nút giao thông';
  return 'Đường bộ';
});

const featureSubtype = computed(() => {
  if (!props.feature) return '';
  const fc = props.feature.get('fclass');
  return FCLASS_LABELS[fc] || fc || 'Điểm giao lộ';
});

const headerColor = computed(() => {
  if (!props.feature) return '#8b5cf6';
  const fc = props.feature.get('fclass');
  if (!fc) return '#8b5cf6';
  return FCLASS_COLORS[fc] || FCLASS_COLORS.default;
});

const FIELD_LABELS = {
  gid:          'GID',
  name:         'Tên đường',
  fclass:       'Phân loại',
  maxspeed:     'Tốc độ tối đa',
  oneway:       'Một chiều',
  junction_id:  'Mã nút giao',
};

const ONEWAY_LABELS = { 'yes': 'Có', 'no': 'Không', 'B': 'Hai chiều', '': 'Không' };

const displayProps = computed(() => {
  if (!props.feature) return {};
  const raw = props.feature.getProperties();
  const result = {};
  const order = ['gid', 'name', 'fclass', 'maxspeed', 'oneway', 'junction_id'];

  for (const key of order) {
    if (key in raw && raw[key] !== null) {
      let val = raw[key];
      if (key === 'fclass') val = FCLASS_LABELS[val] || val;
      if (key === 'oneway') val = ONEWAY_LABELS[val] ?? val;
      if (key === 'maxspeed' && val) val = `${val} km/h`;
      result[FIELD_LABELS[key] || key] = val;
    }
  }
  return result;
});
</script>

<style scoped>
.attr-pop-enter-active, .attr-pop-leave-active {
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}
.attr-pop-enter-from, .attr-pop-leave-to {
  opacity: 0;
  transform: scale(0.92) translateY(-6px);
}
.custom-scroll::-webkit-scrollbar { width: 4px; }
.custom-scroll::-webkit-scrollbar-track { background: transparent; }
.scroll-dark::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 2px; }
.scroll-light::-webkit-scrollbar-thumb { background: rgba(100,116,139,0.45); border-radius: 2px; }
</style>

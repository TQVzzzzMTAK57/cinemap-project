<template>
  <div :class="['relative h-screen w-screen overflow-hidden font-sans', isDarkMode ? 'bg-zinc-900' : 'bg-[#f0f6ff]']">
    
    <!-- Header Bar -->
    <AppHeader 
      v-model:searchQuery="searchQuery"
      v-model:isDarkMode="isDarkMode"
      :isLoadingLocation="isLoadingLocation"
      :userLocation="userLocation"
      @getUserLocation="handleGetUserLocation"
      @openAuth="showAuthModal = true"
      @openUserPanel="showUserPanel = true"
      @openMovies="showMoviesPanel = !showMoviesPanel"
      @openCinemaManager="showCinemaManager = true"
      @openAdminManager="showAdminManager = true"
      @selectCinema="(c) => { selectCinema(c); showMoviesPanel = false; }"
      @selectMovie="(m) => { selectedMovie = m; showMovieModal = true; }"
      @selectPlace="handleSelectPlace"
    />



    <!-- Map -->
    <div id="map" class="absolute inset-0 z-0"></div>

    <!-- GIS Attribute Popup (mở từ Context Menu) -->
    <AttributePopup
      :show="attrPopup.show"
      :feature="attrPopup.feature"
      :pos="attrPopup.pos"
      :isDarkMode="isDarkMode"
      @close="attrPopup.show = false"
    />

    <!-- GIS Context Menu (right-click) -->
    <MapContextMenu
      :show="contextMenu.show"
      :feature="contextMenu.feature"
      :pos="contextMenu.pos"
      :coords="contextMenu.coords"
      :isDarkMode="isDarkMode"
      @close="contextMenu.show = false"
      @action="handleContextMenuAction"
    />

    <!-- Layer Attribute Table Modal (centered) -->
    <LayerAttributeTableModal
      :show="attrTable.show"
      :layerType="attrTable.layerType"
      :features="attrTable.features"
      :isDarkMode="isDarkMode"
      @close="attrTable.show = false"
    />

    <!-- Directions Panel (turn-by-turn chỉ đường) -->
    <DirectionsPanel
      :directions="routeDirections"
      :cinemaName="selectedCinema?.name"
      :transport="transportMode"
      @close="handleCloseDirections"
      @clear="handleClearRoute"
      @change-transport="handleChangeTransport"
    />




    <!-- Loading Overlay -->
    <transition name="fade">
      <div v-if="isLoadingCinemas" class="absolute inset-0 z-30 flex items-center justify-center bg-black/40 backdrop-blur-sm">
        <div :class="['flex flex-col items-center gap-4 px-8 py-6 rounded-2xl border shadow-2xl',
                       isDarkMode ? 'bg-zinc-900/95 border-white/10' : 'bg-white border-blue-100']">
          <div class="relative">
            <div class="w-12 h-12 rounded-full border-4 border-blue-600/20 border-t-blue-600 animate-spin"></div>
            <span class="absolute inset-0 flex items-center justify-center text-xl">🎬</span>
          </div>
          <div>
            <p :class="['text-sm font-bold text-center', isDarkMode ? 'text-white' : 'text-blue-900']">Đang tải dữ liệu rạp...</p>
            <p :class="['text-xs text-center mt-1', isDarkMode ? 'text-gray-400' : 'text-blue-500']">Kết nối tới CineMap API</p>
          </div>
        </div>
      </div>
    </transition>

    <!-- API Error Banner -->
    <transition name="fade">
      <div v-if="cinemaError && !isLoadingCinemas"
           :class="['absolute top-20 left-1/2 -translate-x-1/2 z-30 flex items-center gap-3 px-4 py-3 rounded-xl border shadow-lg text-sm font-semibold',
                    isDarkMode ? 'bg-red-950/90 border-red-500/30 text-red-200' : 'bg-red-50 border-red-300 text-red-700']">
        <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/>
        </svg>
        <span>Không thể kết nối API. Đang dùng dữ liệu mẫu.</span>
        <button @click="retryFetch" class="ml-2 underline hover:no-underline text-xs">Thử lại</button>
      </div>
    </transition>

    <!-- Sidebar -->
    <FiltersSidebar 
      v-model:activeTab="activeTab"
      v-model:sortBy="sortBy"
      v-model:radiusFilter="radiusFilter"
      :filteredCinemas="filteredCinemas"
      :selectedCinema="selectedCinema"
      :nearestCinema="nearestCinema"
      :selectedFilters="selectedFilters"
      :userLocation="userLocation"
      :isDarkMode="isDarkMode"
      :searchQuery="searchQuery"
      :isLoading="isLoadingCinemas"
      :layers="gisLayers"
      :isLoadingRoads="isLoadingRoads"
      :isLoadingJunctions="isLoadingJunctions"
      :roadsCount="roadsCount"
      :junctionsCount="junctionsCount"
      :selectedRoadTypes="selectedRoadTypes"
      @toggleFilter="toggleFilter"
      @clearAllFilters="clearAllFilters"
      @showRadiusDialog="showRadiusDialog = true"
      @selectCinema="selectCinema"
      @zoomToNearestCinema="zoomToNearestCinema"
      @toggle-layer="handleToggleLayer"
      @toggle-road-type="handleToggleRoadType"
      @layer-action="handleLayerAction"
    />

    <!-- Right Panel - Cinema Detail -->
    <CinemaDetailPanel 
      :selectedCinema="selectedCinema"
      v-model:detailTab="detailTab"
      :isLoadingRoute="isLoadingRoute"
      :isDarkMode="isDarkMode"
      :userLocation="userLocation"
      @close="selectedCinema = null"
      @drawRoute="handleDrawRoute"
    />

    <!-- Custom Radius Dialog -->
    <RadiusDialog 
      :showDialog="showRadiusDialog"
      :isDarkMode="isDarkMode"
      @close="showRadiusDialog = false"
      @apply="applyCustomRadius"
    />

    <!-- Map Controls -->
    <MapControls 
      :selectedCinema="selectedCinema"
      :userLocation="userLocation"
      :isDarkMode="isDarkMode"
      @getUserLocation="handleGetUserLocation"
      @zoomIn="zoomIn"
      @zoomOut="zoomOut"
      @clearRoute="handleClearRoute"
    />

    <!-- Stats Bar + Coordinates -->
    <StatsBar :isDarkMode="isDarkMode" :mapCoords="mapCoords" :refreshKey="statsRefreshKey" />

    <!-- Toast Notification -->
    <ToastNotification ref="toastRef" />

    <!-- Auth Modal -->
    <AuthModal
      :show="showAuthModal"
      :isDarkMode="isDarkMode"
      @close="showAuthModal = false"
      @logged-in="showAuthModal = false"
    />

    <!-- User Panel -->
    <UserPanel
      :show="showUserPanel"
      :isDarkMode="isDarkMode"
      @close="showUserPanel = false"
      @logged-out="showUserPanel = false"
      @select-cinema="(c) => { selectCinema(c); showUserPanel = false; }"
    />

    <!-- Movies Panel -->
    <MoviesPanel
      :show="showMoviesPanel"
      :isDarkMode="isDarkMode"
      @close="showMoviesPanel = false"
      @open-movie="(m) => { selectedMovie = m; showMovieModal = true; }"
    />

    <!-- Movie Detail Modal -->
    <MovieModal
      :show="showMovieModal"
      :movie="selectedMovie"
      :isDarkMode="isDarkMode"
      @close="showMovieModal = false"
      @find-cinemas="(m) => { showMovieModal = false; showMoviesPanel = false; }"
    />

    <!-- Cinema Manager Panel -->
    <CinemaManagerPanel
      :show="showCinemaManager"
      :isDarkMode="isDarkMode"
      @close="showCinemaManager = false"
      @view-on-map="(c) => { selectCinema(c); showCinemaManager = false; }"
      @data-changed="handleCinemaDataChanged"
    />

    <!-- Admin Manager Panel (Users/Movies/Showtimes) -->
    <AdminManagerPanel
      :show="showAdminManager"
      :isDarkMode="isDarkMode"
      @close="showAdminManager = false"
    />
  </div>
</template>

<script setup>
import { onMounted, ref, computed, watch, reactive } from 'vue';
import 'ol/ol.css';
import { toLonLat, fromLonLat } from 'ol/proj';

// Components
import AppHeader from './components/AppHeader.vue';
import FiltersSidebar from './components/FiltersSidebar.vue';
import CinemaDetailPanel from './components/CinemaDetailPanel.vue';
import RadiusDialog from './components/RadiusDialog.vue';
import MapControls from './components/MapControls.vue';
import ToastNotification from './components/ToastNotification.vue';
import AuthModal from './components/AuthModal.vue';
import UserPanel from './components/UserPanel.vue';
import MoviesPanel from './components/MoviesPanel.vue';
import MovieModal from './components/MovieModal.vue';
import StatsBar from './components/StatsBar.vue';
import CinemaManagerPanel from './components/CinemaManagerPanel.vue';
import AdminManagerPanel from './components/AdminManagerPanel.vue';
import LayersPanel from './components/LayersPanel.vue';
import AttributePopup from './components/AttributePopup.vue';
import MapContextMenu from './components/MapContextMenu.vue';
import LayerAttributeTableModal from './components/LayerAttributeTableModal.vue';
import DirectionsPanel from './components/DirectionsPanel.vue';

// Composables
import { useCinemaData } from './composables/useCinemaData';
import { useGeolocation } from './composables/useGeolocation';
import { useMapLogic } from './composables/useMapLogic';
import { useToast } from './composables/useToast';
import { useAuth } from './composables/useAuth';
import { useGisLayers } from './composables/useGisLayers';

// Toast setup
const toastRef = ref(null);
const { toastRef: globalToastRef } = useToast();
watch(toastRef, (val) => { globalToastRef.value = val; }, { immediate: true });

// UI State
const activeTab = ref('list');
const detailTab = ref('showtimes');
const searchQuery = ref('');
const selectedFilters = ref({
  brands: [],
  districts: []
});
const isDarkMode = ref(true);
const showRadiusDialog = ref(false);
const sortBy = ref('distance');
const selectedCinema = ref(null);
const radiusFilter = ref(null);
const nearestCinema = ref(null);

// Auth state
const showAuthModal = ref(false);
const showUserPanel = ref(false);
useAuth(); // init singleton

// Movies state
const showMoviesPanel = ref(false);
const showMovieModal = ref(false);
const selectedMovie = ref(null);

// Cinema Manager state
const showCinemaManager = ref(false);

// Force stats refresh after admin CRUD changes.
const statsRefreshKey = ref(0);

const handleCinemaDataChanged = async () => {
  await fetchCinemas();
  statsRefreshKey.value += 1;
};
const showAdminManager = ref(false);

// Layers Panel state
const showLayersPanel = ref(false);

// Transport mode for routing
const transportMode = ref('driving');

// Map coordinates display
const mapCoords = reactive({ lat: null, lng: null, zoom: null });

// Use composables
const { cinemas, movies, calculateDistance, loading: isLoadingCinemas, error: cinemaError, fetchCinemas } = useCinemaData();
const { userLocation, isLoadingLocation, getUserLocation } = useGeolocation();
const { 
  isLoadingRoute,
  routeDirections,
  initMap, 
  mapInstance,
  updateMapMarkers, 
  updateUserMarker,
  zoomToCinema, 
  zoomToUserLocation,
  zoomToCoords,
  drawRouteOnMap,
  clearRoute,
  zoomIn,
  zoomOut
} = useMapLogic(isDarkMode);

// Bind map mousemove → update mapCoords
watch(mapInstance, (m) => {
  if (!m) return;
  m.on('pointermove', (e) => {
    const [lng, lat] = toLonLat(e.coordinate);
    mapCoords.lat = lat.toFixed(5);
    mapCoords.lng = lng.toFixed(5);
    mapCoords.zoom = Math.round(m.getView().getZoom() * 10) / 10;
  });
  m.on('moveend', () => {
    const view = m.getView();
    const [lng, lat] = toLonLat(view.getCenter());
    mapCoords.lat = lat.toFixed(5);
    mapCoords.lng = lng.toFixed(5);
    mapCoords.zoom = Math.round(view.getZoom() * 10) / 10;
  });
});

// GIS Layers
const {
  layers: gisLayers,
  selectedRoadTypes,
  isLoadingRoads,
  isLoadingJunctions,
  roadsCount,
  junctionsCount,
  attrPopup,
  contextMenu,
  handleContextMenuAction,
  getLayerFeatures,
  initGisLayers,
  toggleLayer: gisToggleLayer,
  toggleRoadType,
} = useGisLayers();

// Layer Attribute Table state
const attrTable = reactive({
  show: false,
  layerType: 'roads',
  features: [],
});

const handleLayerAction = ({ action, layerKey }) => {
  if (action === 'attribute-table') {
    attrTable.layerType = layerKey;
    // Cinema data lấy từ cinemas.value
    if (layerKey === 'cinema') {
      attrTable.features = cinemas.value.map(c => ({
        id: c.id, name: c.name, brand: c.brand,
        address: c.address, district: c.district, rating: c.rating,
      }));
    } else {
      attrTable.features = getLayerFeatures(layerKey);
    }
    attrTable.show = true;
  }
  if (action === 'zoom-layer') {
    // TODO: zoom to layer extent
  }
};

const activeLayerCount = computed(() =>
  Object.values(gisLayers).filter(Boolean).length
);

const { success: toastSuccess, warning: toastWarning } = useToast();

// Computed filtered cinemas
const filteredCinemas = computed(() => {
  let result = cinemas.value;

  // Filter by search query
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase();
    result = result.filter(cinema => 
      cinema.name.toLowerCase().includes(query) ||
      cinema.address.toLowerCase().includes(query) ||
      cinema.brand.toLowerCase().includes(query)
    );
  }

  // Filter by selected brands
  if (selectedFilters.value.brands.length > 0) {
    result = result.filter(cinema => 
      selectedFilters.value.brands.includes(cinema.brand)
    );
  }

  // Filter by selected districts
  if (selectedFilters.value.districts.length > 0) {
    result = result.filter(cinema => 
      selectedFilters.value.districts.some(district => 
        cinema.address.includes(district)
      )
    );
  }

  // Add distance from user location
  if (userLocation.value) {
    result = result.map(cinema => ({
      ...cinema,
      distance: calculateDistance(
        userLocation.value.lat,
        userLocation.value.lng,
        cinema.coords[1],
        cinema.coords[0]
      )
    }));

    // Filter by radius
    if (radiusFilter.value) {
      result = result.filter(cinema => cinema.distance <= radiusFilter.value);
    }

    // Set nearest cinema
    const sortedByDistance = [...result].sort((a, b) => a.distance - b.distance);
    if (sortedByDistance.length > 0) {
      nearestCinema.value = sortedByDistance[0];
    }
  }

  // Apply sorting
  switch (sortBy.value) {
    case 'distance':
      if (userLocation.value) {
        result.sort((a, b) => a.distance - b.distance);
      }
      break;
    case 'name':
      result.sort((a, b) => a.name.localeCompare(b.name));
      break;
    case 'rating':
      result.sort((a, b) => b.rating - a.rating);
      break;
    case 'brand':
      result.sort((a, b) => a.brand.localeCompare(b.brand));
      break;
  }

  return result;
});

// Methods
const toggleFilter = (type, value) => {
  const filterArray = type === 'brand' ? selectedFilters.value.brands : selectedFilters.value.districts;
  const index = filterArray.indexOf(value);
  
  if (index > -1) {
    filterArray.splice(index, 1);
  } else {
    filterArray.push(value);
  }
};

const clearAllFilters = () => {
  selectedFilters.value.brands = [];
  selectedFilters.value.districts = [];
  radiusFilter.value = null;
  searchQuery.value = '';
};

const selectCinema = (cinema) => {
  selectedCinema.value = cinema;
  zoomToCinema(cinema);
};

const handleGetUserLocation = () => {
  getUserLocation((location) => {
    updateUserMarker(location);
    zoomToUserLocation(location);
    toastSuccess('📍 Đã xác định vị trí của bạn!');
  });
};

const zoomToNearestCinema = () => {
  if (!nearestCinema.value) {
    toastWarning('Vui lòng bật định vị để tìm rạp gần nhất');
    return;
  }
  
  selectCinema(nearestCinema.value);
  handleDrawRoute(nearestCinema.value);
};

const applyCustomRadius = (radius) => {
  radiusFilter.value = radius;
};

const handleDrawRoute = (cinema) => {
  drawRouteOnMap(cinema, userLocation.value, transportMode.value);
};

const handleClearRoute = () => {
  clearRoute();
  routeDirections.value = null;
};

const handleCloseDirections = () => {
  routeDirections.value = null;
};

const handleSelectPlace = ({ lat, lng, name }) => {
  if (!mapInstance.value) return;
  mapInstance.value.getView().animate({
    center: fromLonLat([lng, lat]),
    zoom: 16,
    duration: 800,
  });
};

const handleChangeTransport = (mode) => {
  transportMode.value = mode;
  if (selectedCinema.value && userLocation.value) {
    drawRouteOnMap(selectedCinema.value, userLocation.value, mode);
  }
};

const retryFetch = () => {
  fetchCinemas();
};

// GIS layer handlers
const handleToggleLayer = async (name) => {
  await gisToggleLayer(name);
  // Cinema layer visibility controls map markers
  if (name === 'cinema') {
    updateMapMarkers(
      gisLayers.cinema ? filteredCinemas.value : [],
      userLocation.value,
      selectedCinema.value
    );
  }
};

const handleToggleRoadType = async (fclass) => {
  await toggleRoadType(fclass);
};

// Watch filteredCinemas and update map markers
watch(filteredCinemas, () => {
  updateMapMarkers(filteredCinemas.value, userLocation.value, selectedCinema.value);
}, { deep: true });

// Watch selected cinema to update marker highlight
watch(selectedCinema, () => {
  updateMapMarkers(filteredCinemas.value, userLocation.value, selectedCinema.value);
});

// Initialize map on mount
onMounted(() => {
  initMap((cinema) => {
    selectedCinema.value = cinema;
    activeTab.value = 'list';
    detailTab.value = 'showtimes';
  });
  
  // Init GIS layers after map is ready
  if (mapInstance.value) {
    initGisLayers(mapInstance.value);
  } else {
    // mapInstance được set ngay trong initMap
    const unwatch = watch(mapInstance, (m) => {
      if (m) { initGisLayers(m); unwatch(); }
    }, { immediate: true });
  }
  
  // Initial marker setup
  updateMapMarkers(filteredCinemas.value, userLocation.value, selectedCinema.value);
});
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
# HƯỚNG DẪN TÍCH HỢP FRONTEND VÀO DỰ ÁN CINEMAP
> Liên kết trực tiếp từng yêu cầu trong tài liệu **NỘI DUNG (115')** với code thực tế trong dự án `cinemap-project`.

---

## 📁 Cấu trúc dự án thực tế

```
cinemap-project/
├── frontend/
│   └── src/
│       ├── main.js                    ← Điểm khởi động ứng dụng Vue
│       ├── App.vue                    ← Component gốc – điều phối toàn bộ state
│       ├── style.css                  ← CSS toàn cục (Tailwind base)
│       ├── components/
│       │   ├── AppHeader.vue          ← Thanh tiêu đề + tìm kiếm + định vị
│       │   ├── FiltersSidebar.vue     ← Sidebar lọc rạp + danh sách
│       │   ├── CinemaList.vue         ← Danh sách rạp phim
│       │   ├── CinemaDetailPanel.vue  ← Panel chi tiết rạp + vé
│       │   ├── MapControls.vue        ← Nút zoom + vị trí trên bản đồ
│       │   └── RadiusDialog.vue       ← Dialog nhập bán kính tùy chỉnh
│       └── composables/
│           ├── useMapLogic.js         ← Toàn bộ logic OpenLayers
│           ├── useCinemaData.js       ← Fetch dữ liệu từ Django backend
│           └── useGeolocation.js      ← Geolocation API
└── backend/
    └── api/cinemas/                   ← Django REST API
```

---

---

# PHẦN I – Thực hành cơ bản Frontend (30')

---

## 1.1. Tạo ứng dụng Vue cơ bản – `v-model`, `v-if`, `v-for`, `v-on`

### 🎯 Khái niệm cần nắm

| Directive | Mô tả | Ví dụ trong CineMap |
|-----------|-------|---------------------|
| `v-model` | Ràng buộc 2 chiều | Ô tìm kiếm rạp phim |
| `v-if / v-show` | Hiện/ẩn phần tử | Panel chi tiết rạp |
| `v-for` | Lặp danh sách | Danh sách rạp, giờ chiếu |
| `v-on / @` | Lắng nghe sự kiện | Click chọn rạp, click nút zoom |
| `v-bind / :` | Bind thuộc tính động | Class, style, src ảnh |

---

### 🔍 Xem trong dự án: `v-model` tìm kiếm rạp

**File:** `frontend/src/components/AppHeader.vue`

```vue
<!-- v-model một chiều an toàn hơn: dùng :value + @input -->
<input
  :value="searchQuery"
  @input="$emit('update:searchQuery', $event.target.value)"
  type="text"
  placeholder="Tìm kiếm rạp phim, địa chỉ..."
/>
```

> **Giải thích:** Component con không tự mutate prop. Thay vào đó nó `$emit` để cha cập nhật. Đây là pattern chuẩn của Vue 3.

---

### 🔍 Xem trong dự án: `v-if` hiện Panel chi tiết

**File:** `frontend/src/components/CinemaDetailPanel.vue`

```vue
<!-- Panel chỉ hiện khi có rạp được chọn -->
<aside v-if="selectedCinema" class="fixed right-0 top-16 ...">
  ...
</aside>
```

---

### 🔍 Xem trong dự án: `v-for` danh sách rạp

**File:** `frontend/src/components/CinemaList.vue`

```vue
<!-- Lặp qua danh sách rạp đã lọc -->
<div
  v-for="cinema in filteredCinemas"
  :key="cinema.id"
  @click="$emit('selectCinema', cinema)"
>
  <h3>{{ cinema.name }}</h3>
  <p>{{ cinema.address }}</p>
</div>

<!-- Lặp qua các giờ chiếu -->
<div v-for="(slot, index) in showtimeSlots" :key="index">
  <div>{{ slot.time }}</div>
  <div>{{ slot.price }}</div>
</div>
```

---

### 🔍 Xem trong dự án: `v-bind` class động theo theme

**File:** `frontend/src/App.vue`

```vue
<!-- Bind class khác nhau tùy dark/light mode -->
<div :class="['relative h-screen', isDarkMode ? 'bg-zinc-900' : 'bg-[#f0f6ff]']">
```

---

### ✅ Bài tập tích hợp 1.1

Mở file `FiltersSidebar.vue` và trả lời:
1. `v-for` được dùng ở những chỗ nào? (hint: filter brand, district, radius)
2. `v-if` dùng để ẩn/hiện phần tử nào? (hint: `v-if="userLocation"`, `v-if="hasActiveFilters"`)
3. `v-model` hay `:value + @change` được dùng ở đâu?

---

---

## 1.2. Tạo bản đồ cơ bản với OpenLayers

### 🎯 Khái niệm cần nắm

| Thành phần | Vai trò |
|------------|---------|
| `Map` | Container chính của bản đồ |
| `View` | Điều khiển vùng nhìn (center, zoom, projection) |
| `TileLayer` | Layer nền raster (OSM, CartoDB, …) |
| `VectorLayer` | Layer vector (markers, đường vẽ) |
| `VectorSource` | Nguồn dữ liệu vector chứa các Feature |
| `Feature` | Một đối tượng địa lý cụ thể (điểm, đường, vùng) |

---

### 🔍 Xem trong dự án: Khởi tạo bản đồ

**File:** `frontend/src/composables/useMapLogic.js` — Hàm `initMap()`

```js
import { Map, View } from 'ol';
import { Tile as TileLayer, Vector as VectorLayer } from 'ol/layer';
import { XYZ, Vector as VectorSource } from 'ol/source';
import { fromLonLat } from 'ol/proj';

const initMap = (onMarkerClick) => {
    // 1. Tạo nguồn dữ liệu vector để chứa marker
    vectorSource = new VectorSource();

    // 2. Tạo layer nền (CartoDB dark theme)
    baseLayer = new TileLayer({
        source: new XYZ({
            url: 'https://{a-c}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
        })
    });

    // 3. Khởi tạo Map
    map = new Map({
        target: 'map',           // ID của thẻ div trong HTML
        layers: [
            baseLayer,           // Layer nền
            new VectorLayer({ source: vectorSource }) // Layer marker
        ],
        view: new View({
            center: fromLonLat([105.8342, 21.0278]), // Hà Nội, đổi từ lon/lat → EPSG:3857
            zoom: 13,
        })
    });

    // 4. Xử lý click marker
    map.on('click', (evt) => {
        const feature = map.forEachFeatureAtPixel(evt.pixel, (feat) => feat);
        if (feature && feature.get('data')) {
            onMarkerClick(feature.get('data')); // Trả về data rạp phim
        }
    });
};
```

> **Điểm quan trọng:** `fromLonLat([lon, lat])` chuyển tọa độ WGS84 (EPSG:4326) sang Web Mercator (EPSG:3857) — hệ tọa độ mà OpenLayers dùng mặc định.

---

### 🔍 Xem trong dự án: Thẻ `<div>` chứa bản đồ

**File:** `frontend/src/App.vue`

```vue
<template>
  <div>
    <!-- Div này là target của Map() -->
    <div id="map" class="absolute inset-0 z-0"></div>

    <!-- Các component overlay lên bản đồ -->
    <AppHeader ... />
    <FiltersSidebar ... />
    <CinemaDetailPanel ... />
    <MapControls ... />
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import { useMapLogic } from './composables/useMapLogic.js';

const { initMap, ... } = useMapLogic(isDarkMode);

// Bản đồ phải khởi tạo SAU khi DOM sẵn sàng
onMounted(() => {
    initMap((cinema) => {
        selectedCinema.value = cinema;
    });
});
</script>
```

> **⚠️ Quan trọng:** `initMap()` phải gọi trong `onMounted()` vì OpenLayers cần DOM element `#map` tồn tại trước khi tạo Map.

---

### ✅ Bài tập tích hợp 1.2

Trong `useMapLogic.js`, tìm và giải thích:
1. Tại sao dùng `XYZ` source thay vì `OSM` source?
2. `fromLonLat` làm gì và tại sao cần dùng nó?
3. Sự kiện `pointermove` được xử lý để làm gì?

---

---

## 1.3. Nhúng OpenLayers vào Vue – Lifecycle `onMounted()`

### 🎯 Khái niệm cần nắm

```
Vue lifecycle:        setup() → onMounted() → [reactive updates] → onUnmounted()
OpenLayers cần:                  ↑ Chỉ khởi tạo được ở đây (DOM đã sẵn)
```

---

### 🔍 Xem trong dự án: Pattern thực tế

Dự án CineMap dùng **Composable pattern** – tách logic OpenLayers ra file riêng:

```
App.vue (Vue component)
    └── useMapLogic.js (OpenLayers logic)
    └── useCinemaData.js (Data fetching)
    └── useGeolocation.js (Browser Geolocation API)
```

**File:** `frontend/src/App.vue` (tóm tắt)

```vue
<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useMapLogic }     from './composables/useMapLogic.js';
import { useCinemaData }   from './composables/useCinemaData.js';
import { useGeolocation }  from './composables/useGeolocation.js';

// ─── State ───────────────────────────────────────────────
const isDarkMode     = ref(true);
const selectedCinema = ref(null);
const activeTab      = ref('filters');

// ─── Composables ─────────────────────────────────────────
const { cinemas, calculateDistance, showtimeSlots } = useCinemaData();
const { userLocation, isLoadingLocation, getUserLocation } = useGeolocation();
const { initMap, updateMapMarkers, zoomToCinema, drawRouteOnMap } = useMapLogic(isDarkMode);

// ─── Khởi tạo sau khi DOM sẵn sàng ──────────────────────
onMounted(() => {
    initMap((cinema) => {
        selectedCinema.value = cinema;
    });
});

// ─── Reactive: cập nhật markers khi dữ liệu thay đổi ────
watch([filteredCinemas, userLocation], ([newCinemas, newLocation]) => {
    updateMapMarkers(newCinemas, newLocation);
}, { immediate: false });
</script>
```

---

---

# PHẦN II – Tích hợp Vue với OpenLayers (40')

---

## 2.1. Bật/Tắt Layer – Vue quản lý state, OpenLayers phản hồi

### 🔍 Xem trong dự án: Đổi layer nền theo dark/light mode

**File:** `frontend/src/composables/useMapLogic.js`

```js
import { watch } from 'vue';

// Khi isDarkMode thay đổi → đổi tile URL
watch(isDarkMode, (isDark) => {
    if (!map || !baseLayer) return;

    const newSource = new XYZ({
        url: isDark
            // Dark mode: CartoDB dark theme
            ? 'https://{a-c}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
            // Light mode: OpenStreetMap tiêu chuẩn
            : 'https://{a-c}.tile.openstreetmap.org/{z}/{x}/{y}.png'
    });

    baseLayer.setSource(newSource); // Thay source mà không tạo lại Map
});
```

**File:** `frontend/src/components/AppHeader.vue` – Nút toggle

```vue
<button @click="$emit('update:isDarkMode', !isDarkMode)">
    <svg v-if="isDarkMode"><!-- icon mặt trời --></svg>
    <svg v-else><!-- icon mặt trăng --></svg>
</button>
```

> **Pattern:** Vue cập nhật `isDarkMode` ref → `watch` trong composable phản ứng → OpenLayers đổi source → bản đồ tự re-render.

---

### ✅ Bài tập: Thêm layer toggle mới

Trong `useMapLogic.js`, hãy thêm một `ref` tên `showLabels` và một layer `TileLayer` chỉ hiển thị nhãn địa danh (CartoDB labels-only). Khi `showLabels` = `true` thì layer hiện, khi `false` thì ẩn bằng `layer.setVisible()`.

---

## 2.2. Hiển thị Markers với Style tùy chỉnh

### 🔍 Xem trong dự án: Tạo marker SVG theo brand

**File:** `frontend/src/composables/useMapLogic.js`

```js
import { Feature } from 'ol';
import { Point } from 'ol/geom';
import { Style, Icon } from 'ol/style';
import { fromLonLat } from 'ol/proj';

// Màu marker theo thương hiệu rạp
const brandColors = {
    'CGV':    '#dc2626',  // đỏ
    'Lotte':  '#ec4899',  // hồng
    'BHD':    '#16a34a',  // xanh lá
    'Galaxy': '#a855f7',  // tím
    'Beta':   '#3b82f6',  // xanh
};

// Tạo SVG marker dạng giọt nước
const createMarkerSVG = (color) => {
    const svg = `
      <svg width="32" height="42" viewBox="0 0 32 42" xmlns="http://www.w3.org/2000/svg">
        <path d="M16 0C7.163 0 0 7.163 0 16c0 12 16 26 16 26s16-14 16-26C32 7.163 24.837 0 16 0z" 
              fill="${color}" stroke="#000" stroke-width="1" opacity="0.9"/>
        <circle cx="16" cy="15" r="6" fill="white"/>
      </svg>`;
    // Encode thành data URL để dùng làm Icon src
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
};

// Thêm markers lên bản đồ
const updateMapMarkers = (cinemas, userLocation) => {
    vectorSource.clear(); // Xóa markers cũ

    cinemas.forEach(cinema => {
        const feature = new Feature({
            geometry: new Point(fromLonLat(cinema.coords)), // [lon, lat]
            data: cinema // Lưu dữ liệu vào feature để dùng khi click
        });

        feature.setStyle(new Style({
            image: new Icon({
                anchor: [0.5, 1], // Điểm neo: giữa dưới cùng (đầu mũi nhọn)
                scale: 1,
                src: createMarkerSVG(brandColors[cinema.brand] || '#f97316'),
            })
        }));

        vectorSource.addFeature(feature);
    });
};
```

---

## 2.3. Click lấy thông tin Feature

### 🔍 Xem trong dự án

```js
// Trong initMap():
map.on('click', (evt) => {
    // Tìm feature tại vị trí click
    const feature = map.forEachFeatureAtPixel(evt.pixel, (feat) => feat);

    if (feature && feature.get('data')) {
        // Lấy data rạp phim đã lưu trong feature
        const cinemaData = feature.get('data');
        onMarkerClick(cinemaData); // Callback → App.vue cập nhật selectedCinema
    }
});

// Đổi cursor khi hover qua marker
map.on('pointermove', (evt) => {
    const hit = map.hasFeatureAtPixel(evt.pixel);
    map.getTargetElement().style.cursor = hit ? 'pointer' : '';
});
```

**App.vue** nhận callback và cập nhật state:

```js
initMap((cinema) => {
    selectedCinema.value = cinema;   // → Vue reactive → CinemaDetailPanel hiện
    activeTab.value = 'list';        // → Chuyển sang tab danh sách
});
```

---

## 2.4. Hiển thị dữ liệu từ Django Backend (WFS tương đương)

### 🔍 Xem trong dự án: Fetch API thay cho WFS

**File:** `frontend/src/composables/useCinemaData.js`

```js
import { ref } from 'vue';

export function useCinemaData() {
    const cinemas = ref([]);
    const loading = ref(false);
    const error   = ref(null);

    const fetchCinemas = async () => {
        loading.value = true;
        try {
            // Gọi Django REST API (tương đương WFS GetFeature)
            const response = await fetch('http://localhost:8001/api/cinemas/');
            if (!response.ok) throw new Error('Fetch failed');
            cinemas.value = await response.json();
        } catch (err) {
            error.value = err.message;
            cinemas.value = [];
        } finally {
            loading.value = false;
        }
    };

    fetchCinemas(); // Gọi ngay khi composable được khởi tạo

    return { cinemas, loading, error, fetchCinemas };
}
```

> **So sánh với WFS:** Dự án dùng Django REST Framework thay cho GeoServer WFS, nhưng concept giống nhau: client gọi HTTP GET → server trả về JSON/GeoJSON chứa dữ liệu địa lý.

---

---

# PHẦN III – Thực hành nâng cao (45')

---

## 3.1. Geolocation – Xác định vị trí người dùng

### 🔍 Xem trong dự án

**File:** `frontend/src/composables/useGeolocation.js`

```js
import { ref } from 'vue';

export function useGeolocation() {
    const userLocation      = ref(null); // { lat, lng }
    const isLoadingLocation = ref(false);

    const getUserLocation = (onSuccess) => {
        if (!('geolocation' in navigator)) {
            alert('Trình duyệt không hỗ trợ Geolocation');
            return;
        }

        isLoadingLocation.value = true;
        navigator.geolocation.getCurrentPosition(
            (position) => {
                userLocation.value = {
                    lat: position.coords.latitude,
                    lng: position.coords.longitude
                };
                isLoadingLocation.value = false;
                if (onSuccess) onSuccess(userLocation.value);
            },
            (error) => {
                alert('Không thể lấy vị trí. Vui lòng cho phép truy cập vị trí.');
                isLoadingLocation.value = false;
            }
        );
    };

    return { userLocation, isLoadingLocation, getUserLocation };
}
```

**Sau khi lấy được vị trí**, `App.vue` cập nhật marker và zoom:

```js
// App.vue
const handleGetUserLocation = () => {
    getUserLocation((location) => {
        updateUserMarker(location);      // Hiện chấm xanh trên bản đồ
        zoomToUserLocation(location);    // Zoom tới vị trí người dùng
        updateMapMarkers(filteredCinemas.value, location); // Cập nhật lại markers
    });
};
```

---

## 3.2. Tính toán khoảng cách – Công thức Haversine

### 🔍 Xem trong dự án

**File:** `frontend/src/composables/useCinemaData.js`

```js
// Haversine formula – tính khoảng cách giữa 2 điểm trên cầu
const calculateDistance = (lat1, lon1, lat2, lon2) => {
    const R = 6371; // Bán kính Trái Đất (km)
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a =
        Math.sin(dLat / 2) * Math.sin(dLat / 2) +
        Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
        Math.sin(dLon / 2) * Math.sin(dLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c; // km
};
```

**Dùng trong App.vue để tính & lọc rạp theo bán kính:**

```js
// Computed: filteredCinemas tự tính lại khi state thay đổi
const filteredCinemas = computed(() => {
    let result = cinemas.value.map(cinema => {
        if (userLocation.value) {
            cinema.distance = calculateDistance(
                userLocation.value.lat, userLocation.value.lng,
                cinema.coords[1], cinema.coords[0] // [lon, lat] → lat, lon
            );
        }
        return cinema;
    });

    // Lọc theo bán kính
    if (radiusFilter.value !== null && userLocation.value) {
        result = result.filter(c => c.distance <= radiusFilter.value);
    }

    // Lọc theo brand
    if (selectedFilters.value.brands.length > 0) {
        result = result.filter(c => selectedFilters.value.brands.includes(c.brand));
    }

    return result;
});
```

---

## 3.3. Chỉ đường – Tích hợp OSRM Routing API

### 🔍 Xem trong dự án

**File:** `frontend/src/composables/useMapLogic.js` — Hàm `drawRouteOnMap()`

```js
import * as ol from 'ol';

const drawRouteOnMap = async (cinema, userLocation) => {
    isLoadingRoute.value = true;
    clearRoute(); // Xóa đường cũ

    const start = `${userLocation.lng},${userLocation.lat}`;
    const end   = `${cinema.coords[0]},${cinema.coords[1]}`;

    try {
        // Gọi OSRM public API
        const res = await fetch(
            `https://router.project-osrm.org/route/v1/driving/${start};${end}?overview=full&geometries=geojson`
        );
        const data = await res.json();

        if (data.routes?.length > 0) {
            const coordinates = data.routes[0].geometry.coordinates;

            // Chuyển tọa độ GeoJSON → OpenLayers format
            const routeCoords = coordinates.map(coord => fromLonLat(coord));

            // Tạo feature đường vẽ
            const routeFeature = new Feature({
                geometry: new ol.geom.LineString(routeCoords),
                type: 'route'
            });

            routeFeature.setStyle(new Style({
                stroke: new ol.style.Stroke({
                    color: '#3b82f6', // Màu xanh
                    width: 4
                })
            }));

            vectorSource.addFeature(routeFeature);
            routeLayer.value = routeFeature;

            // Zoom vừa khít toàn bộ tuyến đường
            const extent = routeFeature.getGeometry().getExtent();
            map.getView().fit(extent, { padding: [60, 60, 60, 60], duration: 1000 });
        }
    } catch (err) {
        alert('Không thể tính toán đường đi. Vui lòng thử lại.');
    } finally {
        isLoadingRoute.value = false;
    }
};
```

---

## 3.4. Zoom Controls tùy chỉnh

### 🔍 Xem trong dự án

**File:** `frontend/src/composables/useMapLogic.js`

```js
const zoomIn = () => {
    if (!map) return;
    const view = map.getView();
    view.animate({ zoom: view.getZoom() + 1, duration: 250 });
};

const zoomOut = () => {
    if (!map) return;
    const view = map.getView();
    view.animate({ zoom: view.getZoom() - 1, duration: 250 });
};

const zoomToCinema = (cinema) => {
    map.getView().animate({
        center: fromLonLat(cinema.coords),
        zoom: 15,
        duration: 800  // ms – animation mượt
    });
};
```

**File:** `frontend/src/components/MapControls.vue` – UI nút

```vue
<button @click="$emit('zoomIn')" title="Phóng to">
    <svg><!-- icon + --></svg>
</button>
<button @click="$emit('zoomOut')" title="Thu nhỏ">
    <svg><!-- icon - --></svg>
</button>
```

---

## 3.5. Quản lý State với `computed` + `watch`

### 🔍 Xem trong dự án – Pattern trung tâm của Vue

**File:** `frontend/src/App.vue`

```js
// computed: tự động tính lại khi phụ thuộc thay đổi
const filteredCinemas = computed(() => { /* ... */ });

const nearestCinema = computed(() => {
    if (!userLocation.value || filteredCinemas.value.length === 0) return null;
    return filteredCinemas.value.reduce((nearest, cinema) =>
        (cinema.distance < nearest.distance ? cinema : nearest)
    );
});

// watch: phản ứng với thay đổi để gọi side-effect
watch(
    [filteredCinemas, userLocation],
    ([newCinemas, newLoc]) => {
        updateMapMarkers(newCinemas, newLoc); // Cập nhật markers trên bản đồ
    }
);

watch(selectedCinema, (cinema) => {
    if (cinema) zoomToCinema(cinema); // Zoom khi chọn rạp
});
```

---

---

# TỔNG HỢP – Kiến trúc dữ liệu CineMap

```
[Django Backend]  →  REST API  →  [useCinemaData.js]
                                       ↓ cinemas[]
[Browser GPS]     →  Geolocation API  →  [useGeolocation.js]
                                       ↓ userLocation
                     [App.vue – computed/watch]
                           ↓ filteredCinemas
                     [useMapLogic.js]
                           ↓
                  [OpenLayers VectorSource]
                           ↓
                    [Bản đồ hiển thị]
```

| Vue Concept | Dùng ở đâu trong CineMap |
|-------------|--------------------------|
| `ref()` | `isDarkMode`, `selectedCinema`, `userLocation`, `radiusFilter` |
| `computed()` | `filteredCinemas`, `nearestCinema`, `hasActiveFilters` |
| `watch()` | Cập nhật markers bản đồ, zoom khi chọn rạp, đổi tile layer |
| `onMounted()` | Khởi tạo OpenLayers Map |
| `v-model` | Search input, radius input |
| `v-if / v-show` | Panel chi tiết, tab filters/list, empty state |
| `v-for` | Danh sách rạp, filter brands/districts, giờ chiếu |
| `$emit` | Giao tiếp component con → cha |
| Composables | Tách logic theo chức năng: map, data, geolocation |

---

# TÀI LIỆU THAM KHẢO CHO DỰ ÁN

| Tài liệu | URL |
|----------|-----|
| Vue 3 Composition API | https://vuejs.org/guide/extras/composition-api-faq |
| OpenLayers Examples | https://openlayers.org/en/latest/examples/ |
| OpenLayers API Docs | https://openlayers.org/en/latest/apidoc/ |
| OSRM Routing API | https://project-osrm.org/ |
| Haversine Formula | https://en.wikipedia.org/wiki/Haversine_formula |
| Django REST Framework | https://www.django-rest-framework.org/ |

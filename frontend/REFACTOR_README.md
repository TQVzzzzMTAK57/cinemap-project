# Cấu trúc dự án CineMap - Đã được tái cấu trúc

## Tổng quan
File `App.vue` ban đầu (1121 dòng) đã được chia thành các component và composable nhỏ hơn để dễ quản lý và bảo trì.

## Cấu trúc thư mục

```
frontend/src/
├── App.vue                          # File chính (đã được refactor, ~250 dòng)
├── components/                      # Các component UI
│   ├── AppHeader.vue               # Header với logo, search, theme toggle
│   ├── FiltersSidebar.vue          # Sidebar với filters và tabs
│   ├── CinemaList.vue              # Danh sách rạp phim
│   ├── CinemaDetailPanel.vue       # Panel chi tiết rạp bên phải
│   ├── RadiusDialog.vue            # Dialog nhập bán kính tùy chỉnh
│   └── MapControls.vue             # Các nút điều khiển bản đồ
└── composables/                     # Logic tái sử dụng
    ├── useCinemaData.js            # Quản lý dữ liệu rạp
    ├── useGeolocation.js           # Logic định vị người dùng
    └── useMapLogic.js              # Logic bản đồ OpenLayers
```

## Chi tiết các file

### Components

#### 1. **AppHeader.vue**
- **Chức năng**: Header bar của ứng dụng
- **Bao gồm**:
  - Logo và tên ứng dụng
  - Thanh tìm kiếm
  - Nút "Vị trí của tôi"
  - Toggle Dark/Light mode
  - Nút đăng nhập
- **Props**: `searchQuery`, `isDarkMode`, `isLoadingLocation`, `userLocation`
- **Events**: `update:searchQuery`, `update:isDarkMode`, `getUserLocation`

#### 2. **FiltersSidebar.vue**
- **Chức năng**: Sidebar chứa bộ lọc và danh sách rạp
- **Bao gồm**:
  - Tab switcher (Bộ lọc / Danh sách)
  - Statistics cards
  - Bộ lọc theo thương hiệu
  - Bộ lọc theo quận/huyện
  - Bộ lọc theo bán kính (khi có vị trí)
  - Component CinemaList
- **Props**: `activeTab`, `filteredCinemas`, `selectedCinema`, `nearestCinema`, `selectedFilters`, `radiusFilter`, `userLocation`, `isDarkMode`, `sortBy`, `searchQuery`
- **Events**: `update:activeTab`, `toggleFilter`, `clearAllFilters`, `update:radiusFilter`, `showRadiusDialog`, `update:sortBy`, `selectCinema`, `zoomToNearestCinema`

#### 3. **CinemaList.vue**
- **Chức năng**: Hiển thị danh sách rạp phim
- **Bao gồm**:
  - Dropdown sắp xếp
  - Nút "Gần nhất"
  - Danh sách các rạp với thông tin chi tiết
  - Empty state khi không có kết quả
- **Props**: `filteredCinemas`, `selectedCinema`, `nearestCinema`, `userLocation`, `isDarkMode`, `sortBy`
- **Events**: `update:sortBy`, `selectCinema`, `zoomToNearestCinema`, `clearAllFilters`

#### 4. **CinemaDetailPanel.vue**
- **Chức năng**: Panel chi tiết rạp phim bên phải
- **Bao gồm**:
  - Banner ảnh rạp
  - Thông tin rạp (tên, địa chỉ, rating)
  - Tab "Lịch chiếu" và "Đang chiếu"
  - Lưới giờ chiếu
  - Thống kê (số phòng, khoảng cách)
  - Nút "Chỉ đường" và "Đặt vé"
- **Props**: `selectedCinema`, `detailTab`, `showtimeSlots`, `isLoadingRoute`, `isDarkMode`
- **Events**: `close`, `update:detailTab`, `drawRoute`

#### 5. **RadiusDialog.vue**
- **Chức năng**: Dialog nhập bán kính tùy chỉnh
- **Bao gồm**:
  - Input số cho bán kính
  - Nút "Áp dụng" và "Hủy"
  - Validation
- **Props**: `showDialog`, `isDarkMode`
- **Events**: `close`, `apply`

#### 6. **MapControls.vue**
- **Chức năng**: Các nút điều khiển bản đồ
- **Bao gồm**:
  - Nút "Vị trí của tôi"
  - Nút Zoom In
  - Nút Zoom Out
- **Props**: `selectedCinema`, `userLocation`, `isDarkMode`
- **Events**: `getUserLocation`, `zoomIn`, `zoomOut`

### Composables

#### 1. **useCinemaData.js**
- **Chức năng**: Quản lý dữ liệu rạp phim
- **Exports**:
  - `cinemas`: Danh sách tất cả rạp phim
  - `showtimeSlots`: Các khung giờ chiếu
  - `calculateDistance()`: Hàm tính khoảng cách (Haversine formula)

#### 2. **useGeolocation.js**
- **Chức năng**: Xử lý định vị người dùng
- **Exports**:
  - `userLocation`: Vị trí hiện tại của người dùng
  - `isLoadingLocation`: Trạng thái đang tải vị trí
  - `getUserLocation()`: Hàm lấy vị trí người dùng

#### 3. **useMapLogic.js**
- **Chức năng**: Quản lý logic bản đồ OpenLayers
- **Exports**:
  - `map`: Instance của OpenLayers Map
  - `vectorSource`: Source cho markers
  - `userMarker`: Marker vị trí người dùng
  - `routeLayer`: Layer cho đường đi
  - `isLoadingRoute`: Trạng thái đang tải route
  - `initMap()`: Khởi tạo bản đồ
  - `updateMapMarkers()`: Cập nhật markers trên bản đồ
  - `updateUserMarker()`: Cập nhật marker người dùng
  - `zoomToCinema()`: Zoom đến rạp
  - `zoomToUserLocation()`: Zoom đến vị trí người dùng
  - `drawRouteOnMap()`: Vẽ đường đi trên bản đồ (OSRM)
  - `clearRoute()`: Xóa đường đi
  - `zoomIn()`, `zoomOut()`: Điều khiển zoom

## Lợi ích của cấu trúc mới

### 1. **Dễ bảo trì**
- Mỗi component có trách nhiệm rõ ràng
- Code dễ đọc và dễ hiểu hơn
- Dễ dàng tìm và sửa lỗi

### 2. **Tái sử dụng**
- Các component có thể được sử dụng lại
- Composables có thể được chia sẻ giữa các component

### 3. **Kiểm thử**
- Dễ dàng viết unit test cho từng component
- Dễ dàng mock composables

### 4. **Hiệu suất**
- Component nhỏ hơn render nhanh hơn
- Dễ dàng optimize từng phần

### 5. **Mở rộng**
- Dễ dàng thêm tính năng mới
- Không ảnh hưởng đến code hiện tại

## Cách sử dụng

### Chạy ứng dụng
```bash
npm run dev
```

### Thêm rạp mới
Chỉnh sửa file `composables/useCinemaData.js` và thêm vào mảng `cinemas`.

### Thêm tính năng mới
1. Tạo component mới trong `components/`
2. Hoặc tạo composable mới trong `composables/`
3. Import và sử dụng trong `App.vue`

## Migration từ code cũ

Tất cả chức năng từ file `App.vue` cũ (1121 dòng) đã được giữ nguyên:
- ✅ Header với search và theme toggle
- ✅ Sidebar với filters và danh sách rạp
- ✅ Bản đồ OpenLayers với markers
- ✅ Panel chi tiết rạp
- ✅ Geolocation và "Vị trí của tôi"
- ✅ Bộ lọc theo thương hiệu, quận, bán kính
- ✅ Sắp xếp theo khoảng cách, tên, rating, thương hiệu
- ✅ Tìm rạp gần nhất
- ✅ Vẽ đường đi (OSRM routing)
- ✅ Dark/Light mode
- ✅ Responsive design

## Lưu ý
- File `App.vue` cũ vẫn được giữ lại (có thể backup nếu cần)
- Tất cả dependencies vẫn giữ nguyên (OpenLayers, Vue 3)
- Không có breaking changes về UI/UX

# Hướng dẫn nhanh - CineMap Refactored

## ✅ Hoàn thành

File `App.vue` đã được chia thành **10 files** nhỏ hơn:

### 📁 Components (6 files)
1. **AppHeader.vue** - Header với search và theme toggle
2. **FiltersSidebar.vue** - Sidebar với filters
3. **CinemaList.vue** - Danh sách rạp phim
4. **CinemaDetailPanel.vue** - Panel chi tiết rạp
5. **RadiusDialog.vue** - Dialog nhập bán kính
6. **MapControls.vue** - Điều khiển bản đồ

### 🔧 Composables (3 files)
1. **useCinemaData.js** - Quản lý dữ liệu rạp
2. **useGeolocation.js** - Định vị người dùng
3. **useMapLogic.js** - Logic bản đồ OpenLayers

### 🎯 App.vue (1 file)
- File chính điều phối các components

## 🚀 Chạy ứng dụng

```bash
cd frontend
npm run dev
```

Mở trình duyệt: http://localhost:5173/

## 📊 Kết quả

| Trước | Sau |
|-------|-----|
| 1 file (1121 dòng) | 10 files (~146 dòng/file) |
| Khó bảo trì | Dễ bảo trì |
| Không tái sử dụng | Có thể tái sử dụng |

## 📖 Tài liệu

- **REFACTOR_README.md** - Hướng dẫn chi tiết cấu trúc mới
- **REFACTOR_COMPARISON.md** - So sánh trước/sau refactor

## ✨ Tính năng giữ nguyên

- ✅ Header với search
- ✅ Dark/Light mode
- ✅ Bộ lọc (thương hiệu, quận, bán kính)
- ✅ Danh sách rạp
- ✅ Bản đồ OpenLayers
- ✅ Định vị người dùng
- ✅ Tìm rạp gần nhất
- ✅ Vẽ đường đi (OSRM)
- ✅ Chi tiết rạp
- ✅ Lịch chiếu

## 🎨 Cấu trúc thư mục

```
frontend/src/
├── App.vue                     ← File chính (250 dòng)
├── components/                 ← UI Components
│   ├── AppHeader.vue
│   ├── FiltersSidebar.vue
│   ├── CinemaList.vue
│   ├── CinemaDetailPanel.vue
│   ├── RadiusDialog.vue
│   └── MapControls.vue
└── composables/                ← Logic tái sử dụng
    ├── useCinemaData.js
    ├── useGeolocation.js
    └── useMapLogic.js
```

## 🔍 Tìm code

### Muốn sửa Header?
→ `components/AppHeader.vue`

### Muốn sửa Filters?
→ `components/FiltersSidebar.vue`

### Muốn sửa danh sách rạp?
→ `components/CinemaList.vue`

### Muốn sửa bản đồ?
→ `composables/useMapLogic.js`

### Muốn thêm rạp mới?
→ `composables/useCinemaData.js`

## 💡 Tips

1. **Thêm component mới**: Tạo file trong `components/`
2. **Thêm logic mới**: Tạo file trong `composables/`
3. **Sửa styling**: Mỗi component có `<style scoped>`
4. **Debug**: Dễ dàng tìm lỗi vì code đã được chia nhỏ

## 🐛 Troubleshooting

### Lỗi import?
Kiểm tra đường dẫn import trong `App.vue`

### Component không hiển thị?
Kiểm tra props và events trong component

### Bản đồ không load?
Kiểm tra `composables/useMapLogic.js`

## 📞 Hỗ trợ

Nếu có vấn đề, kiểm tra:
1. Console browser (F12)
2. Terminal (npm run dev)
3. File REFACTOR_README.md

---

**Chúc mừng! Bạn đã có cấu trúc code sạch và dễ bảo trì! 🎉**

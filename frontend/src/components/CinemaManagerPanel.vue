<template>
  <Transition name="slide-up">
    <div v-if="show" class="fixed inset-0 z-[90] flex flex-col" @keydown.esc="$emit('close')">
      <!-- Backdrop -->
      <div class="absolute inset-0 bg-black/60 backdrop-blur-sm" @click="$emit('close')"></div>

      <!-- Panel -->
      <div :class="['relative mx-auto w-full max-w-7xl h-[96vh] mt-[2vh] rounded-2xl border shadow-2xl flex flex-col overflow-hidden',
                    isDarkMode ? 'bg-zinc-950 border-white/10' : 'bg-gray-50 border-blue-100']">

        <!-- Top accent bar -->
        <div class="h-1 bg-gradient-to-r from-blue-600 via-purple-500 to-pink-500 flex-shrink-0"></div>

        <!-- Header -->
        <div :class="['flex items-center gap-4 px-6 py-4 border-b flex-shrink-0',
                      isDarkMode ? 'border-white/10 bg-zinc-900/50' : 'border-blue-100 bg-white']">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 flex items-center justify-center">
              <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/>
              </svg>
            </div>
            <div>
              <h2 :class="['text-lg font-black', isDarkMode ? 'text-white' : 'text-gray-900']">Quản lý Rạp Chiếu Phim</h2>
              <p :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-500']">
                Thêm · Sửa · Xóa · Quản lý phòng chiếu
              </p>
            </div>
          </div>

          <!-- Stats summary -->
          <div class="flex items-center gap-3 ml-4">
            <div v-for="s in headerStats" :key="s.label"
                 :class="['px-3 py-1.5 rounded-lg border text-center',
                          isDarkMode ? 'bg-white/5 border-white/10' : 'bg-blue-50 border-blue-100']">
              <div :class="['text-lg font-black', s.color]">{{ s.value }}</div>
              <div :class="['text-[9px]', isDarkMode ? 'text-gray-500' : 'text-gray-500']">{{ s.label }}</div>
            </div>
          </div>

          <div class="ml-auto flex items-center gap-2">
            <!-- Add button -->
            <button @click="openAddForm"
                    class="flex items-center gap-2 px-4 py-2 rounded-xl font-bold text-sm text-white bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 shadow-lg shadow-blue-500/30 transition-all">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
              </svg>
              Thêm rạp mới
            </button>
            <button @click="$emit('close')"
                    :class="['p-2.5 rounded-xl transition-all border',
                             isDarkMode ? 'border-white/10 hover:bg-white/10 text-gray-400' : 'border-gray-200 hover:bg-gray-100 text-gray-500']">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
              </svg>
            </button>
          </div>
        </div>

        <!-- Toolbar -->
        <div :class="['flex items-center gap-3 px-6 py-3 border-b flex-shrink-0',
                      isDarkMode ? 'border-white/10 bg-zinc-900/30' : 'border-blue-50 bg-white/70']">
          <!-- Search -->
          <div class="relative flex-1 max-w-sm">
            <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
            <input v-model="searchQuery" @input="debouncedLoad"
                   type="text" placeholder="Tìm tên, địa chỉ, quận..."
                   :class="['w-full pl-9 pr-3 py-2 rounded-xl border text-sm focus:outline-none focus:ring-2',
                            isDarkMode ? 'bg-white/5 border-white/10 text-white placeholder-gray-500 focus:ring-blue-500/30' : 'bg-white border-gray-200 text-gray-900 placeholder-gray-400 focus:ring-blue-400/40']"/>
          </div>

          <!-- Brand filter -->
          <select v-model="filterBrand" @change="loadCinemas"
                  :style="selectThemeStyle"
                  :class="['px-3 py-2 rounded-xl border text-sm focus:outline-none focus:ring-2',
                           isDarkMode ? 'bg-white/5 border-white/10 text-white focus:ring-blue-500/30' : 'bg-white border-gray-200 text-gray-900 focus:ring-blue-400/40']">
            <option value="" :class="selectOptionClass">Tất cả cụm</option>
            <option v-for="b in brands" :key="b.id" :value="b.id" :class="selectOptionClass">{{ b.name }}</option>
          </select>

          <!-- Active filter -->
          <select v-model="filterActive" @change="loadCinemas"
                  :style="selectThemeStyle"
                  :class="['px-3 py-2 rounded-xl border text-sm focus:outline-none',
                           isDarkMode ? 'bg-white/5 border-white/10 text-white' : 'bg-white border-gray-200 text-gray-900']">
            <option value="" :class="selectOptionClass">Tất cả trạng thái</option>
            <option value="1" :class="selectOptionClass">Đang hoạt động</option>
            <option value="0" :class="selectOptionClass">Đã tắt</option>
          </select>

          <!-- Refresh -->
          <button @click="loadCinemas" :class="['p-2 rounded-xl border transition-all',
                   isDarkMode ? 'border-white/10 hover:bg-white/10 text-gray-400' : 'border-gray-200 hover:bg-gray-100 text-gray-500']">
            <svg :class="['w-4 h-4', isLoading ? 'animate-spin' : '']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
            </svg>
          </button>

          <span :class="['text-xs ml-auto', isDarkMode ? 'text-gray-400' : 'text-gray-500']">
            {{ cinemas.length }} rạp
          </span>
        </div>

        <!-- Main content: Table + Form -->
        <div class="flex-1 flex overflow-hidden">

          <!-- Cinema Table -->
          <div :class="['overflow-y-auto custom-scrollbar', showForm ? 'w-[60%]' : 'w-full']">
            <!-- Loading -->
            <div v-if="isLoading" class="p-8 text-center">
              <div class="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
              <p :class="['text-sm', isDarkMode ? 'text-gray-400' : 'text-gray-500']">Đang tải dữ liệu...</p>
            </div>

            <!-- Table -->
            <table v-else class="w-full text-sm">
              <thead>
                <tr :class="['text-xs uppercase tracking-wider sticky top-0 z-10',
                             isDarkMode ? 'bg-zinc-900 text-gray-400 border-b border-white/10' : 'bg-gray-100 text-gray-500 border-b border-gray-200']">
                  <th class="px-4 py-3 text-left w-8">#</th>
                  <th class="px-4 py-3 text-left">Rạp</th>
                  <th class="px-4 py-3 text-left">Cụm</th>
                  <th class="px-4 py-3 text-left hidden lg:table-cell">Quận</th>
                  <th class="px-4 py-3 text-center">Phòng</th>
                  <th class="px-4 py-3 text-center">Rating</th>
                  <th class="px-4 py-3 text-center">Trạng thái</th>
                  <th class="px-4 py-3 text-center">Thao tác</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(cinema, idx) in cinemas" :key="cinema.id"
                    :class="['border-b transition-all',
                             selectedId === cinema.id ? (isDarkMode ? 'bg-blue-600/10 border-blue-500/20' : 'bg-blue-50 border-blue-200') : (isDarkMode ? 'border-white/5 hover:bg-white/3' : 'border-gray-100 hover:bg-gray-50')]">
                  <td :class="['px-4 py-3 text-xs', isDarkMode ? 'text-gray-600' : 'text-gray-400']">{{ idx + 1 }}</td>
                  <td class="px-4 py-3">
                    <div class="flex items-center gap-3">
                      <img v-if="cinema.image" :src="cinema.image" class="w-10 h-8 rounded-lg object-cover flex-shrink-0"
                           @error="$event.target.style.display='none'" />
                      <div class="w-10 h-8 rounded-lg flex-shrink-0 flex items-center justify-center text-xs font-black text-white"
                           v-else :style="{ background: cinema.brand?.hex_color || '#4b5563' }">
                        {{ cinema.brand?.name?.charAt(0) }}
                      </div>
                      <div>
                        <p :class="['font-semibold line-clamp-1', isDarkMode ? 'text-white' : 'text-gray-900']">{{ cinema.name }}</p>
                        <p :class="['text-[10px] line-clamp-1', isDarkMode ? 'text-gray-500' : 'text-gray-400']">{{ cinema.address }}</p>
                      </div>
                    </div>
                  </td>
                  <td class="px-4 py-3">
                    <span :class="['text-xs font-bold px-2 py-1 rounded-lg text-white',
                                   getBrandBg(cinema.brand?.name)]">
                      {{ cinema.brand?.name }}
                    </span>
                  </td>
                  <td class="px-4 py-3 hidden lg:table-cell">
                    <span :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-600']">{{ cinema.district || '—' }}</span>
                  </td>
                  <td class="px-4 py-3 text-center">
                    <span :class="['text-sm font-bold', isDarkMode ? 'text-blue-400' : 'text-blue-600']">
                      {{ cinema.room_count || cinema.rooms?.length || 0 }}
                    </span>
                  </td>
                  <td class="px-4 py-3 text-center">
                    <span class="text-sm font-bold text-yellow-400">⭐ {{ cinema.rating }}</span>
                  </td>
                  <td class="px-4 py-3 text-center">
                    <button @click="toggleActive(cinema)"
                            :class="['text-[10px] font-black px-2 py-1 rounded-full transition-all',
                                     cinema.is_active
                                       ? 'bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500/30'
                                       : 'bg-red-500/20 text-red-400 hover:bg-red-500/30']">
                      {{ cinema.is_active ? '● Hoạt động' : '○ Tắt' }}
                    </button>
                  </td>
                  <td class="px-4 py-3">
                    <div class="flex items-center justify-center gap-1">
                      <button @click="openEditForm(cinema)" title="Sửa"
                              :class="['p-1.5 rounded-lg transition-all',
                                       isDarkMode ? 'text-blue-400 hover:bg-blue-500/20' : 'text-blue-600 hover:bg-blue-50']">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
                        </svg>
                      </button>
                      <button @click="openRoomsView(cinema)" title="Phòng chiếu"
                              :class="['p-1.5 rounded-lg transition-all',
                                       isDarkMode ? 'text-purple-400 hover:bg-purple-500/20' : 'text-purple-600 hover:bg-purple-50']">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 4v16M17 4v16M3 8h4m10 0h4M3 16h4m10 0h4M4 20h16a1 1 0 001-1V5a1 1 0 00-1-1H4a1 1 0 00-1 1v14a1 1 0 001 1z"/>
                        </svg>
                      </button>
                      <button @click="$emit('view-on-map', cinema)" title="Xem trên bản đồ"
                              :class="['p-1.5 rounded-lg transition-all',
                                       isDarkMode ? 'text-emerald-400 hover:bg-emerald-500/20' : 'text-emerald-600 hover:bg-emerald-50']">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
                        </svg>
                      </button>
                      <button @click="confirmDelete(cinema)" title="Xóa"
                              :class="['p-1.5 rounded-lg transition-all',
                                       isDarkMode ? 'text-red-400 hover:bg-red-500/20' : 'text-red-500 hover:bg-red-50']">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                        </svg>
                      </button>
                    </div>
                  </td>
                </tr>
                <!-- Empty -->
                <tr v-if="cinemas.length === 0 && !isLoading">
                  <td colspan="8" class="px-4 py-12 text-center">
                    <p :class="['text-sm', isDarkMode ? 'text-gray-500' : 'text-gray-400']">Không tìm thấy rạp nào</p>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Form Panel (Add / Edit / Rooms) -->
          <div v-if="showForm"
               :class="['w-[40%] border-l flex flex-col overflow-hidden',
                        isDarkMode ? 'border-white/10 bg-zinc-900' : 'border-blue-100 bg-white']">

            <!-- Form Header -->
            <div :class="['flex items-center gap-3 px-5 py-4 border-b flex-shrink-0',
                          isDarkMode ? 'border-white/10' : 'border-blue-100']">
              <div :class="['w-8 h-8 rounded-lg flex items-center justify-center text-sm',
                            formMode === 'rooms' ? 'bg-purple-500/20 text-purple-400' :
                            formMode === 'add' ? 'bg-blue-500/20 text-blue-400' : 'bg-amber-500/20 text-amber-400']">
                {{ formMode === 'rooms' ? '🎭' : formMode === 'add' ? '➕' : '✏️' }}
              </div>
              <div class="flex-1">
                <h3 :class="['text-sm font-black', isDarkMode ? 'text-white' : 'text-gray-900']">
                  {{ formMode === 'add' ? 'Thêm rạp mới' : formMode === 'edit' ? 'Sửa: ' + (form.name || '') : 'Phòng chiếu: ' + (selectedCinema?.name || '') }}
                </h3>
              </div>
              <button @click="closeForm" :class="['p-1.5 rounded-lg', isDarkMode ? 'text-gray-400 hover:bg-white/10' : 'text-gray-400 hover:bg-gray-100']">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
                </svg>
              </button>
            </div>

            <!-- Cinema Form -->
            <div v-if="formMode === 'add' || formMode === 'edit'" class="flex-1 overflow-y-auto custom-scrollbar p-5 space-y-4">
              <!-- Error display -->
              <div v-if="formError" class="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-sm">
                {{ formError }}
              </div>

              <!-- Tên rạp -->
              <div>
                <label :class="fieldLabel">Tên rạp *</label>
                <input v-model="form.name" type="text" placeholder="CGV Vincom Center Bà Triệu"
                       :class="fieldInput" />
              </div>

              <!-- Cụm rạp -->
              <div>
                <label :class="fieldLabel">Cụm rạp *</label>
                <select v-model="form.brand" :style="selectThemeStyle" :class="fieldInput">
                  <option value="" :class="selectOptionClass">Chọn cụm rạp...</option>
                  <option v-for="b in brands" :key="b.id" :value="b.id" :class="selectOptionClass">{{ b.name }}</option>
                </select>
              </div>

              <!-- Địa chỉ -->
              <div>
                <label :class="fieldLabel">Địa chỉ *</label>
                <input v-model="form.address" type="text" placeholder="191 Bà Triệu, Hai Bà Trưng, Hà Nội"
                       :class="fieldInput" />
              </div>

              <!-- Quận -->
              <div>
                <label :class="fieldLabel">Quận / Huyện</label>
                <input v-model="form.district" type="text" placeholder="Hai Bà Trưng" :class="fieldInput" />
              </div>

              <!-- Tọa độ -->
              <div class="grid grid-cols-2 gap-3">
                <div>
                  <label :class="fieldLabel">Vĩ độ (lat) *</label>
                  <input v-model.number="form.lat" type="number" step="0.0001" placeholder="21.0285"
                         :class="fieldInput" />
                </div>
                <div>
                  <label :class="fieldLabel">Kinh độ (lng) *</label>
                  <input v-model.number="form.lng" type="number" step="0.0001" placeholder="105.8542"
                         :class="fieldInput" />
                </div>
              </div>

              <!-- Map picker hint -->
              <div :class="['rounded-xl p-3 text-xs border flex items-start gap-2',
                            isDarkMode ? 'bg-blue-500/5 border-blue-500/20 text-blue-400' : 'bg-blue-50 border-blue-200 text-blue-600']">
                <span class="text-base">💡</span>
                <div>
                  <p class="font-semibold">Lấy tọa độ từ Google Maps:</p>
                  <p>Chuột phải trên bản đồ → Sao chép tọa độ → Dán vào trường lat, lng</p>
                  <button @click="openGoogleMaps" class="underline mt-1 hover:no-underline">Mở Google Maps</button>
                </div>
              </div>

              <!-- Điện thoại & Rating -->
              <div class="grid grid-cols-2 gap-3">
                <div>
                  <label :class="fieldLabel">Điện thoại</label>
                  <input v-model="form.phone" type="text" placeholder="1900 6017" :class="fieldInput" />
                </div>
                <div>
                  <label :class="fieldLabel">Đánh giá (1-5)</label>
                  <input v-model.number="form.rating" type="number" step="0.1" min="1" max="5" :class="fieldInput" />
                </div>
              </div>

              <!-- Giờ hoạt động -->
              <div class="grid grid-cols-2 gap-3">
                <div>
                  <label :class="fieldLabel">Giờ mở cửa</label>
                  <input v-model="form.open_time" type="time" :class="fieldInput" />
                </div>
                <div>
                  <label :class="fieldLabel">Giờ đóng cửa</label>
                  <input v-model="form.close_time" type="time" :class="fieldInput" />
                </div>
              </div>

              <!-- Ảnh -->
              <div>
                <label :class="fieldLabel">URL ảnh rạp</label>
                <input v-model="form.image" type="url" placeholder="https://..." :class="fieldInput" />
                <img v-if="form.image" :src="form.image" class="mt-2 w-full h-28 object-cover rounded-xl"
                     @error="$event.target.style.display='none'" />
              </div>

              <!-- Trạng thái -->
              <div class="flex items-center gap-3">
                <button @click="form.is_active = !form.is_active"
                        :class="['relative w-10 h-6 rounded-full transition-all flex-shrink-0',
                                 form.is_active ? 'bg-emerald-500' : (isDarkMode ? 'bg-zinc-700' : 'bg-gray-300')]">
                  <div :class="['absolute top-1 w-4 h-4 rounded-full bg-white shadow transition-all',
                                form.is_active ? 'left-5' : 'left-1']"></div>
                </button>
                <label :class="['text-sm font-medium', isDarkMode ? 'text-gray-300' : 'text-gray-700']">
                  {{ form.is_active ? 'Đang hoạt động' : 'Đã vô hiệu hóa' }}
                </label>
              </div>

              <!-- Tiện ích -->
              <div>
                <label :class="fieldLabel">Tiện ích / Công nghệ</label>
                <div class="flex flex-wrap gap-2 mt-1">
                  <button v-for="a in amenities" :key="a.id"
                          @click="toggleAmenity(a.id)"
                          :class="['text-xs px-2.5 py-1.5 rounded-lg border transition-all font-medium',
                                   form.amenity_ids.includes(a.id)
                                     ? 'bg-blue-600 border-blue-500 text-white'
                                     : (isDarkMode ? 'bg-white/5 border-white/10 text-gray-400 hover:border-blue-500/50' : 'bg-gray-100 border-gray-200 text-gray-600 hover:border-blue-300')]">
                    {{ a.icon }} {{ a.name }}
                  </button>
                </div>
              </div>
            </div>

            <!-- Rooms Manager -->
            <div v-else-if="formMode === 'rooms'" class="flex-1 overflow-y-auto custom-scrollbar p-5 space-y-4">
              <div class="flex items-center justify-between mb-2">
                <p :class="['text-xs', isDarkMode ? 'text-gray-400' : 'text-gray-500']">{{ rooms.length }} phòng chiếu</p>
                <button @click="addRoomRow"
                        class="text-xs px-3 py-1.5 rounded-lg bg-purple-600 text-white font-bold hover:bg-purple-700 transition-all">
                  + Thêm phòng
                </button>
              </div>

              <!-- Rooms list -->
              <div class="space-y-2">
                <div v-for="(room, ri) in rooms" :key="room.id || 'new'+ri"
                     :class="['rounded-xl border p-3', isDarkMode ? 'bg-white/5 border-white/10' : 'bg-gray-50 border-gray-200']">
                  <div class="grid grid-cols-2 gap-2 mb-2">
                    <input v-model="room.name" placeholder="Phòng 1" :class="fieldInputSm" />
                    <select v-model="room.room_type" :style="selectThemeStyle" :class="fieldInputSm">
                      <option v-for="rt in roomTypes" :key="rt.value" :value="rt.value" :class="selectOptionClass">{{ rt.label }}</option>
                    </select>
                  </div>
                  <div class="flex items-center gap-2">
                    <input v-model.number="room.capacity" type="number" placeholder="Ghế" :class="[fieldInputSm, 'flex-1']"/>
                    <button @click="toggleRoomActive(room)"
                            :class="['text-[10px] font-bold px-2 py-1 rounded-full',
                                     room.is_active ? 'bg-emerald-500/20 text-emerald-400' : 'bg-gray-500/20 text-gray-400']">
                      {{ room.is_active ? 'Active' : 'Off' }}
                    </button>
                    <button v-if="room.id" @click="saveRoom(room)"
                            class="text-[10px] font-bold px-2 py-1 rounded-lg bg-blue-600 text-white hover:bg-blue-700">Lưu</button>
                    <button v-else @click="createRoom(room)"
                            class="text-[10px] font-bold px-2 py-1 rounded-lg bg-emerald-600 text-white hover:bg-emerald-700">Tạo</button>
                    <button @click="deleteRoom(room, ri)"
                            class="text-[10px] font-bold px-2 py-1 rounded-lg bg-red-600/20 text-red-400 hover:bg-red-600/30">Xóa</button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Form Footer (for add/edit) -->
            <div v-if="formMode !== 'rooms'"
                 :class="['px-5 py-4 border-t flex gap-3 flex-shrink-0',
                          isDarkMode ? 'border-white/10' : 'border-blue-100']">
              <button @click="closeForm"
                      :class="['flex-1 py-2.5 rounded-xl border font-bold text-sm transition-all',
                               isDarkMode ? 'border-white/10 text-gray-300 hover:bg-white/10' : 'border-gray-200 text-gray-600 hover:bg-gray-100']">
                Hủy
              </button>
              <button @click="saveForm" :disabled="isSaving"
                      class="flex-1 py-2.5 rounded-xl font-bold text-sm text-white bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 disabled:opacity-50 transition-all flex items-center justify-center gap-2">
                <svg v-if="isSaving" class="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
                </svg>
                {{ isSaving ? 'Đang lưu...' : (formMode === 'add' ? '+ Thêm rạp' : '💾 Lưu thay đổi') }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </Transition>

  <!-- Confirm Delete Dialog -->
  <Transition name="modal">
    <div v-if="deleteTarget" class="fixed inset-0 z-[100] flex items-center justify-center p-4">
      <div class="absolute inset-0 bg-black/70" @click="deleteTarget = null"></div>
      <div :class="['relative w-full max-w-sm rounded-2xl border shadow-2xl p-6',
                    isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-gray-200']">
        <div class="text-center mb-4">
          <div class="w-14 h-14 mx-auto mb-3 rounded-full bg-red-500/20 flex items-center justify-center">
            <svg class="w-7 h-7 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
            </svg>
          </div>
          <h3 :class="['text-lg font-black mb-1', isDarkMode ? 'text-white' : 'text-gray-900']">Xác nhận xóa</h3>
          <p :class="['text-sm', isDarkMode ? 'text-gray-400' : 'text-gray-600']">
            Bạn có chắc chắn muốn xóa rạp<br/>
            <strong :class="isDarkMode ? 'text-white' : 'text-gray-900'">"{{ deleteTarget.name }}"</strong>?<br/>
            <span class="text-red-400">Hành động này không thể hoàn tác!</span>
          </p>
        </div>
        <div class="flex gap-3">
          <button @click="deleteTarget = null"
                  :class="['flex-1 py-2.5 rounded-xl border font-bold text-sm',
                           isDarkMode ? 'border-white/10 text-gray-300' : 'border-gray-200 text-gray-600']">
            Hủy
          </button>
          <button @click="deleteCinema" :disabled="isSaving"
                  class="flex-1 py-2.5 rounded-xl font-bold text-sm text-white bg-red-600 hover:bg-red-700 disabled:opacity-50">
            {{ isSaving ? 'Đang xóa...' : 'Xóa' }}
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useAuth } from '../composables/useAuth';
import { useToast } from '../composables/useToast';

const API_BASE = 'http://localhost:8001/api';
const props = defineProps({ show: Boolean, isDarkMode: Boolean });
const emit = defineEmits(['close', 'view-on-map', 'data-changed']);

const { accessToken } = useAuth();
const { success: toastSuccess, error: toastError } = useToast();

// ---- State ----
const cinemas = ref([]);
const brands = ref([]);
const amenities = ref([]);
const rooms = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const searchQuery = ref('');
const filterBrand = ref('');
const filterActive = ref('');
const showForm = ref(false);
const formMode = ref('add'); // 'add' | 'edit' | 'rooms'
const formError = ref('');
const selectedId = ref(null);
const selectedCinema = ref(null);
const deleteTarget = ref(null);

const emptyForm = () => ({
  name: '', brand: '', address: '', district: '',
  lat: 21.0285, lng: 105.8542, phone: '', rating: 4.2,
  image: '', open_time: '08:30', close_time: '23:30',
  is_active: true, amenity_ids: [],
});
const form = ref(emptyForm());

// ---- Computed ----
const headerStats = computed(() => [
  { label: 'Tổng rạp', value: cinemas.value.length, color: 'text-blue-400' },
  { label: 'Hoạt động', value: cinemas.value.filter(c => c.is_active).length, color: 'text-emerald-400' },
  { label: 'Đã tắt', value: cinemas.value.filter(c => !c.is_active).length, color: 'text-red-400' },
]);

const roomTypes = [
  { value: 'standard', label: 'Standard 2D' },
  { value: '3d', label: '3D' },
  { value: 'imax', label: 'IMAX' },
  { value: '4dx', label: '4DX' },
  { value: 'dolby', label: 'Dolby Atmos' },
  { value: 'screenx', label: 'ScreenX' },
  { value: 'laser', label: 'Laser' },
];

// ---- Styles ----
const fieldLabel = computed(() => ['text-xs font-bold block mb-1', props.isDarkMode ? 'text-gray-400' : 'text-gray-600']);
const fieldInput = computed(() => ['w-full px-3 py-2 rounded-xl border text-sm focus:outline-none focus:ring-2 transition-all',
  props.isDarkMode ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:ring-blue-500/30 focus:border-blue-500/40' : 'bg-white border-gray-200 text-gray-900 placeholder-gray-400 focus:ring-blue-400/40 focus:border-blue-300']);
const fieldInputSm = computed(() => [...fieldInput.value, 'text-xs py-1.5'].join(' '));
const selectThemeStyle = computed(() => ({ colorScheme: props.isDarkMode ? 'dark' : 'light' }));
const selectOptionClass = computed(() => (props.isDarkMode ? 'bg-zinc-900 text-white' : 'bg-white text-gray-900'));

// ---- Auth header ----
const authHeaders = computed(() => ({
  'Content-Type': 'application/json',
  ...(accessToken.value ? { 'Authorization': `Bearer ${accessToken.value}` } : {}),
}));

const parseApiError = async (res, fallback = 'Có lỗi xảy ra') => {
  try {
    const err = await res.json();
    if (typeof err === 'string') return err;
    if (err?.error) return err.error;
    const flat = Object.values(err || {}).flat().join('; ');
    return flat || fallback;
  } catch {
    return fallback;
  }
};

const normalizeCinemaPayload = (raw) => ({
  ...raw,
  brand: Number(raw.brand),
  lat: Number(raw.lat),
  lng: Number(raw.lng),
  rating: Number(raw.rating),
});

// ---- API calls ----
const apiGet = async (url) => {
  const res = await fetch(url, { headers: authHeaders.value });
  if (!res.ok) {
    throw new Error(await parseApiError(res, `Không thể tải dữ liệu (${res.status})`));
  }
  return res.json();
};
const apiPost = (url, body) => fetch(url, { method: 'POST', headers: authHeaders.value, body: JSON.stringify(body) });
const apiPut = (url, body) => fetch(url, { method: 'PUT', headers: authHeaders.value, body: JSON.stringify(body) });
const apiDelete = (url) => fetch(url, { method: 'DELETE', headers: authHeaders.value });

// ---- Load data ----
let searchTimer = null;
const debouncedLoad = () => { clearTimeout(searchTimer); searchTimer = setTimeout(loadCinemas, 400); };

const loadCinemas = async () => {
  isLoading.value = true;
  try {
    const params = new URLSearchParams();
    if (searchQuery.value) params.set('search', searchQuery.value);
    if (filterBrand.value) params.set('brand_id', filterBrand.value);
    if (filterActive.value !== '') params.set('active', filterActive.value);
    const data = await apiGet(`${API_BASE}/admin/cinemas/?${params}`);
    cinemas.value = data.results || [];
  } catch (err) { toastError(err.message || 'Không thể tải dữ liệu rạp'); } finally { isLoading.value = false; }
};

const loadBrands = async () => {
  try {
    const data = await apiGet(`${API_BASE}/brands/`);
    brands.value = Array.isArray(data) ? data : (data.results || []);
  } catch (err) {
    brands.value = [];
    toastError(err.message || 'Không thể tải danh sách cụm rạp');
  }
};

const loadAmenities = async () => {
  try {
    const data = await apiGet(`${API_BASE}/amenities/`);
    amenities.value = Array.isArray(data) ? data : (data.results || []);
  } catch (err) {
    amenities.value = [];
    toastError(err.message || 'Không thể tải tiện ích');
  }
};

// ---- Form actions ----
const openAddForm = () => {
  formMode.value = 'add';
  form.value = emptyForm();
  formError.value = '';
  selectedId.value = null;
  showForm.value = true;
};

const openEditForm = (cinema) => {
  formMode.value = 'edit';
  selectedId.value = cinema.id;
  form.value = {
    name: cinema.name,
    brand: cinema.brand?.id || cinema.brand,
    address: cinema.address,
    district: cinema.district || '',
    lat: cinema.lat,
    lng: cinema.lng,
    phone: cinema.phone || '',
    rating: cinema.rating,
    image: cinema.image || '',
    open_time: cinema.open_time || '08:30',
    close_time: cinema.close_time || '23:30',
    is_active: cinema.is_active,
    amenity_ids: cinema.amenities?.map(a => a.amenity?.id || a.id) || [],
  };
  formError.value = '';
  showForm.value = true;
};

const openRoomsView = async (cinema) => {
  formMode.value = 'rooms';
  selectedCinema.value = cinema;
  selectedId.value = cinema.id;
  showForm.value = true;
  const data = await apiGet(`${API_BASE}/admin/cinemas/${cinema.id}/rooms/`);
  rooms.value = Array.isArray(data) ? data : [];
};

const closeForm = () => { showForm.value = false; selectedId.value = null; };

const saveForm = async () => {
  formError.value = '';
  if (!form.value.name || !form.value.brand || !form.value.address) {
    formError.value = 'Vui lòng điền đầy đủ: Tên rạp, Cụm rạp, Địa chỉ'; return;
  }
  if (form.value.lat === null || form.value.lng === null || Number.isNaN(Number(form.value.lat)) || Number.isNaN(Number(form.value.lng))) {
    formError.value = 'Vui lòng nhập tọa độ lat/lng'; return;
  }
  const payload = normalizeCinemaPayload(form.value);
  if (!Number.isInteger(payload.brand) || payload.brand <= 0) {
    formError.value = 'Cụm rạp không hợp lệ'; return;
  }
  isSaving.value = true;
  try {
    let res;
    if (formMode.value === 'add') {
      res = await apiPost(`${API_BASE}/admin/cinemas/`, payload);
    } else {
      res = await apiPut(`${API_BASE}/admin/cinemas/${selectedId.value}/`, payload);
    }
    if (res.ok) {
      toastSuccess(formMode.value === 'add' ? 'Đã thêm rạp mới!' : 'Đã cập nhật rạp!');
      closeForm();
      await loadCinemas();
      emit('data-changed');
    } else {
      formError.value = await parseApiError(res, 'Không thể lưu rạp');
    }
  } catch { formError.value = 'Lỗi kết nối server'; } finally { isSaving.value = false; }
};

const toggleActive = async (cinema) => {
  const res = await apiPost(`${API_BASE}/admin/cinemas/${cinema.id}/toggle/`, {});
  if (res.ok) {
    cinema.is_active = !cinema.is_active;
    toastSuccess(cinema.is_active ? `Đã kích hoạt "${cinema.name}"` : `Đã vô hiệu hóa "${cinema.name}"`);
    emit('data-changed');
  } else {
    toastError(await parseApiError(res, 'Không thể đổi trạng thái rạp'));
  }
};

const confirmDelete = (cinema) => { deleteTarget.value = cinema; };
const deleteCinema = async () => {
  if (!deleteTarget.value) return;
  isSaving.value = true;
  const res = await apiDelete(`${API_BASE}/admin/cinemas/${deleteTarget.value.id}/`);
  isSaving.value = false;
  if (res.ok || res.status === 200) {
    toastSuccess(`Đã xóa "${deleteTarget.value.name}"`);
    deleteTarget.value = null;
    await loadCinemas();
    emit('data-changed');
  } else {
    toastError(await parseApiError(res, 'Không thể xóa rạp'));
    deleteTarget.value = null;
  }
};

// ---- Room actions ----
const addRoomRow = () => rooms.value.push({ name: '', room_type: 'standard', capacity: 100, is_active: true });
const toggleRoomActive = (room) => { room.is_active = !room.is_active; };

const createRoom = async (room) => {
  const res = await apiPost(`${API_BASE}/admin/cinemas/${selectedCinema.value.id}/rooms/`, { ...room, cinema: selectedCinema.value.id });
  if (res.ok) { const data = await res.json(); Object.assign(room, data); toastSuccess('Đã thêm phòng!'); }
  else toastError('Không thể thêm phòng');
};

const saveRoom = async (room) => {
  const res = await apiPut(`${API_BASE}/admin/rooms/${room.id}/`, room);
  if (res.ok) toastSuccess('Đã cập nhật phòng!');
  else toastError('Không thể lưu phòng');
};

const deleteRoom = async (room, idx) => {
  if (!room.id) { rooms.value.splice(idx, 1); return; }
  const res = await apiDelete(`${API_BASE}/admin/rooms/${room.id}/`);
  if (res.ok) { rooms.value.splice(idx, 1); toastSuccess('Đã xóa phòng!'); }
  else toastError('Không thể xóa phòng');
};

// ---- Helpers ----
const toggleAmenity = (id) => {
  const idx = form.value.amenity_ids.indexOf(id);
  if (idx >= 0) form.value.amenity_ids.splice(idx, 1);
  else form.value.amenity_ids.push(id);
};

const getBrandBg = (name) => {
  const map = { 'CGV': 'bg-red-600', 'Lotte': 'bg-pink-600', 'BHD': 'bg-blue-700', 'Galaxy': 'bg-yellow-600', 'Beta': 'bg-orange-600' };
  return map[name] || 'bg-gray-600';
};

const openGoogleMaps = () => window.open('https://maps.google.com', '_blank');

// ---- Lifecycle ----
watch(() => props.show, (val) => {
  if (val) { loadCinemas(); loadBrands(); loadAmenities(); }
});
</script>

<style scoped>
.slide-up-enter-active, .slide-up-leave-active { transition: all 0.35s cubic-bezier(0.4,0,0.2,1); }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(30px) scale(0.98); }
.modal-enter-active, .modal-leave-active { transition: all 0.2s ease; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
</style>

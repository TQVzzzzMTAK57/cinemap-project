<template>
  <Transition name="modal">
    <div v-if="show" class="fixed inset-0 z-[100] flex items-center justify-center p-4" @click.self="$emit('close')">
      <!-- Backdrop -->
      <div class="absolute inset-0 bg-black/60 backdrop-blur-sm"></div>

      <!-- Modal Card -->
      <div :class="['relative w-full max-w-md rounded-3xl border shadow-2xl overflow-hidden z-10',
                    isDarkMode ? 'bg-zinc-900 border-white/10' : 'bg-white border-blue-100']">

        <!-- Gradient header bar -->
        <div class="h-1 bg-gradient-to-r from-blue-600 via-purple-500 to-pink-500"></div>

        <!-- Close -->
        <button @click="$emit('close')"
                :class="['absolute top-4 right-4 p-2 rounded-full transition-all z-10',
                         isDarkMode ? 'text-gray-400 hover:text-white hover:bg-white/10' : 'text-blue-400 hover:text-blue-700 hover:bg-blue-50']">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>

        <div class="p-8">
          <!-- Logo & Title -->
          <div class="text-center mb-6">
            <div class="flex items-center justify-center gap-2 mb-3">
              <div class="w-9 h-9 bg-gradient-to-br from-red-600 to-orange-500 rounded-xl flex items-center justify-center shadow-lg shadow-red-600/30">
                <svg class="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M18 3a3 3 0 0 0-3 3v12a3 3 0 0 0 3 3 3 3 0 0 0 3-3 3 3 0 0 0-3-3H6a3 3 0 0 0-3 3 3 3 0 0 0 3 3 3 3 0 0 0 3-3V6a3 3 0 0 0-3-3 3 3 0 0 0-3 3 3 3 0 0 0 3 3h12a3 3 0 0 0 3-3 3 3 0 0 0-3-3z"/>
                </svg>
              </div>
              <span :class="['text-2xl font-black', isDarkMode ? 'text-white' : 'text-blue-900']">CineMap</span>
            </div>
            <h2 :class="['text-xl font-bold', isDarkMode ? 'text-white' : 'text-blue-900']">
              {{ mode === 'login' ? 'Đăng nhập' : 'Tạo tài khoản' }}
            </h2>
            <p :class="['text-sm mt-1', isDarkMode ? 'text-gray-400' : 'text-blue-500']">
              {{ mode === 'login' ? 'Chào mừng trở lại!' : 'Tham gia cộng đồng CineMap' }}
            </p>
          </div>

          <!-- Tab Switch -->
          <div :class="['flex rounded-xl p-1 mb-6', isDarkMode ? 'bg-white/5' : 'bg-blue-50']">
            <button @click="mode = 'login'; resetForm()"
                    :class="['flex-1 py-2 rounded-lg text-sm font-semibold transition-all',
                             mode === 'login'
                               ? (isDarkMode ? 'bg-white/10 text-white shadow' : 'bg-white text-blue-700 shadow-sm')
                               : (isDarkMode ? 'text-gray-400 hover:text-gray-200' : 'text-blue-400 hover:text-blue-600')]">
              Đăng nhập
            </button>
            <button @click="mode = 'register'; resetForm()"
                    :class="['flex-1 py-2 rounded-lg text-sm font-semibold transition-all',
                             mode === 'register'
                               ? (isDarkMode ? 'bg-white/10 text-white shadow' : 'bg-white text-blue-700 shadow-sm')
                               : (isDarkMode ? 'text-gray-400 hover:text-gray-200' : 'text-blue-400 hover:text-blue-600')]">
              Đăng ký
            </button>
          </div>

          <!-- Error Alert -->
          <div v-if="errorMsg"
               :class="['mb-4 px-4 py-3 rounded-xl text-sm border flex items-start gap-2',
                        isDarkMode ? 'bg-red-900/30 border-red-500/30 text-red-400' : 'bg-red-50 border-red-200 text-red-600']">
            <svg class="w-4 h-4 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
            </svg>
            {{ errorMsg }}
          </div>

          <!-- LOGIN FORM -->
          <form v-if="mode === 'login'" @submit.prevent="handleLogin" class="space-y-4">
            <div>
              <label :class="['text-xs font-semibold block mb-1.5', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Email</label>
              <input v-model="loginForm.email" type="email" placeholder="your@email.com" required
                     :class="inputClass" />
            </div>
            <div>
              <label :class="['text-xs font-semibold block mb-1.5', isDarkMode ? 'text-gray-400' : 'text-blue-600']">Mật khẩu</label>
              <div class="relative">
                <input v-model="loginForm.password" :type="showPassword ? 'text' : 'password'" placeholder="••••••••" required
                       :class="inputClass + ' pr-10'" />
                <button type="button" @click="showPassword = !showPassword"
                        :class="['absolute right-3 top-1/2 -translate-y-1/2', isDarkMode ? 'text-gray-500 hover:text-gray-300' : 'text-blue-400 hover:text-blue-600']">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path v-if="!showPassword" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                    <path v-else stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21"/>
                  </svg>
                </button>
              </div>
            </div>
            <button type="submit" :disabled="isLoadingAuth" :class="submitBtnClass">
              <span v-if="isLoadingAuth" class="flex items-center gap-2">
                <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
                Đang đăng nhập...
              </span>
              <span v-else>Đăng nhập</span>
            </button>
          </form>

          <!-- REGISTER FORM -->
          <form v-else @submit.prevent="handleRegister" class="space-y-3">
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label :class="labelClass">Họ</label>
                <input v-model="regForm.last_name" type="text" placeholder="Nguyễn" :class="inputClass" />
              </div>
              <div>
                <label :class="labelClass">Tên</label>
                <input v-model="regForm.first_name" type="text" placeholder="Văn A" :class="inputClass" />
              </div>
            </div>
            <div>
              <label :class="labelClass">Tên người dùng <span class="text-red-500">*</span></label>
              <input v-model="regForm.username" type="text" placeholder="username123" required :class="inputClass" />
            </div>
            <div>
              <label :class="labelClass">Email <span class="text-red-500">*</span></label>
              <input v-model="regForm.email" type="email" placeholder="your@email.com" required :class="inputClass" />
            </div>
            <div>
              <label :class="labelClass">Số điện thoại</label>
              <input v-model="regForm.phone" type="tel" placeholder="0901234567" :class="inputClass" />
            </div>
            <div>
              <label :class="labelClass">Mật khẩu <span class="text-red-500">*</span></label>
              <div class="relative">
                <input v-model="regForm.password" :type="showPassword ? 'text' : 'password'"
                       placeholder="Ít nhất 6 ký tự" required :class="inputClass + ' pr-10'" />
                <button type="button" @click="showPassword = !showPassword"
                        :class="['absolute right-3 top-1/2 -translate-y-1/2', isDarkMode ? 'text-gray-500 hover:text-gray-300' : 'text-blue-400 hover:text-blue-600']">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                  </svg>
                </button>
              </div>
            </div>
            <div>
              <label :class="labelClass">Xác nhận mật khẩu <span class="text-red-500">*</span></label>
              <input v-model="regForm.password2" :type="showPassword ? 'text' : 'password'"
                     placeholder="Nhập lại mật khẩu" required :class="inputClass" />
            </div>
            <button type="submit" :disabled="isLoadingAuth" :class="submitBtnClass + ' mt-2'">
              <span v-if="isLoadingAuth" class="flex items-center gap-2">
                <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
                Đang đăng ký...
              </span>
              <span v-else>Tạo tài khoản</span>
            </button>
          </form>

          <!-- Demo credentials hint -->
          <div v-if="mode === 'login'"
               :class="['mt-4 p-3 rounded-xl text-xs border text-center',
                        isDarkMode ? 'bg-white/5 border-white/10 text-gray-500' : 'bg-blue-50 border-blue-100 text-blue-400']">
            Demo admin: <span :class="isDarkMode ? 'text-blue-400' : 'text-blue-600'" class="font-mono font-bold">admin@cinemap.com</span>
            / <span :class="isDarkMode ? 'text-blue-400' : 'text-blue-600'" class="font-mono font-bold">Admin@123</span>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useAuth } from '../composables/useAuth';
import { useToast } from '../composables/useToast';

const props = defineProps({
  show: Boolean,
  isDarkMode: Boolean,
  initialMode: { type: String, default: 'login' },
});

const emit = defineEmits(['close', 'logged-in']);
const { login, register, isLoadingAuth } = useAuth();
const { success: toastSuccess, error: toastError } = useToast();

const mode = ref(props.initialMode);
const showPassword = ref(false);
const errorMsg = ref('');

const loginForm = ref({ email: '', password: '' });
const regForm = ref({ email: '', username: '', first_name: '', last_name: '', phone: '', password: '', password2: '' });

const resetForm = () => {
  errorMsg.value = '';
  loginForm.value = { email: '', password: '' };
  regForm.value = { email: '', username: '', first_name: '', last_name: '', phone: '', password: '', password2: '' };
};

const inputClass = computed(() =>
  `w-full border rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/40 transition-all ` +
  (props.isDarkMode
    ? 'bg-white/5 border-white/10 text-white placeholder-gray-600 focus:border-blue-500/50'
    : 'bg-blue-50/60 border-blue-200 text-blue-900 placeholder-blue-300 focus:border-blue-500 focus:bg-white')
);
const labelClass = computed(() =>
  `text-xs font-semibold block mb-1 ` + (props.isDarkMode ? 'text-gray-400' : 'text-blue-600')
);
const submitBtnClass = computed(() =>
  `w-full py-3 rounded-xl font-bold text-white transition-all shadow-lg bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 shadow-blue-500/30 disabled:opacity-70 disabled:cursor-not-allowed`
);

const handleLogin = async () => {
  errorMsg.value = '';
  const result = await login(loginForm.value.email, loginForm.value.password);
  if (result.success) {
    toastSuccess(result.message || 'Đăng nhập thành công!');
    emit('logged-in');
    emit('close');
  } else {
    errorMsg.value = result.error;
  }
};

const handleRegister = async () => {
  errorMsg.value = '';
  const result = await register(regForm.value);
  if (result.success) {
    toastSuccess('Chào mừng bạn đến với CineMap!');
    emit('logged-in');
    emit('close');
  } else {
    errorMsg.value = result.error;
  }
};
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from > div:last-child, .modal-leave-to > div:last-child { transform: scale(0.95) translateY(-10px); }
</style>

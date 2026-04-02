import { ref, computed } from 'vue';

const API_BASE = 'http://localhost:8001/api';

// === SINGLETON AUTH STATE ===
const user = ref(null);
const accessToken = ref(localStorage.getItem('access_token') || null);
const refreshToken = ref(localStorage.getItem('refresh_token') || null);
const isLoadingAuth = ref(false);
const authError = ref(null);

export function useAuth() {
    const isAuthenticated = computed(() => !!accessToken.value && !!user.value);
    const isAdmin = computed(() => user.value?.role === 'admin' || user.value?.is_superuser);
    const isStaff = computed(() => ['admin', 'staff'].includes(user.value?.role) || user.value?.is_superuser);

    // ================================================================
    // HTTP helper with auth header
    // ================================================================
    const authFetch = async (url, options = {}) => {
        const headers = {
            'Content-Type': 'application/json',
            ...(accessToken.value ? { 'Authorization': `Bearer ${accessToken.value}` } : {}),
            ...options.headers,
        };
        const response = await fetch(url, { ...options, headers });

        // Auto-refresh if 401
        if (response.status === 401 && refreshToken.value) {
            const refreshed = await tryRefreshToken();
            if (refreshed) {
                headers['Authorization'] = `Bearer ${accessToken.value}`;
                return fetch(url, { ...options, headers });
            } else {
                logout();
                throw new Error('Phiên đăng nhập hết hạn');
            }
        }
        return response;
    };

    // ================================================================
    // REFRESH TOKEN
    // ================================================================
    const tryRefreshToken = async () => {
        try {
            const res = await fetch(`${API_BASE}/auth/refresh/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh: refreshToken.value }),
            });
            if (!res.ok) return false;
            const data = await res.json();
            setTokens(data.access, data.refresh || refreshToken.value);
            return true;
        } catch {
            return false;
        }
    };

    const setTokens = (access, refresh) => {
        accessToken.value = access;
        refreshToken.value = refresh;
        localStorage.setItem('access_token', access);
        localStorage.setItem('refresh_token', refresh);
    };

    const clearTokens = () => {
        accessToken.value = null;
        refreshToken.value = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    };

    // ================================================================
    // LOAD CURRENT USER
    // ================================================================
    const loadUser = async () => {
        if (!accessToken.value) return;
        try {
            const response = await authFetch(`${API_BASE}/auth/me/`);
            if (response.ok) {
                user.value = await response.json();
            } else {
                clearTokens();
                user.value = null;
            }
        } catch {
            user.value = null;
        }
    };

    // ================================================================
    // REGISTER
    // ================================================================
    const register = async (data) => {
        isLoadingAuth.value = true;
        authError.value = null;
        try {
            const response = await fetch(`${API_BASE}/auth/register/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data),
            });
            const result = await response.json();
            if (!response.ok) {
                // Flatten errors
                const msgs = Object.values(result).flat().join(' ');
                throw new Error(msgs || 'Đăng ký thất bại');
            }
            setTokens(result.access, result.refresh);
            user.value = result.user;
            return { success: true, message: result.message };
        } catch (err) {
            authError.value = err.message;
            return { success: false, error: err.message };
        } finally {
            isLoadingAuth.value = false;
        }
    };

    // ================================================================
    // LOGIN
    // ================================================================
    const login = async (email, password) => {
        isLoadingAuth.value = true;
        authError.value = null;
        try {
            const response = await fetch(`${API_BASE}/auth/login/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });
            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.error || 'Đăng nhập thất bại');
            }
            setTokens(result.access, result.refresh);
            user.value = result.user;
            return { success: true, message: result.message };
        } catch (err) {
            authError.value = err.message;
            return { success: false, error: err.message };
        } finally {
            isLoadingAuth.value = false;
        }
    };

    // ================================================================
    // LOGOUT
    // ================================================================
    const logout = async () => {
        try {
            if (accessToken.value && refreshToken.value) {
                await authFetch(`${API_BASE}/auth/logout/`, {
                    method: 'POST',
                    body: JSON.stringify({ refresh: refreshToken.value }),
                });
            }
        } catch { /* ignore */ } finally {
            user.value = null;
            clearTokens();
        }
    };

    // ================================================================
    // UPDATE PROFILE
    // ================================================================
    const updateProfile = async (data) => {
        try {
            const response = await authFetch(`${API_BASE}/auth/me/`, {
                method: 'PATCH',
                body: JSON.stringify(data),
            });
            const result = await response.json();
            if (!response.ok) throw new Error(JSON.stringify(result));
            user.value = result.user;
            return { success: true, message: result.message };
        } catch (err) {
            return { success: false, error: err.message };
        }
    };

    // ================================================================
    // CHANGE PASSWORD
    // ================================================================
    const changePassword = async (data) => {
        try {
            const response = await authFetch(`${API_BASE}/auth/change-password/`, {
                method: 'POST',
                body: JSON.stringify(data),
            });
            const result = await response.json();
            if (!response.ok) throw new Error(Object.values(result).flat().join(' '));
            return { success: true, message: result.message };
        } catch (err) {
            return { success: false, error: err.message };
        }
    };

    // ================================================================
    // FAVORITES
    // ================================================================
    const getFavorites = async () => {
        try {
            const response = await authFetch(`${API_BASE}/auth/favorites/`);
            if (!response.ok) return [];
            return await response.json();
        } catch { return []; }
    };

    const toggleFavorite = async (cinemaId) => {
        try {
            const response = await authFetch(`${API_BASE}/auth/favorites/${cinemaId}/toggle/`, {
                method: 'POST',
            });
            return await response.json();
        } catch (err) {
            return { error: err.message };
        }
    };

    // ================================================================
    // BOOKINGS
    // ================================================================
    const getBookings = async () => {
        try {
            const response = await authFetch(`${API_BASE}/auth/bookings/`);
            if (!response.ok) return [];
            return await response.json();
        } catch { return []; }
    };

    const createBooking = async (data) => {
        try {
            const response = await authFetch(`${API_BASE}/auth/bookings/create/`, {
                method: 'POST',
                body: JSON.stringify(data),
            });
            const result = await response.json();
            if (!response.ok) throw new Error(Object.values(result).flat().join(' '));
            return { success: true, ...result };
        } catch (err) {
            return { success: false, error: err.message };
        }
    };

    // ================================================================
    // ADMIN FUNCTIONS
    // ================================================================
    const adminGetUsers = async (params = {}) => {
        const query = new URLSearchParams(params).toString();
        try {
            const response = await authFetch(`${API_BASE}/admin-api/users/?${query}`);
            if (!response.ok) throw new Error('Không có quyền truy cập');
            return await response.json();
        } catch { return []; }
    };

    const adminUpdateUser = async (id, data) => {
        try {
            const response = await authFetch(`${API_BASE}/admin-api/users/${id}/`, {
                method: 'PUT',
                body: JSON.stringify(data),
            });
            return await response.json();
        } catch (err) {
            return { error: err.message };
        }
    };

    const adminDeleteUser = async (id) => {
        try {
            const response = await authFetch(`${API_BASE}/admin-api/users/${id}/`, { method: 'DELETE' });
            return await response.json();
        } catch (err) {
            return { error: err.message };
        }
    };

    const adminGetStats = async () => {
        try {
            const response = await authFetch(`${API_BASE}/admin-api/stats/`);
            if (!response.ok) return null;
            return await response.json();
        } catch { return null; }
    };

    // Init: load user if token exists
    if (accessToken.value && !user.value) {
        loadUser();
    }

    return {
        user,
        accessToken,
        isAuthenticated,
        isAdmin,
        isStaff,
        isLoadingAuth,
        authError,
        login,
        logout,
        register,
        loadUser,
        updateProfile,
        changePassword,
        getFavorites,
        toggleFavorite,
        getBookings,
        createBooking,
        adminGetUsers,
        adminUpdateUser,
        adminDeleteUser,
        adminGetStats,
    };
}

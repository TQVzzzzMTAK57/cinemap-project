import { ref } from 'vue';

const API_BASE = 'http://localhost:8001/api';

// === SINGLETON STATE (shared across all components) ===
const cinemas = ref([]);
const movies = ref([]);
const brands = ref([]);
const loading = ref(false);
const error = ref(null);
let initialized = false;

export function useCinemaData() {

    // ============================================================
    // Fetch cinemas (dữ liệu nhẹ cho bản đồ + sidebar)
    // ============================================================
    const fetchCinemas = async () => {
        loading.value = true;
        error.value = null;
        try {
            const response = await fetch(`${API_BASE}/cinemas/`);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            const data = await response.json();
            cinemas.value = data.map(c => ({
                ...c,
                brand: c.brand_name,
                brandColor: c.brand_color,
                brandHex: c.brand_hex,
            }));
        } catch (err) {
            console.error('Error fetching cinemas:', err);
            error.value = err.message;
            cinemas.value = [];
        } finally {
            loading.value = false;
        }
    };

    // ============================================================
    // Fetch movies
    // ============================================================
    const fetchMovies = async (status = null) => {
        try {
            const url = status
                ? `${API_BASE}/movies/?status=${status}`
                : `${API_BASE}/movies/`;
            const response = await fetch(url);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            movies.value = await response.json();
        } catch (err) {
            console.error('Error fetching movies:', err);
            movies.value = [];
        }
    };

    // ============================================================
    // Fetch brands
    // ============================================================
    const fetchBrands = async () => {
        try {
            const response = await fetch(`${API_BASE}/brands/`);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            brands.value = await response.json();
        } catch (err) {
            console.error('Error fetching brands:', err);
        }
    };

    // ============================================================
    // Fetch cinema detail (đầy đủ: amenities, rooms)
    // ============================================================
    const fetchCinemaDetail = async (cinemaId) => {
        try {
            const response = await fetch(`${API_BASE}/cinemas/${cinemaId}/`);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.json();
        } catch (err) {
            console.error('Error fetching cinema detail:', err);
            return null;
        }
    };

    // ============================================================
    // Fetch showtimes for a cinema (chỉ fetch, không set state)
    // ============================================================
    const fetchShowtimes = async (cinemaId, dateStr = null) => {
        try {
            const date = dateStr || new Date().toISOString().split('T')[0];
            const response = await fetch(`${API_BASE}/cinemas/${cinemaId}/showtimes/?date=${date}`);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.json();
        } catch (err) {
            console.error('Error fetching showtimes:', err);
            return [];
        }
    };

    // ============================================================
    // Fetch stats
    // ============================================================
    const fetchStats = async () => {
        try {
            const response = await fetch(`${API_BASE}/stats/`);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.json();
        } catch (err) {
            console.error('Error fetching stats:', err);
            return null;
        }
    };

    // ============================================================
    // Helper: Calculate distance (Haversine formula)
    // ============================================================
    const calculateDistance = (lat1, lon1, lat2, lon2) => {
        const R = 6371;
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a =
            Math.sin(dLat / 2) * Math.sin(dLat / 2) +
            Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon / 2) * Math.sin(dLon / 2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * c;
    };

    // Load data chỉ 1 lần duy nhất (singleton)
    if (!initialized) {
        initialized = true;
        fetchCinemas();
        fetchMovies();
        fetchBrands();
    }

    return {
        cinemas,
        movies,
        brands,
        loading,
        error,
        calculateDistance,
        fetchCinemas,
        fetchMovies,
        fetchBrands,
        fetchCinemaDetail,
        fetchShowtimes,
        fetchStats,
    };
}

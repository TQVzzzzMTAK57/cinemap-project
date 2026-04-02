import { ref } from 'vue';

// Singleton toast ref - shared across all components
const toastRef = ref(null);

export function useToast() {
    const show = (message, type = 'info', duration = 3500) => {
        if (toastRef.value) {
            toastRef.value.addToast(message, type, duration);
        }
    };

    const success = (message, duration) => show(message, 'success', duration);
    const error = (message, duration) => show(message, 'error', duration);
    const warning = (message, duration) => show(message, 'warning', duration);
    const info = (message, duration) => show(message, 'info', duration);

    return { show, success, error, warning, info, toastRef };
}

import { ref } from 'vue';
import { useToast } from './useToast';

export function useGeolocation() {
    const userLocation = ref(null); // { lat, lng }
    const isLoadingLocation = ref(false);
    const { error: toastError, warning: toastWarning } = useToast();

    // Get user's current location
    const getUserLocation = (onSuccess) => {
        if ('geolocation' in navigator) {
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
                (err) => {
                    console.error('Error getting location:', err);
                    if (err.code === err.PERMISSION_DENIED) {
                        toastError('Bạn đã từ chối quyền truy cập vị trí. Vui lòng cấp quyền trong cài đặt trình duyệt.');
                    } else if (err.code === err.POSITION_UNAVAILABLE) {
                        toastError('Không thể xác định vị trí. Vui lòng thử lại sau.');
                    } else {
                        toastWarning('Hết thời gian lấy vị trí. Vui lòng thử lại.');
                    }
                    isLoadingLocation.value = false;
                },
                { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
            );
        } else {
            toastError('Trình duyệt không hỗ trợ Geolocation.');
        }
    };

    return {
        userLocation,
        isLoadingLocation,
        getUserLocation
    };
}

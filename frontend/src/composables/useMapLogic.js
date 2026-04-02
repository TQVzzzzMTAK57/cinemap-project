import { ref, watch } from 'vue';
import { Map, View, Feature } from 'ol';
import { Tile as TileLayer, Vector as VectorLayer } from 'ol/layer';
import { XYZ, Vector as VectorSource } from 'ol/source';
import { fromLonLat } from 'ol/proj';
import { Point, LineString } from 'ol/geom';
import { Style, Icon, Stroke, Circle as CircleStyle, Fill } from 'ol/style';
import { useToast } from './useToast';

export function useMapLogic(isDarkMode) {
    let map = null;
    let vectorSource = null;
    let baseLayer = null;
    const mapInstance = ref(null);

    const userMarker = ref(null);
    const routeFeature = ref(null);
    const isLoadingRoute = ref(false);
    const { error: toastError, warning: toastWarning, success: toastSuccess, info: toastInfo } = useToast();

    // Brand color mapping
    const brandColors = {
        'CGV': '#dc2626',      // red-600
        'Lotte': '#ec4899',    // pink-500
        'BHD': '#16a34a',      // green-600
        'Galaxy': '#a855f7',   // purple-500
        'Beta': '#3b82f6',     // blue-500
        'default': '#f97316'   // orange-500
    };

    // Helper function to create colored marker SVG
    const createMarkerSVG = (color, isSelected = false) => {
        const size = isSelected ? 40 : 32;
        const dotRadius = isSelected ? 8 : 6;
        const cx = size / 2;
        const svg = `
      <svg width="${size}" height="${Math.round(size * 1.3)}" viewBox="0 0 ${size} ${Math.round(size * 1.3)}" xmlns="http://www.w3.org/2000/svg">
        ${isSelected ? `<circle cx="${cx}" cy="${cx}" r="${cx + 4}" fill="${color}" opacity="0.15"/>` : ''}
        <path d="M${cx} 0C${cx * 0.448} 0 0 ${cx * 0.448} 0 ${cx}c0 ${cx * 0.75} ${cx} ${cx * 1.625} ${cx} ${cx * 1.625}S${size} ${cx * 1.75} ${size} ${cx}C${size} ${cx * 0.448} ${cx * 1.552} 0 ${cx} 0z" 
              fill="${color}" stroke="rgba(0,0,0,0.25)" stroke-width="1.5" opacity="${isSelected ? 1 : 0.92}"/>
        <circle cx="${cx}" cy="${cx - 1}" r="${dotRadius}" fill="white" opacity="0.95"/>
        ${isSelected ? `<circle cx="${cx}" cy="${cx - 1}" r="${dotRadius - 3}" fill="${color}"/>` : ''}
      </svg>
    `;
        return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    };

    // Get map tile URL based on dark mode
    const getTileUrl = (dark) => dark
        ? 'https://{a-c}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
        : 'https://{a-c}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png';

    // Initialize map
    const initMap = (onMarkerClick) => {
        vectorSource = new VectorSource();

        baseLayer = new TileLayer({
            source: new XYZ({ url: getTileUrl(isDarkMode.value) }),
            preload: Infinity
        });

        map = new Map({
            target: 'map',
            layers: [
                baseLayer,
                new VectorLayer({
                    source: vectorSource,
                    zIndex: 10
                })
            ],
            view: new View({
                center: fromLonLat([105.8342, 21.0278]),
                zoom: 13,
                minZoom: 10,
                maxZoom: 19
            }),
            controls: [] // Remove default controls
        });

        // Handle marker click
        map.on('click', (evt) => {
            const feature = map.forEachFeatureAtPixel(evt.pixel, (feat) => feat);
            if (feature && feature.get('data')) {
                onMarkerClick(feature.get('data'));
            }
        });

        // Change cursor on hover
        map.on('pointermove', (evt) => {
            const hit = map.hasFeatureAtPixel(evt.pixel, {
                hitTolerance: 6
            });
            map.getTargetElement().style.cursor = hit ? 'pointer' : '';
        });

        mapInstance.value = map;
        return map;
    };

    // Update map markers based on filtered cinemas
    const updateMapMarkers = (cinemas, userLocation, selectedCinema = null) => {
        if (!vectorSource) return;

        // Get current route to preserve it
        const existingRoute = routeFeature.value;
        const existingUserMarker = userMarker.value;

        // Clear all features
        vectorSource.clear();

        // Re-add route if exists
        if (existingRoute) {
            vectorSource.addFeature(existingRoute);
        }

        // Add markers for filtered cinemas
        cinemas.forEach(cinema => {
            const isSelected = selectedCinema && selectedCinema.id === cinema.id;
            const feature = new Feature({
                geometry: new Point(fromLonLat(cinema.coords)),
                data: cinema,
                type: 'cinema'
            });

            const markerColor = brandColors[cinema.brand] || brandColors.default;
            feature.setStyle(new Style({
                image: new Icon({
                    anchor: [0.5, 1],
                    scale: isSelected ? 1.15 : 1,
                    src: createMarkerSVG(markerColor, isSelected),
                    declutter: false
                })
            }));

            vectorSource.addFeature(feature);
        });

        // Re-add user marker if exists
        if (userLocation) {
            updateUserMarker(userLocation);
        }
    };

    // Update user marker on map
    const updateUserMarker = (userLocationData) => {
        if (!vectorSource || !userLocationData) return;

        // Remove old user marker if exists
        if (userMarker.value) {
            vectorSource.removeFeature(userMarker.value);
        }

        // Create user location marker with pulsing effect
        const userFeature = new Feature({
            geometry: new Point(fromLonLat([userLocationData.lng, userLocationData.lat])),
            type: 'user'
        });

        const userMarkerSVG = `
      <svg width="28" height="28" viewBox="0 0 28 28" xmlns="http://www.w3.org/2000/svg">
        <circle cx="14" cy="14" r="13" fill="#3b82f6" opacity="0.2"/>
        <circle cx="14" cy="14" r="9" fill="#3b82f6" opacity="0.35"/>
        <circle cx="14" cy="14" r="6" fill="#3b82f6" stroke="white" stroke-width="2.5"/>
      </svg>
    `;

        userFeature.setStyle(new Style({
            image: new Icon({
                anchor: [0.5, 0.5],
                scale: 1,
                src: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(userMarkerSVG),
            })
        }));

        vectorSource.addFeature(userFeature);
        userMarker.value = userFeature;
    };

    // Zoom to cinema
    const zoomToCinema = (cinema) => {
        if (!map) return;
        map.getView().animate({
            center: fromLonLat(cinema.coords),
            zoom: 15,
            duration: 800
        });
    };

    // Zoom to user location
    const zoomToUserLocation = (userLocationData) => {
        if (!map || !userLocationData) return;
        map.getView().animate({
            center: fromLonLat([userLocationData.lng, userLocationData.lat]),
            zoom: 14,
            duration: 1000
        });
    };

    const routeDirections = ref(null);  // { steps, distance, duration }

    // Draw route on map using OSRM with full turn-by-turn directions
    // transport: 'driving' | 'cycling' | 'walking'
    const drawRouteOnMap = async (cinema, userLocationData, transport = 'driving') => {
        if (!userLocationData) {
            toastWarning('Vui lòng bật định vị để sử dụng tính năng chỉ đường');
            return;
        }

        isLoadingRoute.value = true;
        routeDirections.value = null;

        // Clear existing route
        clearRoute();

        // Map app transport mode → OSRM profile
        const profileMap = { driving: 'driving', cycling: 'cycling', walking: 'foot' };
        const profile = profileMap[transport] || 'driving';

        const start = `${userLocationData.lng},${userLocationData.lat}`;
        const end = `${cinema.coords[0]},${cinema.coords[1]}`;

        try {
            const response = await fetch(
                `https://router.project-osrm.org/route/v1/${profile}/${start};${end}` +
                `?overview=full&geometries=geojson&steps=true&annotations=false`
            );
            const data = await response.json();

            if (data.routes && data.routes.length > 0) {
                const route = data.routes[0];
                const coordinates = route.geometry.coordinates;

                // Convert coordinates to OpenLayers format
                const routeCoords = coordinates.map(coord => fromLonLat(coord));

                // Shadow line
                const shadowFeature = new Feature({
                    geometry: new LineString(routeCoords),
                    type: 'route-shadow'
                });
                shadowFeature.setStyle(new Style({
                    stroke: new Stroke({
                        color: 'rgba(0,0,0,0.22)',
                        width: 8,
                        lineCap: 'round',
                        lineJoin: 'round'
                    })
                }));

                // Main route line
                const mainFeature = new Feature({
                    geometry: new LineString(routeCoords),
                    type: 'route'
                });
                mainFeature.setStyle(new Style({
                    stroke: new Stroke({
                        color: '#3b82f6',
                        width: 5,
                        lineCap: 'round',
                        lineJoin: 'round'
                    })
                }));

                vectorSource.addFeature(shadowFeature);
                vectorSource.addFeature(mainFeature);
                routeFeature.value = mainFeature;

                // Parse turn-by-turn steps from all legs
                const allSteps = [];
                for (const leg of route.legs) {
                    for (const step of leg.steps) {
                        allSteps.push({
                            type: step.maneuver.type,
                            modifier: step.maneuver.modifier || 'straight',
                            name: step.name || '',
                            distance: step.distance,        // meters
                            duration: step.duration,        // seconds
                        });
                    }
                }

                const distKm = (route.distance / 1000).toFixed(1);
                const durationMin = Math.round(route.duration / 60);

                routeDirections.value = {
                    steps: allSteps,
                    distKm,
                    durationMin,
                    totalDistanceM: route.distance,
                };

                // Zoom to route extent
                const extent = mainFeature.getGeometry().getExtent();
                map.getView().fit(extent, { padding: [80, 80, 80, 80], duration: 1000 });

                toastSuccess(`🗺️ Tìm được đường đi: ${distKm}km (~${durationMin} phút) • ${transport === 'walking' ? '🚶 Đi bộ' : transport === 'cycling' ? '🏍️ Xe máy' : '🚗 Ô tô'}`);
            } else {
                toastError('Không tìm được đường đi đến rạp này.');
            }
        } catch (err) {
            console.error('Error fetching route:', err);
            toastError('Không thể tính toán đường đi. Vui lòng kiểm tra kết nối mạng.');
        } finally {
            isLoadingRoute.value = false;
        }
    };

    // Clear route from map
    const clearRoute = () => {
        if (!vectorSource) return;
        // Remove all route features
        const features = vectorSource.getFeatures().filter(f =>
            f.get('type') === 'route' || f.get('type') === 'route-shadow'
        );
        features.forEach(f => vectorSource.removeFeature(f));
        routeFeature.value = null;
    };

    // Zoom controls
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

    // Watch isDarkMode and update map base layer
    watch(isDarkMode, (newValue) => {
        if (!map || !baseLayer) return;
        baseLayer.setSource(new XYZ({ url: getTileUrl(newValue) }));
    });

    const zoomToCoords = (lat, lng, zoom = 16) => {
        if (!map) return;
        map.getView().animate({ center: fromLonLat([lng, lat]), zoom, duration: 800 });
    };

    return {
        map,
        mapInstance,
        vectorSource,
        userMarker,
        routeFeature,
        routeDirections,
        isLoadingRoute,
        initMap,
        updateMapMarkers,
        updateUserMarker,
        zoomToCinema,
        zoomToUserLocation,
        zoomToCoords,
        drawRouteOnMap,
        clearRoute,
        zoomIn,
        zoomOut
    };
}

/**
 * useGisLayers v3
 * ── LOD (Level of Detail): ẩn đường nhỏ/nút khi zoom ra xa
 * ── Bảng màu GIS phân biệt rõ, không trùng màu routing (blue)
 * ── Right-click → emit sự kiện để App.vue hiển thị AttributePopup
 */

import { ref, reactive } from 'vue';
import { Vector as VectorLayer } from 'ol/layer';
import { Vector as VectorSource } from 'ol/source';
import { GeoJSON } from 'ol/format';
import { Style, Stroke, Circle as CircleStyle, Fill } from 'ol/style';
import { toLonLat, fromLonLat } from 'ol/proj';

const GIS_API = 'http://localhost:8001/api/gis';

// ============================================================
// Bảng màu GIS — KHÔNG trùng blue (#3b82f6 của route)
// ============================================================
const ROAD_COLOR = {
    motorway: { color: '#ff2d55', width: 5, minZoom: 9 },  // đỏ tươi
    trunk: { color: '#ff6b00', width: 4, minZoom: 9 },  // cam cháy
    motorway_link: { color: '#ff4d80', width: 3, minZoom: 11 },
    trunk_link: { color: '#ff8c42', width: 2.5, minZoom: 11 },
    primary: { color: '#f0c040', width: 3.5, minZoom: 10 }, // vàng nghệ
    secondary: { color: '#2ecc71', width: 3, minZoom: 11 },   // xanh lá
    tertiary: { color: '#1abc9c', width: 2, minZoom: 12 },   // teal/ngọc
    residential: { color: '#bd93f9', width: 1.5, minZoom: 14 }, // tím nhạt
    service: { color: '#6272a4', width: 1, minZoom: 15 }, // xanh xám
    unclassified: { color: '#6272a4', width: 1, minZoom: 14 },
    living_street: { color: '#50fa7b', width: 1.5, minZoom: 15 }, // xanh mint
    cycleway: { color: '#50fa7b', width: 1, minZoom: 15 },
    footway: { color: '#f1fa8c', width: 0.8, minZoom: 16 }, // vàng nhạt
    pedestrian: { color: '#f1fa8c', width: 1, minZoom: 15 },
    track: { color: '#8be9fd', width: 1, minZoom: 15 },
    path: { color: '#8be9fd', width: 0.8, minZoom: 16 },
    steps: { color: '#ffb86c', width: 1, minZoom: 16 },
    unknown: { color: '#44475a', width: 1, minZoom: 14 },
    default: { color: '#6272a4', width: 1, minZoom: 14 },
};

// LOD cho junctions theo zoom
const JUNCTION_CONFIG = {
    minZoom: 14,        // dưới 14: ẩn toàn bộ
    midZoom: 16,        // 14-15: radius nhỏ
};

// Cache style objects
const roadStyleCache = {};
const HIDDEN = new Style(null);  // ẩn hoàn toàn

// Tạo road style từ config
const makeRoadStyle = (cfg) => new Style({
    stroke: new Stroke({
        color: cfg.color,
        width: cfg.width,
        lineCap: 'round',
        lineJoin: 'round',
    })
});

// Style function cho roads — kiểm tra zoom vs minZoom
let mapViewRef = null;   // sẽ gán trong initGisLayers

const roadStyleFn = (feature, _resolution) => {
    const fc = feature.get('fclass') || 'default';

    // Kiểm tra fclass có đang được chọn không
    if (!visibleFclassSet.has(fc)) return HIDDEN;

    const cfg = ROAD_COLOR[fc] || ROAD_COLOR.default;

    // LOD: kiểm tra zoom
    if (mapViewRef) {
        const zoom = mapViewRef.getZoom() ?? 13;
        if (zoom < cfg.minZoom) return HIDDEN;
    }

    if (!roadStyleCache[fc]) {
        roadStyleCache[fc] = makeRoadStyle(cfg);
    }
    return roadStyleCache[fc];
};

// Style function cho junctions — LOD theo zoom
const junctionStyleFn = (_feature, _resolution) => {
    if (!mapViewRef) return HIDDEN;
    const zoom = mapViewRef.getZoom() ?? 13;
    if (zoom < JUNCTION_CONFIG.minZoom) return HIDDEN;
    const radius = zoom < JUNCTION_CONFIG.midZoom ? 1.5 : 2.5;
    // Tạo style dynamic theo zoom (không cache vì radius thay đổi)
    return new Style({
        image: new CircleStyle({
            radius,
            fill: new Fill({ color: 'rgba(139,92,246,0.85)' }),
            stroke: new Stroke({ color: 'rgba(255,255,255,0.6)', width: 0.8 }),
        })
    });
};

// Set lưu fclass đang hiển thị (dùng trong closure của roadStyleFn)
let visibleFclassSet = new Set(Object.keys(ROAD_COLOR));

// ============================================================
export function useGisLayers() {
    let mapRef = null;
    let roadsLayer = null;
    let junctionsLayer = null;
    let allRoadFeatures = [];

    const isLoadingRoads = ref(false);
    const isLoadingJunctions = ref(false);
    const roadsCount = ref(0);
    const junctionsCount = ref(0);
    const roadsLoaded = ref(false);
    const junctionsLoaded = ref(false);

    const layers = reactive({ cinema: true, roads: true, junctions: true });

    const ALL_ROAD_TYPES = [
        'motorway', 'trunk', 'primary', 'secondary', 'tertiary',
        'residential', 'service', 'unclassified', 'footway',
    ];
    const selectedRoadTypes = ref([...ALL_ROAD_TYPES]);

    // Right-click popup state
    const attrPopup = reactive({
        show: false,
        feature: null,
        pos: { x: 0, y: 0 },
    });

    // Context menu state
    const contextMenu = reactive({
        show: false,
        feature: null,          // OL Feature | null (nếu click vào feature GIS)
        pos: { x: 0, y: 0 },   // pixel position trên màn hình
        coords: [0, 0],         // [lon, lat] WGS84
    });

    // ============================================================
    const initGisLayers = (map) => {
        mapRef = map;
        mapViewRef = map.getView();   // gán toàn cục cho style fn

        roadsLayer = new VectorLayer({
            source: new VectorSource(),
            style: roadStyleFn,
            zIndex: 2,
            visible: layers.roads,
            updateWhileAnimating: true,
            updateWhileInteracting: true,
        });

        junctionsLayer = new VectorLayer({
            source: new VectorSource(),
            style: junctionStyleFn,
            zIndex: 3,
            visible: layers.junctions,
            updateWhileAnimating: false,
            updateWhileInteracting: false,
        });

        map.addLayer(roadsLayer);
        map.addLayer(junctionsLayer);

        // Re-render khi thay đổi zoom (để LOD cập nhật)
        map.getView().on('change:resolution', () => {
            if (roadsLayer.getVisible()) roadsLayer.changed();
            if (junctionsLayer.getVisible()) junctionsLayer.changed();
        });

        // Auto-fetch các layer mặc định đang bật
        if (layers.roads && !roadsLoaded.value) fetchAllRoads();
        if (layers.junctions && !junctionsLoaded.value) fetchAllJunctions();

        // ── RIGHT-CLICK: mở Context Menu ──
        map.getViewport().addEventListener('contextmenu', (e) => {
            e.preventDefault();
            const pixel = map.getEventPixel(e);

            // Tìm feature GIS tại vị trí click
            // Không dùng layerFilter vì có thể gây miss; thay vào đó filter theo properties
            let foundFeature = null;
            map.forEachFeatureAtPixel(pixel, (f, layer) => {
                if (foundFeature) return;  // chỉ lấy cái đầu tiên
                const props = f.getProperties ? f.getProperties() : {};
                // Feature GIS có fclass (road) hoặc junction_id (junction)
                if ('fclass' in props || 'junction_id' in props) {
                    foundFeature = f;
                }
            }, { hitTolerance: 12 });

            // Lấy tọa độ WGS84 tại điểm click
            const coord = map.getCoordinateFromPixel(pixel);
            const [lon, lat] = toLonLat(coord);

            // Tính vị trí menu (tránh tràn màn hình)
            let px = e.clientX + 4;
            let py = e.clientY + 4;
            if (px + 240 > window.innerWidth) px = e.clientX - 244;
            if (py + 320 > window.innerHeight) py = e.clientY - 324;

            contextMenu.feature = foundFeature || null;
            contextMenu.pos = { x: px, y: py };
            contextMenu.coords = [lon, lat];
            contextMenu.show = true;

            // Ẩn attribute popup khi mở menu mới
            attrPopup.show = false;
        });

        // Click thường → đóng cả 2
        map.on('click', () => {
            contextMenu.show = false;
            attrPopup.show = false;
        });
    };

    // ============================================================
    const fetchAllRoads = async () => {
        if (!roadsLayer || roadsLoaded.value) return;
        isLoadingRoads.value = true;
        try {
            const resp = await fetch(`${GIS_API}/roads/?limit=40000`);
            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const data = await resp.json();

            const format = new GeoJSON();
            allRoadFeatures = format.readFeatures(data, {
                featureProjection: 'EPSG:3857',
                dataProjection: 'EPSG:4326',
            });

            roadsLayer.getSource().clear();
            roadsLayer.getSource().addFeatures(allRoadFeatures);
            roadsCount.value = allRoadFeatures.length;
            roadsLoaded.value = true;
        } catch (err) {
            console.error('[GIS] Roads error:', err);
        } finally {
            isLoadingRoads.value = false;
        }
    };

    const fetchAllJunctions = async () => {
        if (!junctionsLayer || junctionsLoaded.value) return;
        isLoadingJunctions.value = true;
        try {
            const resp = await fetch(`${GIS_API}/junctions/?limit=35000`);
            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const data = await resp.json();

            const format = new GeoJSON();
            const features = format.readFeatures(data, {
                featureProjection: 'EPSG:3857',
                dataProjection: 'EPSG:4326',
            });

            junctionsLayer.getSource().clear();
            junctionsLayer.getSource().addFeatures(features);
            junctionsCount.value = features.length;
            junctionsLoaded.value = true;
        } catch (err) {
            console.error('[GIS] Junctions error:', err);
        } finally {
            isLoadingJunctions.value = false;
        }
    };

    // ============================================================
    const toggleLayer = async (name) => {
        layers[name] = !layers[name];

        if (name === 'roads') {
            roadsLayer.setVisible(layers.roads);
            if (layers.roads && !roadsLoaded.value) await fetchAllRoads();
        }
        if (name === 'junctions') {
            junctionsLayer.setVisible(layers.junctions);
            if (layers.junctions && !junctionsLoaded.value) await fetchAllJunctions();
        }
    };

    // Toggle fclass: chỉ cập nhật Set, trigger re-styled bằng layer.changed()
    const toggleRoadType = (fclass) => {
        if (visibleFclassSet.has(fclass)) {
            visibleFclassSet.delete(fclass);
            const idx = selectedRoadTypes.value.indexOf(fclass);
            if (idx > -1) selectedRoadTypes.value.splice(idx, 1);
        } else {
            visibleFclassSet.add(fclass);
            selectedRoadTypes.value.push(fclass);
        }
        if (roadsLayer) roadsLayer.changed();  // trigger re-render
    };

    // Handler context menu actions từ App.vue
    const handleContextMenuAction = (action) => {
        const f = contextMenu.feature;
        contextMenu.show = false;

        if (action === 'attributes') {
            // Mở Attribute Popup tại vị trí menu
            if (!f) return;
            attrPopup.feature = f;
            attrPopup.pos = {
                x: Math.min(contextMenu.pos.x + 10, window.innerWidth - 310),
                y: Math.min(contextMenu.pos.y, window.innerHeight - 280),
            };
            attrPopup.show = true;
        }

        if (action === 'zoom-to' && f && mapRef) {
            const geom = f.getGeometry();
            if (geom) {
                const extent = geom.getExtent();
                mapRef.getView().fit(extent, {
                    padding: [80, 80, 80, 80],
                    maxZoom: 17,
                    duration: 600,
                });
            }
        }

        if (action === 'zoom-here' && mapRef) {
            mapRef.getView().animate({
                center: fromLonLat(contextMenu.coords),
                zoom: Math.min((mapRef.getView().getZoom() || 13) + 1, 18),
                duration: 500,
            });
        }
    };

    // Export data ra ngoài để AttributeTableModal dùng
    const getLayerFeatures = (layerKey) => {
        if (layerKey === 'roads') {
            return allRoadFeatures.map(f => f.getProperties ? f.getProperties() : {});
        }
        if (layerKey === 'junctions' && junctionsLayer) {
            return junctionsLayer.getSource().getFeatures().map(f => f.getProperties ? f.getProperties() : {});
        }
        return [];
    };

    return {
        layers,
        selectedRoadTypes,
        isLoadingRoads,
        isLoadingJunctions,
        roadsCount,
        junctionsCount,
        attrPopup,
        contextMenu,
        handleContextMenuAction,
        getLayerFeatures,
        initGisLayers,
        toggleLayer,
        toggleRoadType,
        ROAD_COLOR,
    };
}

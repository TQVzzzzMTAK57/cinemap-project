"""
GeoJSON views cho các layer GIS: roads (hn_duongbo_projected) và junctions (hn_dg_junction_projected)
Trả về dữ liệu dạng GeoJSON chuẩn với geometry đã chuyển về WGS84 (EPSG:4326)
"""
import json
from django.http import JsonResponse
from django.db import connection
from django.views.decorators.cache import cache_page
from django.views.decorators.http import require_GET


def _execute_geojson(sql, params=None):
    """Thực thi SQL và trả về GeoJSON FeatureCollection."""
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        rows = cursor.fetchall()
        cols = [desc[0] for desc in cursor.description]

    features = []
    for row in rows:
        row_dict = dict(zip(cols, row))
        geom_str = row_dict.pop('geojson', None)
        if geom_str:
            try:
                geometry = json.loads(geom_str)
                features.append({
                    'type': 'Feature',
                    'geometry': geometry,
                    'properties': row_dict
                })
            except Exception:
                pass

    return {
        'type': 'FeatureCollection',
        'features': features
    }


@require_GET
@cache_page(60 * 60 * 6)  # Cache 6 giờ
def roads_geojson(request):
    """
    GET /api/gis/roads/
    Trả về GeoJSON của các tuyến đường Hà Nội.
    Query param: fclass (lọc theo loại đường), limit (mặc định 40000 = toàn bộ)
    """
    fclass = request.GET.get('fclass', None)
    limit = min(int(request.GET.get('limit', 40000)), 50000)

    where = ""
    params = []
    if fclass:
        fclasses = [f.strip() for f in fclass.split(',') if f.strip()]
        if len(fclasses) == 1:
            where = "WHERE fclass = %s"
            params.append(fclasses[0])
        elif len(fclasses) > 1:
            placeholders = ','.join(['%s'] * len(fclasses))
            where = f"WHERE fclass IN ({placeholders})"
            params.extend(fclasses)

    sql = f"""
        SELECT
            gid,
            name,
            fclass,
            maxspeed,
            oneway,
            ST_AsGeoJSON(geom)::text AS geojson
        FROM hn_duongbo_projected
        {where}
        ORDER BY
            CASE fclass
                WHEN 'motorway' THEN 1
                WHEN 'trunk' THEN 2
                WHEN 'primary' THEN 3
                WHEN 'secondary' THEN 4
                WHEN 'tertiary' THEN 5
                ELSE 6
            END,
            gid
        LIMIT %s
    """
    params.append(limit)

    data = _execute_geojson(sql, params)
    response = JsonResponse(data)
    response['Access-Control-Allow-Origin'] = '*'
    return response


@require_GET
@cache_page(60 * 60 * 6)  # Cache 6 giờ
def junctions_geojson(request):
    """
    GET /api/gis/junctions/
    Trả về GeoJSON của các điểm giao lộ Hà Nội.
    Query param: limit (mặc định 35000 = toàn bộ)
    """
    limit = min(int(request.GET.get('limit', 35000)), 50000)

    sql = """
        SELECT
            gid,
            id as junction_id,
            ST_AsGeoJSON(geom)::text AS geojson
        FROM hn_dg_junction_projected
        ORDER BY gid
        LIMIT %s
    """

    data = _execute_geojson(sql, [limit])
    response = JsonResponse(data)
    response['Access-Control-Allow-Origin'] = '*'
    return response


@require_GET
def gis_info(request):
    """GET /api/gis/ - Thông tin tổng quan các layer GIS."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM hn_duongbo_projected")
        roads_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM hn_dg_junction_projected")
        junctions_count = cursor.fetchone()[0]
        # Distinct fclass
        cursor.execute("SELECT fclass, COUNT(*) FROM hn_duongbo_projected GROUP BY fclass ORDER BY COUNT(*) DESC")
        fclasses = [{'fclass': r[0], 'count': r[1]} for r in cursor.fetchall()]

    return JsonResponse({
        'layers': {
            'roads': {
                'total': roads_count,
                'endpoint': '/api/gis/roads/',
                'road_types': fclasses
            },
            'junctions': {
                'total': junctions_count,
                'endpoint': '/api/gis/junctions/'
            }
        }
    })

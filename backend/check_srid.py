import django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.db import connection

cursor = connection.cursor()

# Check SRID
cursor.execute("SELECT ST_SRID(geom), count(*) FROM hn_duongbo_projected GROUP BY ST_SRID(geom)")
print("Roads SRIDs:", cursor.fetchall())

cursor.execute("SELECT ST_SRID(geom), count(*) FROM hn_dg_junction_projected GROUP BY ST_SRID(geom)")
print("Junctions SRIDs:", cursor.fetchall())

# Test ST_AsGeoJSON without transform
try:
    cursor.execute("SELECT ST_AsGeoJSON(geom) FROM hn_duongbo_projected LIMIT 1")
    row = cursor.fetchone()
    print("Direct GeoJSON (no transform) OK:", row[0][:80] if row else None)
except Exception as e:
    print("Direct error:", e)

# Test with SetSRID to 32648 (UTM 48N - common for Vietnam projected)
try:
    cursor.execute("SELECT ST_AsGeoJSON(ST_Transform(ST_SetSRID(geom, 32648), 4326)) FROM hn_duongbo_projected LIMIT 1")
    row = cursor.fetchone()
    print("SetSRID 32648 OK:", row[0][:80] if row else None)
except Exception as e:
    print("32648 error:", e)

# Check proj info
try:
    cursor.execute("SELECT Find_SRID('public', 'hn_duongbo_projected', 'geom')")
    print("Find_SRID:", cursor.fetchone())
except Exception as e:
    print("Find_SRID error:", e)

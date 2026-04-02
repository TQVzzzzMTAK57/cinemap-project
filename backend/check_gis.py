import django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.db import connection

cursor = connection.cursor()

for tname in ['hn_duongbo_projected', 'hn_dg_junction_projected']:
    print(f'\n=== {tname} ===')
    cursor.execute(f"SELECT column_name, data_type, udt_name FROM information_schema.columns WHERE table_name='{tname}' ORDER BY ordinal_position")
    for col in cursor.fetchall():
        print(f'  {col[0]}: {col[1]} ({col[2]})')
    cursor.execute(f'SELECT COUNT(*) FROM "{tname}"')
    print(f'  Total rows: {cursor.fetchone()[0]}')
    
    # Get first row sample (non-geometry cols)
    cursor.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name='{tname}' AND data_type != 'USER-DEFINED' LIMIT 5")
    text_cols = [r[0] for r in cursor.fetchall()]
    if text_cols:
        cols_str = ', '.join(f'"{c}"' for c in text_cols[:5])
        cursor.execute(f'SELECT {cols_str} FROM "{tname}" LIMIT 2')
        rows = cursor.fetchall()
        print(f'  Sample ({", ".join(text_cols[:5])}):')
        for r in rows:
            print(f'    {r}')

    # Check geometry type
    cursor.execute(f"SELECT GeometryType(geom) FROM \"{tname}\" LIMIT 1")
    try:
        gtype = cursor.fetchone()
        print(f'  Geometry type: {gtype[0] if gtype else "N/A"}')
    except Exception as e:
        print(f'  Geometry check error: {e}')

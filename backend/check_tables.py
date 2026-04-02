import django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.db import connection

cursor = connection.cursor()
cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name")
tables = cursor.fetchall()
print('=== Tables in cinemap DB ===')
for t in tables:
    print(' -', t[0])

# Check roads/junctions tables specifically
for name in ['roads', 'junctions', 'gis_roads', 'gis_junctions', 'road', 'junction']:
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_name=%s", [name])
    if cursor.fetchone():
        print(f'\n[FOUND] Table: {name}')
        cursor.execute(f'SELECT column_name, data_type FROM information_schema.columns WHERE table_name=%s', [name])
        for col in cursor.fetchall():
            print(f'   {col[0]}: {col[1]}')
        cursor.execute(f'SELECT COUNT(*) FROM "{name}"')
        print(f'   Row count: {cursor.fetchone()[0]}')

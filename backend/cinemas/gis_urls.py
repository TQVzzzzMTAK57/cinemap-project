from django.urls import path
from . import gis_views

urlpatterns = [
    path('', gis_views.gis_info, name='gis-info'),
    path('roads/', gis_views.roads_geojson, name='gis-roads'),
    path('junctions/', gis_views.junctions_geojson, name='gis-junctions'),
]

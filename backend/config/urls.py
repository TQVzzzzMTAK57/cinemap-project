from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('cinemas.urls')),
    path('api/', include('users.urls')),
    path('api/gis/', include('cinemas.gis_urls')),
]

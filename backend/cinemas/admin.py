from django.contrib import admin
from .models import Brand, Cinema, Amenity, CinemaAmenity, ScreenRoom, Movie, Showtime


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'hex_color', 'hotline', 'cinema_count_display']
    search_fields = ['name']

    def cinema_count_display(self, obj):
        return obj.cinemas.count()
    cinema_count_display.short_description = 'Số rạp'


class CinemaAmenityInline(admin.TabularInline):
    model = CinemaAmenity
    extra = 1
    autocomplete_fields = ['amenity']


class ScreenRoomInline(admin.TabularInline):
    model = ScreenRoom
    extra = 2


@admin.register(Cinema)
class CinemaAdmin(admin.ModelAdmin):
    list_display = ['name', 'brand', 'district', 'rating', 'is_active']
    list_filter = ['brand', 'district', 'is_active']
    search_fields = ['name', 'address', 'district']
    list_select_related = ['brand']
    inlines = [CinemaAmenityInline, ScreenRoomInline]
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('brand', 'name', 'address', 'district', 'image', 'rating', 'phone', 'is_active')
        }),
        ('Vị trí', {
            'fields': ('lat', 'lng')
        }),
        ('Giờ hoạt động', {
            'fields': ('open_time', 'close_time')
        }),
    )


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'category']
    list_filter = ['category']
    search_fields = ['name']


@admin.register(ScreenRoom)
class ScreenRoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'cinema', 'room_type', 'capacity', 'is_active']
    list_filter = ['cinema__brand', 'room_type', 'is_active']
    search_fields = ['name', 'cinema__name']
    list_select_related = ['cinema']


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['title', 'genre_display', 'status', 'rating', 'duration_minutes', 'is_3d', 'release_date']
    list_filter = ['status', 'genre', 'is_3d', 'age_rating']
    search_fields = ['title', 'original_title', 'director']
    date_hierarchy = 'release_date'


@admin.register(Showtime)
class ShowtimeAdmin(admin.ModelAdmin):
    list_display = ['movie', 'cinema', 'room', 'show_date', 'show_time', 'price_display', 'available_seats']
    list_filter = ['cinema', 'movie', 'show_date', 'is_active']
    search_fields = ['movie__title', 'cinema__name']
    list_select_related = ['movie', 'cinema', 'room']
    date_hierarchy = 'show_date'

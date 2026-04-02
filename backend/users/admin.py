from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, FavoriteCinema, BookingHistory


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'full_name', 'role', 'is_active', 'is_verified', 'date_joined']
    list_filter = ['role', 'is_active', 'is_verified', 'is_superuser']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone']
    ordering = ['-date_joined']
    fieldsets = (
        ('Đăng nhập', {'fields': ('email', 'username', 'password')}),
        ('Thông tin cá nhân', {'fields': ('first_name', 'last_name', 'phone', 'date_of_birth', 'avatar')}),
        ('Quyền hạn', {'fields': ('role', 'is_active', 'is_verified', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Thời gian', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2', 'role'),
        }),
    )
    readonly_fields = ['date_joined', 'last_login']


@admin.register(FavoriteCinema)
class FavoriteCinemaAdmin(admin.ModelAdmin):
    list_display = ['user', 'cinema', 'created_at']
    list_filter = ['cinema__brand']
    search_fields = ['user__email', 'cinema__name']


@admin.register(BookingHistory)
class BookingHistoryAdmin(admin.ModelAdmin):
    list_display = ['booking_code', 'user', 'cinema', 'movie_title', 'show_date', 'ticket_count', 'total_price_display', 'status']
    list_filter = ['status', 'show_date', 'cinema__brand']
    search_fields = ['booking_code', 'user__email', 'movie_title']
    date_hierarchy = 'show_date'
    readonly_fields = ['booking_code', 'created_at']

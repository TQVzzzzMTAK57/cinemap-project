from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('auth/register/', views.RegisterView.as_view(), name='auth-register'),
    path('auth/login/', views.LoginView.as_view(), name='auth-login'),
    path('auth/logout/', views.LogoutView.as_view(), name='auth-logout'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('auth/me/', views.MyProfileView.as_view(), name='auth-me'),
    path('auth/change-password/', views.ChangePasswordView.as_view(), name='auth-change-password'),

    # Favorites
    path('auth/favorites/', views.FavoritesView.as_view(), name='auth-favorites'),
    path('auth/favorites/<int:cinema_id>/toggle/', views.ToggleFavoriteView.as_view(), name='auth-toggle-favorite'),

    # Booking
    path('auth/bookings/', views.BookingHistoryView.as_view(), name='auth-bookings'),
    path('auth/bookings/create/', views.CreateBookingView.as_view(), name='auth-create-booking'),

    # Admin - Users
    path('admin-api/users/', views.AdminUserListView.as_view(), name='admin-users'),
    path('admin-api/users/<int:pk>/', views.AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('admin-api/users/<int:pk>/reset-password/', views.AdminUserResetPasswordView.as_view(), name='admin-user-reset-pw'),
    path('admin-api/users/<int:pk>/toggle/', views.AdminUserToggleActiveView.as_view(), name='admin-user-toggle'),
    path('admin-api/stats/', views.AdminStatsView.as_view(), name='admin-stats'),
]

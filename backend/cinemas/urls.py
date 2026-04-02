from django.urls import path
from . import views

urlpatterns = [
    # Brands (public read)
    path('brands/', views.BrandListView.as_view(), name='brand-list'),

    # Amenities (public read)
    path('amenities/', views.AmenityListView.as_view(), name='amenity-list'),

    # Cinemas (public read)
    path('cinemas/', views.CinemaListView.as_view(), name='cinema-list'),
    path('cinemas/near/', views.near_cinemas_view, name='cinema-near'),
    path('cinemas/<int:pk>/', views.CinemaDetailView.as_view(), name='cinema-detail'),
    path('cinemas/<int:cinema_id>/showtimes/', views.CinemaShowtimesView.as_view(), name='cinema-showtimes'),

    # Movies (public read)
    path('movies/', views.MovieListView.as_view(), name='movie-list'),
    path('movies/<int:pk>/', views.MovieDetailView.as_view(), name='movie-detail'),
    path('movies/<int:movie_id>/showtimes/', views.MovieShowtimesView.as_view(), name='movie-showtimes'),

    # Search & Stats (public)
    path('search/', views.search_view, name='search'),
    path('stats/', views.stats_view, name='stats'),

    # ---- ADMIN CRUD - Cinemas ----
    path('admin/cinemas/', views.AdminCinemaListView.as_view(), name='admin-cinema-list'),
    path('admin/cinemas/<int:pk>/', views.AdminCinemaDetailView.as_view(), name='admin-cinema-detail'),
    path('admin/cinemas/<int:pk>/toggle/', views.AdminCinemaToggleView.as_view(), name='admin-cinema-toggle'),
    path('admin/cinemas/<int:cinema_id>/rooms/', views.AdminRoomListView.as_view(), name='admin-room-list'),
    path('admin/rooms/<int:pk>/', views.AdminRoomDetailView.as_view(), name='admin-room-detail'),
    path('admin/brands/', views.BrandCreateView.as_view(), name='admin-brand-create'),
    path('admin/brands/<int:pk>/', views.BrandDetailAdminView.as_view(), name='admin-brand-detail'),

    # ---- ADMIN CRUD - Movies ----
    path('admin/movies/', views.AdminMovieListView.as_view(), name='admin-movie-list'),
    path('admin/movies/<int:pk>/', views.AdminMovieDetailView.as_view(), name='admin-movie-detail'),

    # ---- ADMIN CRUD - Showtimes ----
    path('admin/showtimes/', views.AdminShowtimeListView.as_view(), name='admin-showtime-list'),
    path('admin/showtimes/bulk/', views.AdminShowtimeBulkView.as_view(), name='admin-showtime-bulk'),
    path('admin/showtimes/<int:pk>/', views.AdminShowtimeDetailView.as_view(), name='admin-showtime-detail'),
]

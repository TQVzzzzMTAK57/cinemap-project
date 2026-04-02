from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Avg, Q
from datetime import date
import math

from .models import Brand, Cinema, Amenity, Movie, Showtime, ScreenRoom, CinemaAmenity
from .serializers import (
    BrandSerializer,
    AmenitySerializer,
    CinemaListSerializer,
    CinemaDetailSerializer,
    CinemaWriteSerializer,
    ScreenRoomSerializer,
    ScreenRoomWriteSerializer,
    MovieBriefSerializer,
    MovieDetailSerializer,
    ShowtimeSerializer,
)


# ============ PERMISSION HELPER ============
def is_admin_user(request):
    """Kiem tra user co phai admin khong"""
    return request.user and request.user.is_authenticated and (
        getattr(request.user, 'role', None) == 'admin' or
        request.user.is_staff or
        request.user.is_superuser
    )


# ============================================================
# BRAND endpoints
# ============================================================
class BrandListView(generics.ListAPIView):
    """GET /api/brands/"""
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer


class BrandCreateView(APIView):
    """POST /api/admin/brands/ - Tao thuong hieu moi (Admin only)"""
    def post(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Khong co quyen truy cap'}, status=status.HTTP_403_FORBIDDEN)
        serializer = BrandSerializer(data=request.data)
        if serializer.is_valid():
            # BrandSerializer la read-only, tao truc tiep
            brand = Brand.objects.create(
                name=request.data.get('name', ''),
                color_class=request.data.get('color_class', 'bg-gray-600'),
                hex_color=request.data.get('hex_color', '#6b7280'),
                hotline=request.data.get('hotline', ''),
                website=request.data.get('website', ''),
                logo=request.data.get('logo', ''),
            )
            return Response(BrandSerializer(brand).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BrandDetailAdminView(APIView):
    """PUT/DELETE /api/admin/brands/<id>/ (Admin only)"""
    def put(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Khong co quyen truy cap'}, status=status.HTTP_403_FORBIDDEN)
        try:
            brand = Brand.objects.get(pk=pk)
        except Brand.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        for field in ['name', 'color_class', 'hex_color', 'hotline', 'website', 'logo']:
            if field in request.data:
                setattr(brand, field, request.data[field])
        brand.save()
        return Response(BrandSerializer(brand).data)

    def delete(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Khong co quyen truy cap'}, status=status.HTTP_403_FORBIDDEN)
        try:
            brand = Brand.objects.get(pk=pk)
        except Brand.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        if brand.cinemas.exists():
            return Response({'error': f'Khong the xoa: con {brand.cinemas.count()} rap dang su dung brand nay'}, status=400)
        brand.delete()
        return Response({'message': 'Da xoa brand thanh cong'}, status=204)


# ============================================================
# AMENITY endpoints
# ============================================================
class AmenityListView(generics.ListAPIView):
    """GET /api/amenities/"""
    queryset = Amenity.objects.all()
    serializer_class = AmenitySerializer


# ============================================================
# CINEMA endpoints - READ
# ============================================================
class CinemaListView(generics.ListAPIView):
    """GET /api/cinemas/"""
    serializer_class = CinemaListSerializer

    def get_queryset(self):
        qs = Cinema.objects.select_related('brand').prefetch_related(
            'cinemaamenity_set__amenity'
        ).filter(is_active=True)

        brand = self.request.query_params.get('brand')
        if brand:
            qs = qs.filter(brand__name__iexact=brand)

        district = self.request.query_params.get('district')
        if district:
            qs = qs.filter(district__icontains=district)

        amenity = self.request.query_params.get('amenity')
        if amenity:
            qs = qs.filter(cinemaamenity_set__amenity__name__iexact=amenity)

        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(name__icontains=search) | Q(address__icontains=search)
            )

        return qs.distinct()


class CinemaDetailView(generics.RetrieveAPIView):
    """GET /api/cinemas/<id>/"""
    serializer_class = CinemaDetailSerializer

    def get_queryset(self):
        return Cinema.objects.select_related('brand').prefetch_related(
            'cinemaamenity_set__amenity',
            'rooms'
        )


# ============================================================
# CINEMA ADMIN CRUD - Quan ly rap (Admin only)
# ============================================================
class AdminCinemaListView(APIView):
    """GET /api/admin/cinemas/ - Tat ca rap (ca inactive, cho admin)"""
    def get(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        qs = Cinema.objects.select_related('brand').prefetch_related(
            'cinemaamenity_set__amenity', 'rooms'
        ).order_by('brand__name', 'name')

        # Support search
        search = request.query_params.get('search', '')
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(address__icontains=search) | Q(district__icontains=search))

        # Support brand filter
        brand_id = request.query_params.get('brand_id')
        if brand_id:
            qs = qs.filter(brand_id=brand_id)

        # Support active filter
        active = request.query_params.get('active')
        if active == '1':
            qs = qs.filter(is_active=True)
        elif active == '0':
            qs = qs.filter(is_active=False)

        serializer = CinemaDetailSerializer(qs, many=True)
        return Response({
            'count': qs.count(),
            'results': serializer.data,
        })

    def post(self, request):
        """POST /api/admin/cinemas/ - Tao rap moi"""
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        serializer = CinemaWriteSerializer(data=request.data)
        if serializer.is_valid():
            cinema = serializer.save()
            # Tra ve du lieu day du
            return Response(
                CinemaDetailSerializer(cinema).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminCinemaDetailView(APIView):
    """GET/PUT/DELETE /api/admin/cinemas/<id>/"""

    def _get_cinema(self, pk):
        try:
            return Cinema.objects.select_related('brand').prefetch_related(
                'cinemaamenity_set__amenity', 'rooms'
            ).get(pk=pk)
        except Cinema.DoesNotExist:
            return None

    def get(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        cinema = self._get_cinema(pk)
        if not cinema:
            return Response({'error': 'Khong tim thay rap'}, status=404)
        return Response(CinemaDetailSerializer(cinema).data)

    def put(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        cinema = self._get_cinema(pk)
        if not cinema:
            return Response({'error': 'Khong tim thay rap'}, status=404)
        serializer = CinemaWriteSerializer(cinema, data=request.data, partial=True)
        if serializer.is_valid():
            cinema = serializer.save()
            return Response(CinemaDetailSerializer(cinema).data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        cinema = self._get_cinema(pk)
        if not cinema:
            return Response({'error': 'Khong tim thay rap'}, status=404)
        name = cinema.name
        cinema.delete()
        return Response({'message': f'Da xoa "{name}" thanh cong'}, status=200)


class AdminCinemaToggleView(APIView):
    """POST /api/admin/cinemas/<id>/toggle/ - Bat/tat trang thai hoat dong"""
    def post(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        try:
            cinema = Cinema.objects.get(pk=pk)
        except Cinema.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        cinema.is_active = not cinema.is_active
        cinema.save()
        return Response({
            'id': cinema.id,
            'is_active': cinema.is_active,
            'message': f'{"Kich hoat" if cinema.is_active else "Vo hieu hoa"} rap "{cinema.name}" thanh cong'
        })


# ============================================================
# SCREEN ROOM ADMIN CRUD
# ============================================================
class AdminRoomListView(APIView):
    """GET/POST /api/admin/cinemas/<cinema_id>/rooms/"""
    def get(self, request, cinema_id):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        rooms = ScreenRoom.objects.filter(cinema_id=cinema_id).order_by('name')
        return Response(ScreenRoomSerializer(rooms, many=True).data)

    def post(self, request, cinema_id):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        data = {**request.data, 'cinema': cinema_id}
        serializer = ScreenRoomWriteSerializer(data=data)
        if serializer.is_valid():
            room = serializer.save()
            return Response(ScreenRoomSerializer(room).data, status=201)
        return Response(serializer.errors, status=400)


class AdminRoomDetailView(APIView):
    """PUT/DELETE /api/admin/rooms/<id>/"""
    def put(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        try:
            room = ScreenRoom.objects.get(pk=pk)
        except ScreenRoom.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        serializer = ScreenRoomWriteSerializer(room, data=request.data, partial=True)
        if serializer.is_valid():
            room = serializer.save()
            return Response(ScreenRoomSerializer(room).data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        try:
            room = ScreenRoom.objects.get(pk=pk)
        except ScreenRoom.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        room.delete()
        return Response({'message': 'Da xoa phong chieu'}, status=200)


# ============================================================
# MOVIE endpoints
# ============================================================
class MovieListView(generics.ListAPIView):
    """GET /api/movies/"""
    serializer_class = MovieBriefSerializer

    def get_queryset(self):
        qs = Movie.objects.all()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        else:
            qs = qs.filter(status__in=['now_showing', 'coming_soon'])

        genre = self.request.query_params.get('genre')
        if genre:
            qs = qs.filter(genre=genre)

        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(original_title__icontains=search))

        return qs.order_by('-release_date')


class MovieDetailView(generics.RetrieveAPIView):
    """GET /api/movies/<id>/"""
    queryset = Movie.objects.all()
    serializer_class = MovieDetailSerializer


# ============================================================
# SHOWTIME endpoints
# ============================================================
class CinemaShowtimesView(generics.ListAPIView):
    """GET /api/cinemas/<cinema_id>/showtimes/?date=YYYY-MM-DD"""
    serializer_class = ShowtimeSerializer

    def get_queryset(self):
        cinema_id = self.kwargs['cinema_id']
        date_str = self.request.query_params.get('date')
        try:
            show_date = date.fromisoformat(date_str) if date_str else date.today()
        except ValueError:
            show_date = date.today()

        return Showtime.objects.filter(
            cinema_id=cinema_id,
            show_date=show_date,
            is_active=True
        ).select_related('movie', 'room').order_by('movie__title', 'show_time')


class MovieShowtimesView(generics.ListAPIView):
    """GET /api/movies/<movie_id>/showtimes/?date=YYYY-MM-DD"""
    serializer_class = ShowtimeSerializer

    def get_queryset(self):
        movie_id = self.kwargs['movie_id']
        date_str = self.request.query_params.get('date')
        try:
            show_date = date.fromisoformat(date_str) if date_str else date.today()
        except ValueError:
            show_date = date.today()

        return Showtime.objects.filter(
            movie_id=movie_id,
            show_date=show_date,
            is_active=True
        ).select_related('cinema', 'room').order_by('cinema__name', 'show_time')


# ============================================================
# SEARCH endpoint
# ============================================================
@api_view(['GET'])
def search_view(request):
    """GET /api/search/?q=keyword"""
    q = request.query_params.get('q', '').strip()
    if not q or len(q) < 2:
        return Response({'cinemas': [], 'movies': []})

    cinemas = Cinema.objects.select_related('brand').filter(
        is_active=True
    ).filter(
        Q(name__icontains=q) | Q(address__icontains=q) | Q(district__icontains=q)
    )[:8]

    movies = Movie.objects.filter(
        status__in=['now_showing', 'coming_soon']
    ).filter(
        Q(title__icontains=q) | Q(original_title__icontains=q) | Q(director__icontains=q)
    )[:5]

    return Response({
        'cinemas': CinemaListSerializer(cinemas, many=True).data,
        'movies': MovieBriefSerializer(movies, many=True).data,
    })


# ============================================================
# STATS endpoint
# ============================================================
@api_view(['GET'])
def stats_view(request):
    """GET /api/stats/"""
    today = date.today()
    return Response({
        'total_cinemas': Cinema.objects.filter(is_active=True).count(),
        'total_brands': Brand.objects.count(),
        'total_movies_showing': Movie.objects.filter(status='now_showing').count(),
        'total_movies_coming': Movie.objects.filter(status='coming_soon').count(),
        'total_showtimes_today': Showtime.objects.filter(
            show_date=today, is_active=True
        ).count(),
        'average_rating': round(
            Cinema.objects.filter(is_active=True).aggregate(avg=Avg('rating'))['avg'] or 0, 1
        ),
        'brands': BrandSerializer(Brand.objects.annotate(
            cinema_count=Count('cinemas', filter=Q(cinemas__is_active=True))
        ).all(), many=True).data,
        'genres': list(Movie.objects.filter(
            status__in=['now_showing', 'coming_soon']
        ).values('genre').distinct()),
    })


# ============================================================
# NEAR ME endpoint
# ============================================================
@api_view(['GET'])
def near_cinemas_view(request):
    """GET /api/cinemas/near/?lat=...&lng=...&radius=5"""
    try:
        lat = float(request.query_params.get('lat', 0))
        lng = float(request.query_params.get('lng', 0))
        radius = float(request.query_params.get('radius', 5))
    except (ValueError, TypeError):
        return Response({'error': 'Toa do khong hop le'}, status=400)

    cinemas_data = []
    for c in Cinema.objects.select_related('brand').prefetch_related(
        'cinemaamenity_set__amenity'
    ).filter(is_active=True):
        R = 6371
        dlat = math.radians(c.lat - lat)
        dlng = math.radians(c.lng - lng)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat)) * math.cos(math.radians(c.lat)) * math.sin(dlng/2)**2
        dist = R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        if dist <= radius:
            cinemas_data.append((dist, c))

    cinemas_data.sort(key=lambda x: x[0])
    cinemas = [c for _, c in cinemas_data[:10]]
    result = CinemaListSerializer(cinemas, many=True).data
    for i, item in enumerate(result):
        item['distance'] = round(cinemas_data[i][0], 2)
    return Response(result)


# ============================================================
# ADMIN - MOVIE CRUD
# ============================================================
from .serializers import MovieWriteSerializer, ShowtimeWriteSerializer, ShowtimeAdminSerializer

class AdminMovieListView(APIView):
    def get(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        qs = Movie.objects.all().order_by('-release_date', 'title')
        search = request.query_params.get('search', '')
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(director__icontains=search))
        status_f = request.query_params.get('status')
        if status_f:
            qs = qs.filter(status=status_f)
        genre_f = request.query_params.get('genre')
        if genre_f:
            qs = qs.filter(genre=genre_f)
        return Response({'count': qs.count(), 'results': MovieDetailSerializer(qs, many=True).data})

    def post(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        serializer = MovieWriteSerializer(data=request.data)
        if serializer.is_valid():
            movie = serializer.save()
            return Response(MovieDetailSerializer(movie).data, status=201)
        return Response(serializer.errors, status=400)


class AdminMovieDetailView(APIView):
    def _get(self, pk):
        try:
            return Movie.objects.get(pk=pk)
        except Movie.DoesNotExist:
            return None

    def get(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        movie = self._get(pk)
        if not movie:
            return Response({'error': 'Khong tim thay phim'}, status=404)
        return Response(MovieDetailSerializer(movie).data)

    def put(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        movie = self._get(pk)
        if not movie:
            return Response({'error': 'Khong tim thay phim'}, status=404)
        serializer = MovieWriteSerializer(movie, data=request.data, partial=True)
        if serializer.is_valid():
            movie = serializer.save()
            return Response(MovieDetailSerializer(movie).data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        movie = self._get(pk)
        if not movie:
            return Response({'error': 'Khong tim thay phim'}, status=404)
        title = movie.title
        movie.delete()
        return Response({'message': f'Da xoa phim "{title}"'})


# ============================================================
# ADMIN - SHOWTIME CRUD
# ============================================================
class AdminShowtimeListView(APIView):
    def get(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        qs = Showtime.objects.select_related('cinema', 'movie', 'room').order_by('-show_date', 'show_time')
        cinema_id = request.query_params.get('cinema_id')
        if cinema_id:
            qs = qs.filter(cinema_id=cinema_id)
        movie_id = request.query_params.get('movie_id')
        if movie_id:
            qs = qs.filter(movie_id=movie_id)
        date_f = request.query_params.get('date')
        if date_f:
            qs = qs.filter(show_date=date_f)
        return Response({'count': qs.count(), 'results': ShowtimeAdminSerializer(qs[:100], many=True).data})

    def post(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        serializer = ShowtimeWriteSerializer(data=request.data)
        if serializer.is_valid():
            showtime = serializer.save()
            return Response(ShowtimeAdminSerializer(showtime).data, status=201)
        return Response(serializer.errors, status=400)


class AdminShowtimeDetailView(APIView):
    def put(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        try:
            st = Showtime.objects.get(pk=pk)
        except Showtime.DoesNotExist:
            return Response({'error': 'Khong tim thay su?t chi?u'}, status=404)
        serializer = ShowtimeWriteSerializer(st, data=request.data, partial=True)
        if serializer.is_valid():
            st = serializer.save()
            return Response(ShowtimeAdminSerializer(st).data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        try:
            st = Showtime.objects.get(pk=pk)
        except Showtime.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        st.delete()
        return Response({'message': 'Da xoa suat chieu'})


# Bulk create showtimes for a cinema+movie across multiple dates/times
class AdminShowtimeBulkView(APIView):
    def post(self, request):
        if not is_admin_user(request):
            return Response({'error': 'Admin only'}, status=403)
        cinema_id = request.data.get('cinema')
        movie_id = request.data.get('movie')
        room_id = request.data.get('room')
        dates = request.data.get('dates', [])
        times = request.data.get('times', [])
        price = request.data.get('price', 90000)
        available_seats = request.data.get('available_seats', 100)

        if not cinema_id or not movie_id or not dates or not times:
            return Response({'error': 'Thieu cinema, movie, dates hoac times'}, status=400)

        created, skipped = 0, 0
        for d in dates:
            for t in times:
                try:
                    _, c = Showtime.objects.get_or_create(
                        cinema_id=cinema_id, movie_id=movie_id,
                        room_id=room_id if room_id else None,
                        show_date=d, show_time=t,
                        defaults={'price': price, 'available_seats': available_seats, 'is_active': True}
                    )
                    if c:
                        created += 1
                    else:
                        skipped += 1
                except Exception:
                    skipped += 1

        return Response({'message': f'Tao {created} suat chieu, bo qua {skipped} trung lap', 'created': created, 'skipped': skipped})

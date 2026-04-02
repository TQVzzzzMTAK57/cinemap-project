from rest_framework import serializers
from .models import Brand, Cinema, Amenity, CinemaAmenity, ScreenRoom, Movie, Showtime


# ============================================================
# BRAND
# ============================================================
class BrandSerializer(serializers.ModelSerializer):
    cinema_count = serializers.SerializerMethodField()

    class Meta:
        model = Brand
        fields = ['id', 'name', 'color_class', 'hex_color', 'hotline', 'website', 'logo', 'cinema_count']

    def get_cinema_count(self, obj):
        return obj.cinemas.filter(is_active=True).count()


# ============================================================
# AMENITY
# ============================================================
class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ['id', 'name', 'icon', 'category', 'description']


# ============================================================
# CINEMA AMENITY (cho nested)
# ============================================================
class CinemaAmenitySerializer(serializers.ModelSerializer):
    amenity = AmenitySerializer(read_only=True)

    class Meta:
        model = CinemaAmenity
        fields = ['amenity', 'is_premium']


# ============================================================
# SCREEN ROOM
# ============================================================
class ScreenRoomSerializer(serializers.ModelSerializer):
    room_type_display = serializers.CharField(source='get_room_type_display', read_only=True)

    class Meta:
        model = ScreenRoom
        fields = ['id', 'name', 'room_type', 'room_type_display', 'capacity', 'is_active']


# ============================================================
# MOVIE - rut gon cho list trong showtime
# ============================================================
class MovieBriefSerializer(serializers.ModelSerializer):
    duration_display = serializers.ReadOnlyField()
    genre_display = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Movie
        fields = [
            'id', 'title', 'original_title', 'genre', 'genre_display',
            'duration_minutes', 'duration_display', 'rating', 'review_count',
            'status', 'status_display', 'poster', 'is_3d', 'age_rating',
            'release_date'
        ]


# ============================================================
# MOVIE - day du
# ============================================================
class MovieDetailSerializer(serializers.ModelSerializer):
    duration_display = serializers.ReadOnlyField()
    genre_display = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Movie
        fields = [
            'id', 'title', 'original_title', 'genre', 'genre_display',
            'duration_minutes', 'duration_display', 'rating', 'review_count',
            'status', 'status_display', 'poster', 'trailer_url', 'description',
            'release_date', 'end_date', 'is_3d', 'age_rating', 'director', 'cast'
        ]


# ============================================================
# SHOWTIME
# ============================================================
class ShowtimeSerializer(serializers.ModelSerializer):
    movie = MovieBriefSerializer(read_only=True)
    room = ScreenRoomSerializer(read_only=True)
    price_display = serializers.ReadOnlyField()

    class Meta:
        model = Showtime
        fields = [
            'id', 'movie', 'room', 'show_date', 'show_time',
            'price', 'price_display', 'available_seats', 'is_active'
        ]


# ============================================================
# CINEMA - Rut gon cho danh sach ban do
# ============================================================
class CinemaListSerializer(serializers.ModelSerializer):
    coords = serializers.ReadOnlyField()
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    brand_color = serializers.CharField(source='brand.color_class', read_only=True)
    brand_hex = serializers.CharField(source='brand.hex_color', read_only=True)
    amenities = serializers.SerializerMethodField()

    class Meta:
        model = Cinema
        fields = [
            'id', 'name', 'address', 'district', 'lat', 'lng', 'coords',
            'rating', 'image', 'phone', 'is_active',
            'brand_name', 'brand_color', 'brand_hex',
            'amenities',
            'open_time', 'close_time',
        ]

    def get_amenities(self, obj):
        ca = obj.cinemaamenity_set.select_related('amenity').all()
        return [
            {
                'id': ca_item.amenity.id,
                'name': ca_item.amenity.name,
                'icon': ca_item.amenity.icon,
                'category': ca_item.amenity.category,
                'is_premium': ca_item.is_premium
            }
            for ca_item in ca
        ]


# ============================================================
# CINEMA - Chi tiet day du
# ============================================================
class CinemaDetailSerializer(serializers.ModelSerializer):
    coords = serializers.ReadOnlyField()
    brand = BrandSerializer(read_only=True)
    amenities = CinemaAmenitySerializer(source='cinemaamenity_set', many=True, read_only=True)
    rooms = ScreenRoomSerializer(many=True, read_only=True)
    room_count = serializers.SerializerMethodField()

    class Meta:
        model = Cinema
        fields = [
            'id', 'name', 'address', 'district', 'lat', 'lng', 'coords',
            'rating', 'image', 'phone', 'is_active',
            'brand', 'amenities', 'rooms', 'room_count',
            'open_time', 'close_time',
        ]

    def get_room_count(self, obj):
        return obj.rooms.filter(is_active=True).count()


# ============================================================
# CINEMA WRITE - Tao/Cap nhat rap (Admin CRUD)
# ============================================================
class CinemaWriteSerializer(serializers.ModelSerializer):
    amenity_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = Cinema
        fields = [
            'id', 'brand', 'name', 'address', 'district', 'lat', 'lng',
            'rating', 'image', 'phone', 'open_time', 'close_time', 'is_active',
            'amenity_ids',
        ]

    def validate_lat(self, value):
        if not (8.0 <= value <= 24.0):
            raise serializers.ValidationError('Vi do khong hop le cho Viet Nam (8-24 do N)')
        return value

    def validate_lng(self, value):
        if not (102.0 <= value <= 110.0):
            raise serializers.ValidationError('Kinh do khong hop le cho Viet Nam (102-110 do E)')
        return value

    def validate_rating(self, value):
        if not (1.0 <= value <= 5.0):
            raise serializers.ValidationError('Diem danh gia phai tu 1.0 den 5.0')
        return value

    def create(self, validated_data):
        amenity_ids = validated_data.pop('amenity_ids', [])
        cinema = Cinema.objects.create(**validated_data)
        for aid in amenity_ids:
            try:
                amenity = Amenity.objects.get(id=aid)
                CinemaAmenity.objects.get_or_create(cinema=cinema, amenity=amenity)
            except Amenity.DoesNotExist:
                pass
        return cinema

    def update(self, instance, validated_data):
        amenity_ids = validated_data.pop('amenity_ids', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if amenity_ids is not None:
            CinemaAmenity.objects.filter(cinema=instance).delete()
            for aid in amenity_ids:
                try:
                    amenity = Amenity.objects.get(id=aid)
                    CinemaAmenity.objects.create(cinema=instance, amenity=amenity)
                except Amenity.DoesNotExist:
                    pass
        return instance


# ============================================================
# SCREEN ROOM WRITE - Tao/cap nhat phong chieu
# ============================================================
class ScreenRoomWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScreenRoom
        fields = ['id', 'cinema', 'name', 'room_type', 'capacity', 'is_active']

    def validate_capacity(self, value):
        if value < 10 or value > 1000:
            raise serializers.ValidationError('Suc chua phai tu 10 den 1000 ghe')
        return value


# ============================================================
# MOVIE WRITE - Admin CRUD phim
# ============================================================
class MovieWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = [
            'id', 'title', 'original_title', 'genre', 'duration_minutes',
            'rating', 'review_count', 'status', 'poster', 'trailer_url',
            'description', 'release_date', 'end_date', 'is_3d', 'age_rating',
            'director', 'cast',
        ]


# ============================================================
# SHOWTIME WRITE - Admin CRUD lich chieu
# ============================================================
class ShowtimeWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Showtime
        fields = [
            'id', 'cinema', 'movie', 'room', 'show_date', 'show_time',
            'price', 'available_seats', 'is_active',
        ]

    def validate_price(self, value):
        if not (10000 <= value <= 1000000):
            raise serializers.ValidationError('Gia ve phai tu 10,000 den 1,000,000 VND')
        return value


# ============================================================
# SHOWTIME ADMIN READ
# ============================================================
class ShowtimeAdminSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    movie_poster = serializers.CharField(source='movie.poster', read_only=True)
    cinema_name = serializers.CharField(source='cinema.name', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True, default='')
    room_type = serializers.CharField(source='room.room_type', read_only=True, default='')
    price_display = serializers.ReadOnlyField()
    genre_display = serializers.CharField(source='movie.genre_display', read_only=True)

    class Meta:
        model = Showtime
        fields = [
            'id', 'cinema', 'cinema_name', 'movie', 'movie_title', 'movie_poster',
            'genre_display',
            'room', 'room_name', 'room_type', 'show_date', 'show_time',
            'price', 'price_display', 'available_seats', 'is_active',
        ]

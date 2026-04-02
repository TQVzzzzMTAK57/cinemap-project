from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, FavoriteCinema, BookingHistory
from cinemas.serializers import CinemaListSerializer


# ============================================================
# USER PROFILE
# ============================================================
class UserProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    favorites_count = serializers.SerializerMethodField()
    bookings_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name', 'full_name',
            'role', 'role_display', 'avatar', 'phone', 'date_of_birth',
            'is_verified', 'is_active', 'date_joined',
            'favorites_count', 'bookings_count',
        ]
        read_only_fields = ['id', 'email', 'role', 'is_verified', 'date_joined']

    def get_favorites_count(self, obj):
        return obj.favorites.count()

    def get_bookings_count(self, obj):
        return obj.bookings.count()


# ============================================================
# USER LIST (for admin)
# ============================================================
class UserListSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    bookings_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'full_name', 'role', 'role_display',
            'avatar', 'phone', 'is_active', 'is_verified', 'date_joined', 'bookings_count'
        ]

    def get_bookings_count(self, obj):
        return obj.bookings.count()


# ============================================================
# REGISTER
# ============================================================
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label='Xác nhận mật khẩu')

    class Meta:
        model = User
        fields = ['email', 'username', 'first_name', 'last_name', 'password', 'password2', 'phone']

    def validate_email(self, value):
        if User.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError('Email này đã được đăng ký.')
        return value.lower()

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('Tên người dùng này đã tồn tại.')
        return value

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password2': 'Hai mật khẩu không khớp.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data['username'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            phone=validated_data.get('phone', ''),
            role='user',
        )
        return user


# ============================================================
# LOGIN
# ============================================================
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email', '').lower()
        password = data.get('password', '')

        if not email or not password:
            raise serializers.ValidationError('Email và mật khẩu là bắt buộc.')

        user = authenticate(request=self.context.get('request'), email=email, password=password)

        if not user:
            raise serializers.ValidationError('Email hoặc mật khẩu không đúng.')

        if not user.is_active:
            raise serializers.ValidationError('Tài khoản đã bị vô hiệu hóa.')

        data['user'] = user
        return data


# ============================================================
# CHANGE PASSWORD
# ============================================================
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password2 = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Mật khẩu hiện tại không đúng.')
        return value

    def validate(self, data):
        if data['new_password'] != data['new_password2']:
            raise serializers.ValidationError({'new_password2': 'Hai mật khẩu mới không khớp.'})
        return data

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


# ============================================================
# FAVORITE CINEMA
# ============================================================
class FavoriteCinemaSerializer(serializers.ModelSerializer):
    cinema = CinemaListSerializer(read_only=True)

    class Meta:
        model = FavoriteCinema
        fields = ['id', 'cinema', 'created_at']


# ============================================================
# BOOKING HISTORY
# ============================================================
class BookingHistorySerializer(serializers.ModelSerializer):
    cinema_name = serializers.CharField(source='cinema.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    total_price_display = serializers.ReadOnlyField()

    class Meta:
        model = BookingHistory
        fields = [
            'id', 'booking_code', 'cinema_name', 'movie_title',
            'show_date', 'show_time', 'ticket_count',
            'total_price', 'total_price_display', 'status', 'status_display',
            'created_at',
        ]


class CreateBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingHistory
        fields = ['cinema', 'movie_title', 'show_date', 'show_time', 'ticket_count', 'total_price']

    def create(self, validated_data):
        import random, string
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        validated_data['booking_code'] = code
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

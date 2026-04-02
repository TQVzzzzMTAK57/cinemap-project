from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.db.models import Q
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
import random, string

from .models import User, FavoriteCinema, BookingHistory
from .serializers import (
    UserProfileSerializer, UserListSerializer, RegisterSerializer,
    LoginSerializer, ChangePasswordSerializer,
    FavoriteCinemaSerializer, BookingHistorySerializer, CreateBookingSerializer,
)


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {'refresh': str(refresh), 'access': str(refresh.access_token)}


# ============================================================
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            tokens = get_tokens_for_user(user)
            return Response({'message': 'Dang ky thanh cong!', 'user': UserProfileSerializer(user).data, **tokens}, status=201)
        return Response(serializer.errors, status=400)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            tokens = get_tokens_for_user(user)
            return Response({'message': f'Chao mung, {user.full_name}!', 'user': UserProfileSerializer(user).data, **tokens})
        return Response({'error': serializer.errors.get('non_field_errors', ['Dang nhap that bai'])[0]}, status=400)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        try:
            token = request.data.get('refresh')
            if token:
                RefreshToken(token).blacklist()
        except TokenError:
            pass
        return Response({'message': 'Dang xuat thanh cong!'})


class MyProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)
    def put(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Cap nhat thanh cong!', 'user': serializer.data})
        return Response(serializer.errors, status=400)
    def patch(self, request):
        return self.put(request)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Doi mat khau thanh cong!'})
        return Response(serializer.errors, status=400)


# ============================================================
class FavoritesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        favs = FavoriteCinema.objects.filter(user=request.user).select_related('cinema__brand')
        return Response(FavoriteCinemaSerializer(favs, many=True).data)


class ToggleFavoriteView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request, cinema_id):
        fav, created = FavoriteCinema.objects.get_or_create(user=request.user, cinema_id=cinema_id)
        if not created:
            fav.delete()
            return Response({'action': 'removed', 'message': 'Da xoa khoi yeu thich'})
        return Response({'action': 'added', 'message': 'Da them vao yeu thich'})


# ============================================================
class BookingHistoryView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = BookingHistorySerializer
    def get_queryset(self):
        return BookingHistory.objects.filter(user=self.request.user).select_related('cinema')


class CreateBookingView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        serializer = CreateBookingSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            booking = serializer.save()
            return Response({'message': f'Dat ve thanh cong! Ma: {booking.booking_code}',
                             'booking': BookingHistorySerializer(booking).data}, status=201)
        return Response(serializer.errors, status=400)


# ============================================================
# ADMIN PERMISSION
# ============================================================
class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            getattr(request.user, 'role', None) == 'admin' or request.user.is_superuser
        )


# ============================================================
# ADMIN - USER MANAGEMENT
# ============================================================
class AdminUserListView(APIView):
    """GET /api/admin-api/users/ - List + POST create new user"""
    permission_classes = [IsAdminRole]

    def get(self, request):
        qs = User.objects.all().order_by('-date_joined')
        search = request.query_params.get('search', '')
        if search:
            qs = qs.filter(Q(email__icontains=search) | Q(username__icontains=search) |
                           Q(first_name__icontains=search) | Q(last_name__icontains=search))
        role = request.query_params.get('role')
        if role:
            qs = qs.filter(role=role)
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == 'true')
        return Response({
            'count': qs.count(),
            'results': UserListSerializer(qs, many=True).data
        })

    def post(self, request):
        """Admin tao user moi"""
        data = request.data
        email = data.get('email', '').strip().lower()
        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not email or not username or not password:
            return Response({'error': 'Thieu email, username hoac mat khau'}, status=400)
        if User.objects.filter(email=email).exists():
            return Response({'error': 'Email da ton tai'}, status=400)
        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username da ton tai'}, status=400)

        try:
            validate_password(password)
        except ValidationError as e:
            return Response({'error': str(e.messages[0])}, status=400)

        user = User.objects.create_user(
            email=email, username=username, password=password,
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            role=data.get('role', 'user'),
            phone=data.get('phone', ''),
            is_active=data.get('is_active', True),
            is_verified=data.get('is_verified', False),
        )
        return Response({'message': 'Tao user thanh cong!', 'user': UserListSerializer(user).data}, status=201)


class AdminUserDetailView(APIView):
    """GET|PUT|DELETE /api/admin-api/users/<id>/"""
    permission_classes = [IsAdminRole]

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except User.DoesNotExist:
            return None

    def get(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response({'error': 'Khong tim thay user'}, status=404)
        return Response(UserListSerializer(user).data)

    def put(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response({'error': 'Khong tim thay user'}, status=404)
        allowed_fields = ['role', 'is_active', 'is_verified', 'first_name', 'last_name', 'phone']
        for field, value in request.data.items():
            if field in allowed_fields:
                setattr(user, field, value)
        user.save()
        return Response({'message': 'Cap nhat thanh cong!', 'user': UserListSerializer(user).data})

    def delete(self, request, pk):
        if str(request.user.pk) == str(pk):
            return Response({'error': 'Khong the xoa tai khoan chinh minh'}, status=400)
        user = self.get_object(pk)
        if not user:
            return Response({'error': 'Khong tim thay user'}, status=404)
        if user.is_superuser:
            return Response({'error': 'Khong the xoa superuser'}, status=400)
        name = user.email
        user.delete()
        return Response({'message': f'Da xoa "{name}" thanh cong!'})


class AdminUserResetPasswordView(APIView):
    """POST /api/admin-api/users/<id>/reset-password/"""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'error': 'Khong tim thay user'}, status=404)

        new_password = request.data.get('new_password', '')
        if not new_password:
            # Auto-generate 10-char password
            chars = string.ascii_letters + string.digits + '!@#$'
            new_password = 'Auto@' + ''.join(random.choices(string.ascii_letters + string.digits, k=8))

        try:
            validate_password(new_password, user)
        except ValidationError as e:
            return Response({'error': str(e.messages[0])}, status=400)

        user.set_password(new_password)
        user.save()
        return Response({
            'message': f'Da reset mat khau cho {user.email}',
            'new_password': new_password  # Tra ve de admin copy
        })


class AdminUserToggleActiveView(APIView):
    """POST /api/admin-api/users/<id>/toggle/"""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        if str(request.user.pk) == str(pk):
            return Response({'error': 'Khong the khoa chinh minh'}, status=400)
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'error': 'Khong tim thay'}, status=404)
        user.is_active = not user.is_active
        user.save()
        return Response({
            'id': user.id, 'is_active': user.is_active,
            'message': f'{"Kich hoat" if user.is_active else "Khoa"} tai khoan thanh cong'
        })


class AdminStatsView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        from cinemas.models import Cinema, Movie, Showtime
        from datetime import date
        return Response({
            'users': {
                'total': User.objects.count(),
                'active': User.objects.filter(is_active=True).count(),
                'admin': User.objects.filter(role='admin').count(),
                'staff': User.objects.filter(role='staff').count(),
                'regular': User.objects.filter(role='user').count(),
                'new_today': User.objects.filter(date_joined__date=date.today()).count(),
            },
            'cinemas': {'total': Cinema.objects.filter(is_active=True).count()},
            'movies': {
                'now_showing': Movie.objects.filter(status='now_showing').count(),
                'coming_soon': Movie.objects.filter(status='coming_soon').count(),
            },
            'bookings': {
                'total': BookingHistory.objects.count(),
                'today': BookingHistory.objects.filter(created_at__date=date.today()).count(),
                'confirmed': BookingHistory.objects.filter(status='confirmed').count(),
            }
        })

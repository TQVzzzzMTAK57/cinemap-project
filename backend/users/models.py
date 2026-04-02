from django.contrib.auth.models import AbstractUser
from django.db import models
from cinemas.models import Cinema


class User(AbstractUser):
    """Extended User model with profile info."""
    ROLE_CHOICES = [
        ('user', 'Người dùng'),
        ('staff', 'Nhân viên'),
        ('admin', 'Quản trị viên'),
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    avatar = models.URLField(max_length=500, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)  # email verified
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Default login via email not username
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        ordering = ['-date_joined']
        verbose_name = 'Nguoi dung'
        verbose_name_plural = 'Nguoi dung'

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    @property
    def is_admin(self):
        return self.role == 'admin' or self.is_superuser

    @property
    def is_staff_role(self):
        return self.role in ('staff', 'admin') or self.is_superuser


class FavoriteCinema(models.Model):
    """User's saved/favorite cinemas."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'cinema')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} -> {self.cinema.name}"


class BookingHistory(models.Model):
    """Track user booking history."""
    STATUS_CHOICES = [
        ('pending', 'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
        ('cancelled', 'Đã hủy'),
        ('completed', 'Đã hoàn thành'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    cinema = models.ForeignKey(Cinema, on_delete=models.SET_NULL, null=True, related_name='bookings')
    movie_title = models.CharField(max_length=255)
    show_date = models.DateField()
    show_time = models.TimeField()
    ticket_count = models.PositiveIntegerField(default=1)
    total_price = models.PositiveIntegerField(default=0)  # VND
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    booking_code = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.booking_code} - {self.user.email}"

    @property
    def total_price_display(self):
        return f"{self.total_price:,}d".replace(',', '.')

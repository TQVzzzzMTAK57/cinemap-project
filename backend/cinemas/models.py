from django.db import models


# ============================================================
# BRAND - Thương hiệu cụm rạp (CGV, Lotte, BHD, ...)
# ============================================================
class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)        # "CGV"
    color_class = models.CharField(max_length=50)               # "bg-red-600"
    hex_color = models.CharField(max_length=10, default='#dc2626')  # "#dc2626"
    hotline = models.CharField(max_length=20, blank=True)       # "1900 6017"
    website = models.URLField(blank=True)
    logo = models.URLField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


# ============================================================
# AMENITY - Tiện ích / Công nghệ chiếu phim
# ============================================================
class Amenity(models.Model):
    CATEGORY_CHOICES = [
        ('screen', 'Màn hình'),
        ('sound', 'Âm thanh'),
        ('service', 'Dịch vụ'),
        ('special', 'Đặc biệt'),
    ]
    name = models.CharField(max_length=100, unique=True)    # "IMAX"
    icon = models.CharField(max_length=10, default='🎭')   # emoji
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='screen')
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['category', 'name']
        verbose_name_plural = 'Amenities'

    def __str__(self):
        return self.name


# ============================================================
# CINEMA - Rạp chiếu phim
# ============================================================
class Cinema(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='cinemas')
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    district = models.CharField(max_length=100, blank=True)     # "Hai Bà Trưng"
    lat = models.FloatField()
    lng = models.FloatField()
    rating = models.FloatField(default=4.0)
    image = models.URLField(max_length=500, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    open_time = models.TimeField(default='08:30')               # giờ mở cửa
    close_time = models.TimeField(default='23:30')              # giờ đóng cửa
    is_active = models.BooleanField(default=True)
    amenities = models.ManyToManyField(Amenity, through='CinemaAmenity', blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def coords(self):
        return [self.lng, self.lat]


# ============================================================
# CINEMA AMENITY - Bảng trung gian Cinema ↔ Amenity
# ============================================================
class CinemaAmenity(models.Model):
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE)
    amenity = models.ForeignKey(Amenity, on_delete=models.CASCADE)
    is_premium = models.BooleanField(default=False)             # có tính phụ phí không

    class Meta:
        unique_together = ('cinema', 'amenity')
        verbose_name_plural = 'Cinema Amenities'


# ============================================================
# SCREEN ROOM - Phòng chiếu trong rạp
# ============================================================
class ScreenRoom(models.Model):
    ROOM_TYPE_CHOICES = [
        ('standard', 'Standard 2D'),
        ('3d', '3D'),
        ('imax', 'IMAX'),
        ('4dx', '4DX'),
        ('dolby', 'Dolby Atmos'),
        ('screenx', 'ScreenX'),
        ('laser', 'Laser'),
    ]
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE, related_name='rooms')
    name = models.CharField(max_length=50)                      # "Phòng 1", "IMAX Hall"
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE_CHOICES, default='standard')
    capacity = models.PositiveIntegerField(default=100)         # số ghế
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['cinema', 'name']

    def __str__(self):
        return f"{self.cinema.name} - {self.name}"


# ============================================================
# MOVIE - Bộ phim
# ============================================================
class Movie(models.Model):
    STATUS_CHOICES = [
        ('now_showing', 'Đang chiếu'),
        ('coming_soon', 'Sắp chiếu'),
        ('ended', 'Đã kết thúc'),
    ]
    GENRE_CHOICES = [
        ('action', 'Hành động'),
        ('comedy', 'Hài'),
        ('drama', 'Tâm lý'),
        ('horror', 'Kinh dị'),
        ('animation', 'Hoạt hình'),
        ('sci_fi', 'Khoa học viễn tưởng'),
        ('romance', 'Tình cảm'),
        ('thriller', 'Giật gân'),
        ('documentary', 'Tài liệu'),
        ('family', 'Gia đình'),
    ]
    title = models.CharField(max_length=255)
    original_title = models.CharField(max_length=255, blank=True)
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default='action')
    duration_minutes = models.PositiveIntegerField(default=120)
    rating = models.FloatField(default=4.0)                     # điểm khán giả
    review_count = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='now_showing')
    poster = models.URLField(max_length=500, blank=True)
    trailer_url = models.URLField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    release_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_3d = models.BooleanField(default=False)
    age_rating = models.CharField(max_length=10, default='T18') # "T13", "T16", "T18", "P"
    director = models.CharField(max_length=200, blank=True)
    cast = models.TextField(blank=True)                         # comma-separated

    class Meta:
        ordering = ['-release_date', 'title']

    def __str__(self):
        return self.title

    @property
    def duration_display(self):
        h = self.duration_minutes // 60
        m = self.duration_minutes % 60
        return f"{h}h {m:02d}m"

    @property
    def genre_display(self):
        return dict(self.GENRE_CHOICES).get(self.genre, self.genre)


# ============================================================
# SHOWTIME - Suất chiếu
# ============================================================
class Showtime(models.Model):
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE, related_name='showtimes')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='showtimes')
    room = models.ForeignKey(ScreenRoom, on_delete=models.SET_NULL, null=True, blank=True, related_name='showtimes')
    show_date = models.DateField()
    show_time = models.TimeField()
    price = models.PositiveIntegerField(default=90000)          # giá vé (VND)
    available_seats = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['show_date', 'show_time']
        unique_together = ('cinema', 'room', 'show_date', 'show_time')

    def __str__(self):
        return f"{self.movie.title} @ {self.cinema.name} - {self.show_date} {self.show_time}"

    @property
    def price_display(self):
        return f"{self.price:,}đ".replace(',', '.')

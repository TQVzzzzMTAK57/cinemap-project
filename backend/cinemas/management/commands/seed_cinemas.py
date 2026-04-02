"""
Command: python manage.py seed_db
Seeds the database with:
  - 5 Brands (CGV, Lotte, BHD, Galaxy, Beta)
  - 8 Amenities (IMAX, 4DX, Dolby Atmos, ScreenX, Laser, 3D, Parking, Food)
  - 31 Cinemas with amenities and rooms
  - 3 Movies (now_showing + coming_soon)
  - Showtimes for 5 days
"""

from django.core.management.base import BaseCommand
from cinemas.models import Brand, Cinema, Amenity, CinemaAmenity, ScreenRoom, Movie, Showtime
from datetime import date, time, timedelta


BRANDS_DATA = [
    {'name': 'CGV', 'color_class': 'bg-red-600',    'hex_color': '#dc2626', 'hotline': '1900 6017'},
    {'name': 'Lotte','color_class': 'bg-pink-600',  'hex_color': '#db2777', 'hotline': '1900 2099'},
    {'name': 'BHD',  'color_class': 'bg-green-600', 'hex_color': '#16a34a', 'hotline': '028 3636 8555'},
    {'name': 'Galaxy','color_class': 'bg-purple-600','hex_color': '#9333ea', 'hotline': '028 6267 9999'},
    {'name': 'Beta', 'color_class': 'bg-blue-600',  'hex_color': '#2563eb', 'hotline': '1900 2224'},
]

AMENITIES_DATA = [
    {'name': 'IMAX',         'icon': '🎬', 'category': 'screen',  'description': 'Màn hình IMAX khổng lồ, âm thanh vòm 12 kênh'},
    {'name': '4DX',          'icon': '💺', 'category': 'special', 'description': 'Ghế chuyển động, gió, mùi hương theo cảnh phim'},
    {'name': 'Dolby Atmos',  'icon': '🔊', 'category': 'sound',   'description': 'Hệ thống âm thanh Dolby Atmos 3D vòm'},
    {'name': 'ScreenX',      'icon': '🖥️', 'category': 'screen',  'description': 'Màn hình 270 độ bao quanh người xem'},
    {'name': 'Laser',        'icon': '✨', 'category': 'screen',  'description': 'Chiếu laser độ sáng cao, màu sắc chuẩn xác'},
    {'name': '3D',           'icon': '👓', 'category': 'screen',  'description': 'Chiếu phim 3D kính phân cực'},
    {'name': 'Bãi đỗ xe',   'icon': '🅿️', 'category': 'service', 'description': 'Bãi đỗ xe rộng rãi, có bảo vệ'},
    {'name': 'Quầy ẩm thực','icon': '🍿', 'category': 'service', 'description': 'Bắp rang, nước uống, đồ ăn nhẹ đa dạng'},
]

CINEMAS_DATA = [
    # CGV
    {'id': 1,  'brand': 'CGV',    'name': 'CGV Vincom Center Bà Triệu',       'district': 'Hai Bà Trưng', 'address': '191 Bà Triệu, Hai Bà Trưng, Hà Nội',         'lat': 21.0123, 'lng': 105.8492, 'rating': 4.5, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600', 'amenities': ['IMAX','4DX','Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 2,  'brand': 'CGV',    'name': 'CGV Aeon Mall Long Biên',          'district': 'Long Biên',    'address': '27 Cổ Linh, Long Biên, Hà Nội',              'lat': 21.0350, 'lng': 105.8900, 'rating': 4.6, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=600', 'amenities': ['IMAX','Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 3,  'brand': 'CGV',    'name': 'CGV Vincom Royal City',            'district': 'Thanh Xuân',   'address': '72A Nguyễn Trãi, Thanh Xuân, Hà Nội',       'lat': 21.0050, 'lng': 105.8200, 'rating': 4.4, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1517604401157-538a9663ecf4?w=600', 'amenities': ['IMAX','4DX','ScreenX','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 4,  'brand': 'CGV',    'name': 'CGV Vincom Times City',            'district': 'Hai Bà Trưng', 'address': '458 Minh Khai, Hai Bà Trưng, Hà Nội',       'lat': 20.9950, 'lng': 105.8650, 'rating': 4.5, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600', 'amenities': ['Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 5,  'brand': 'CGV',    'name': 'CGV Vincom Trần Duy Hưng',        'district': 'Cầu Giấy',    'address': '119 Trần Duy Hưng, Cầu Giấy, Hà Nội',      'lat': 21.0100, 'lng': 105.8100, 'rating': 4.3, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1598899134739-24c46f58b8c0?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 6,  'brand': 'CGV',    'name': 'CGV Mipec Tower',                  'district': 'Đống Đa',     'address': '229 Tây Sơn, Đống Đa, Hà Nội',              'lat': 21.0180, 'lng': 105.8350, 'rating': 4.2, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 7,  'brand': 'CGV',    'name': 'CGV Vincom Center Long Biên',      'district': 'Long Biên',    'address': '1 Ngô Sỹ Liên, Long Biên, Hà Nội',          'lat': 21.0400, 'lng': 105.8850, 'rating': 4.4, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?w=600', 'amenities': ['Dolby Atmos','3D','Bãi đỗ xe']},
    {'id': 8,  'brand': 'CGV',    'name': 'CGV Vincom Nguyễn Chí Thanh',     'district': 'Đống Đa',     'address': '54A Nguyễn Chí Thanh, Đống Đa, Hà Nội',    'lat': 21.0250, 'lng': 105.8150, 'rating': 4.3, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 9,  'brand': 'CGV',    'name': 'CGV Vincom Phạm Ngọc Thạch',     'district': 'Đống Đa',     'address': '2 Phạm Ngọc Thạch, Đống Đa, Hà Nội',       'lat': 21.0065, 'lng': 105.8325, 'rating': 4.5, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1517604401157-538a9663ecf4?w=600', 'amenities': ['IMAX','Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 27, 'brand': 'CGV',    'name': 'CGV Vincom Bắc Từ Liêm',          'district': 'Bắc Từ Liêm', 'address': 'Vincom Plaza, Bắc Từ Liêm, Hà Nội',          'lat': 21.0450, 'lng': 105.7600, 'rating': 4.3, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1517604401157-538a9663ecf4?w=600', 'amenities': ['Dolby Atmos','3D','Quầy ẩm thực']},
    {'id': 28, 'brand': 'CGV',    'name': 'CGV Vincom Ocean Park',            'district': 'Gia Lâm',     'address': 'Vincom Ocean Park, Gia Lâm, Hà Nội',         'lat': 20.9500, 'lng': 105.9200, 'rating': 4.5, 'phone': '1900 6017', 'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600', 'amenities': ['IMAX','4DX','Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    # Lotte
    {'id': 10, 'brand': 'Lotte',  'name': 'Lotte Cinema Landmark 72',        'district': 'Nam Từ Liêm', 'address': 'Keangnam Landmark 72, Nam Từ Liêm, Hà Nội',   'lat': 21.0173, 'lng': 105.7838, 'rating': 4.7, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600', 'amenities': ['Laser','Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 11, 'brand': 'Lotte',  'name': 'Lotte Cinema Hà Đông',            'district': 'Hà Đông',     'address': 'Tầng 4, Lotte Mart Hà Đông, Hà Nội',         'lat': 20.9650, 'lng': 105.7700, 'rating': 4.1, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1598899134739-24c46f58b8c0?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 12, 'brand': 'Lotte',  'name': 'Lotte Cinema Tây Hồ',             'district': 'Tây Hồ',      'address': '272 Tây Hồ, Tây Hồ, Hà Nội',                'lat': 21.0650, 'lng': 105.8200, 'rating': 4.3, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=600', 'amenities': ['Laser','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 13, 'brand': 'Lotte',  'name': 'Lotte Cinema Thăng Long',         'district': 'Nam Từ Liêm', 'address': 'Tầng B1, Thăng Long Number One, Hà Nội',      'lat': 21.0100, 'lng': 105.7950, 'rating': 4.2, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 14, 'brand': 'Lotte',  'name': 'Lotte Cinema Linh Đàm',           'district': 'Hoàng Mai',   'address': 'Aeon Mall Hà Đông, Hoàng Mai, Hà Nội',       'lat': 20.9850, 'lng': 105.8750, 'rating': 4.0, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 29, 'brand': 'Lotte',  'name': 'Lotte Cinema Đống Đa',            'district': 'Đống Đa',     'address': 'Tầng 5, Lotte Mart, Đống Đa, Hà Nội',       'lat': 21.0150, 'lng': 105.8250, 'rating': 4.2, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1598899134739-24c46f58b8c0?w=600', 'amenities': ['Dolby Atmos','3D','Quầy ẩm thực']},
    {'id': 30, 'brand': 'Lotte',  'name': 'Lotte Cinema Hoàng Mai',          'district': 'Hoàng Mai',   'address': 'Hoàng Mai, Hà Nội',                           'lat': 20.9800, 'lng': 105.8550, 'rating': 4.0, 'phone': '1900 2099', 'image': 'https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    # BHD
    {'id': 15, 'brand': 'BHD',   'name': 'BHD Star Phạm Ngọc Thạch',       'district': 'Đống Đa',     'address': '2 Phạm Ngọc Thạch, Đống Đa, Hà Nội',       'lat': 21.0065, 'lng': 105.8325, 'rating': 4.2, 'phone': '028 3636 8555', 'image': 'https://images.unsplash.com/photo-1517604401157-538a9663ecf4?w=600', 'amenities': ['Laser','3D','Quầy ẩm thực']},
    {'id': 16, 'brand': 'BHD',   'name': 'BHD Star Times City',             'district': 'Hai Bà Trưng', 'address': '458 Minh Khai, Hai Bà Trưng, Hà Nội',       'lat': 20.9950, 'lng': 105.8650, 'rating': 4.3, 'phone': '028 3636 8555', 'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600', 'amenities': ['Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 17, 'brand': 'BHD',   'name': 'BHD Star Trần Duy Hưng',         'district': 'Cầu Giấy',    'address': '119 Trần Duy Hưng, Cầu Giấy, Hà Nội',      'lat': 21.0100, 'lng': 105.8100, 'rating': 4.1, 'phone': '028 3636 8555', 'image': 'https://images.unsplash.com/photo-1598899134739-24c46f58b8c0?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 18, 'brand': 'BHD',   'name': 'BHD Star Vincom Long Biên',      'district': 'Long Biên',    'address': '1 Ngô Sỹ Liên, Long Biên, Hà Nội',          'lat': 21.0400, 'lng': 105.8850, 'rating': 4.2, 'phone': '028 3636 8555', 'image': 'https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=600', 'amenities': ['Laser','Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    # Galaxy
    {'id': 19, 'brand': 'Galaxy', 'name': 'Galaxy Nguyễn Du',               'district': 'Hai Bà Trưng', 'address': '116 Nguyễn Du, Hai Bà Trưng, Hà Nội',       'lat': 21.0200, 'lng': 105.8450, 'rating': 4.3, 'phone': '028 6267 9999', 'image': 'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 20, 'brand': 'Galaxy', 'name': 'Galaxy Trung Kính',              'district': 'Cầu Giấy',    'address': '2 Trung Kính, Cầu Giấy, Hà Nội',            'lat': 21.0050, 'lng': 105.8100, 'rating': 4.4, 'phone': '028 6267 9999', 'image': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600', 'amenities': ['Dolby Atmos','3D','Quầy ẩm thực']},
    {'id': 21, 'brand': 'Galaxy', 'name': 'Galaxy Mipec Long Biên',         'district': 'Long Biên',    'address': '2 Long Biên, Long Biên, Hà Nội',             'lat': 21.0380, 'lng': 105.8900, 'rating': 4.2, 'phone': '028 6267 9999', 'image': 'https://images.unsplash.com/photo-1517604401157-538a9663ecf4?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 22, 'brand': 'Galaxy', 'name': 'Galaxy Cầu Giấy',                'district': 'Cầu Giấy',    'address': 'Số 1 Cầu Giấy, Cầu Giấy, Hà Nội',          'lat': 21.0300, 'lng': 105.7950, 'rating': 4.3, 'phone': '028 6267 9999', 'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600', 'amenities': ['3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 31, 'brand': 'Galaxy', 'name': 'Galaxy Linh Đàm',                'district': 'Hoàng Mai',   'address': 'Linh Đàm, Hoàng Mai, Hà Nội',                'lat': 20.9850, 'lng': 105.8700, 'rating': 4.1, 'phone': '028 6267 9999', 'image': 'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    # Beta
    {'id': 23, 'brand': 'Beta',   'name': 'Beta Cinemas Mỹ Đình',           'district': 'Nam Từ Liêm', 'address': 'Tầng 2, Golden Palace, Nam Từ Liêm, Hà Nội', 'lat': 21.0285, 'lng': 105.7650, 'rating': 4.4, 'phone': '1900 2224', 'image': 'https://images.unsplash.com/photo-1598899134739-24c46f58b8c0?w=600', 'amenities': ['Dolby Atmos','3D','Bãi đỗ xe','Quầy ẩm thực']},
    {'id': 24, 'brand': 'Beta',   'name': 'Beta Cinemas Thanh Xuân',        'district': 'Thanh Xuân',  'address': '19 Khuất Duy Tiến, Thanh Xuân, Hà Nội',     'lat': 20.9950, 'lng': 105.8050, 'rating': 4.3, 'phone': '1900 2224', 'image': 'https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 25, 'brand': 'Beta',   'name': 'Beta Cinemas Giải Phóng',        'district': 'Hoàng Mai',   'address': '119 Giải Phóng, Hoàng Mai, Hà Nội',          'lat': 20.9900, 'lng': 105.8450, 'rating': 4.2, 'phone': '1900 2224', 'image': 'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?w=600', 'amenities': ['3D','Quầy ẩm thực']},
    {'id': 26, 'brand': 'Beta',   'name': 'Beta Cinemas Đan Phượng',        'district': 'Đan Phượng',  'address': 'Đan Phượng, Hà Nội',                         'lat': 21.0800, 'lng': 105.7200, 'rating': 4.1, 'phone': '1900 2224', 'image': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600', 'amenities': ['3D']},
]

# Cấu hình phòng chiếu mặc định theo thương hiệu
BRAND_ROOMS = {
    'CGV':    [('Phòng 1', 'imax', 250), ('Phòng 2', '4dx', 150), ('Phòng 3', 'dolby', 180), ('Phòng 4', '3d', 120), ('Phòng 5', '3d', 120), ('Phòng 6', 'standard', 100), ('Phòng 7', 'standard', 100), ('Phòng 8', 'standard', 100)],
    'Lotte':  [('Gold Class', 'laser', 60), ('Phòng 2', 'dolby', 180), ('Phòng 3', '3d', 150), ('Phòng 4', '3d', 120), ('Phòng 5', 'standard', 100), ('Phòng 6', 'standard', 100), ('Phòng 7', 'standard', 100)],
    'BHD':   [('Phòng 1', 'laser', 160), ('Phòng 2', 'dolby', 150), ('Phòng 3', '3d', 130), ('Phòng 4', '3d', 120), ('Phòng 5', 'standard', 100), ('Phòng 6', 'standard', 100)],
    'Galaxy': [('Phòng 1', 'dolby', 150), ('Phòng 2', '3d', 130), ('Phòng 3', '3d', 120), ('Phòng 4', 'standard', 100), ('Phòng 5', 'standard', 100)],
    'Beta':   [('Phòng 1', 'dolby', 140), ('Phòng 2', '3d', 120), ('Phòng 3', '3d', 100), ('Phòng 4', 'standard', 100)],
}

MOVIES_DATA = [
    {
        'title': 'Avengers: Doomsday',
        'original_title': 'Avengers: Doomsday',
        'genre': 'action',
        'duration_minutes': 165,
        'rating': 4.8,
        'review_count': 1245,
        'status': 'now_showing',
        'poster': 'https://images.unsplash.com/photo-1635805737707-575885ab0820?w=400',
        'description': 'Các siêu anh hùng Avengers đối mặt với mối đe dọa lớn nhất từ trước đến nay khi Doctor Doom triệu hồi sức mạnh hủy diệt vũ trụ.',
        'release_date': date.today() - timedelta(days=14),
        'is_3d': True,
        'age_rating': 'T13',
        'director': 'Russo Brothers',
        'price_3d': 150000,
        'price_2d': 120000,
    },
    {
        'title': 'Lilo & Stitch',
        'original_title': 'Lilo & Stitch (2025)',
        'genre': 'family',
        'duration_minutes': 118,
        'rating': 4.5,
        'review_count': 892,
        'status': 'now_showing',
        'poster': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=400',
        'description': 'Phiên bản live-action của bộ phim hoạt hình kinh điển về tình bạn giữa cô bé Lilo và sinh vật ngoài hành tinh Stitch.',
        'release_date': date.today() - timedelta(days=7),
        'is_3d': True,
        'age_rating': 'P',
        'director': 'Dean Fleischer Camp',
        'price_3d': 120000,
        'price_2d': 100000,
    },
    {
        'title': 'Mission: Impossible – The Final Reckoning',
        'original_title': 'Mission: Impossible – The Final Reckoning',
        'genre': 'action',
        'duration_minutes': 150,
        'rating': 4.7,
        'review_count': 0,
        'status': 'coming_soon',
        'poster': 'https://images.unsplash.com/photo-1574267432553-4b4628081c31?w=400',
        'description': 'Ethan Hunt và đội IMF thực hiện nhiệm vụ nguy hiểm nhất trong lịch sử để ngăn chặn thảm họa toàn cầu.',
        'release_date': date.today() + timedelta(days=21),
        'is_3d': False,
        'age_rating': 'T16',
        'director': 'Christopher McQuarrie',
        'price_3d': 0,
        'price_2d': 180000,
    },
]

# Suất chiếu theo loại phòng
SHOWTIME_CONFIGS = {
    'now_showing': [
        (time(8, 30),  'standard', 90000),
        (time(10, 0),  '3d',       130000),
        (time(11, 30), 'standard', 90000),
        (time(13, 30), 'dolby',    160000),
        (time(15, 30), '3d',       130000),
        (time(17, 30), 'standard', 90000),
        (time(19, 0),  'dolby',    160000),
        (time(21, 0),  '3d',       130000),
        (time(22, 30), 'standard', 90000),
    ],
    'coming_soon': [
        (time(20, 0),  'standard', 120000),
        (time(22, 30), 'standard', 120000),
    ],
}


class Command(BaseCommand):
    help = 'Seed database with all data: Brands, Amenities, Cinemas, ScreenRooms, Movies, Showtimes'

    def handle(self, *args, **kwargs):
        self.stdout.write('=== Bat dau seed database CineMap ===\n')

        # 1. BRANDS
        self.stdout.write('Seeding Brands...')
        brand_objs = {}
        for b in BRANDS_DATA:
            obj, created = Brand.objects.update_or_create(
                name=b['name'],
                defaults={k: v for k, v in b.items() if k != 'name'}
            )
            brand_objs[b['name']] = obj
            self.stdout.write(f"  {'[+]' if created else '[=]'} {obj.name}")

        # 2. AMENITIES
        self.stdout.write('Seeding Amenities...')
        amenity_objs = {}
        for a in AMENITIES_DATA:
            obj, created = Amenity.objects.update_or_create(
                name=a['name'],
                defaults={k: v for k, v in a.items() if k != 'name'}
            )
            amenity_objs[a['name']] = obj
            self.stdout.write(f"  {'[+]' if created else '[=]'} {obj.name}")

        # 3. CINEMAS + ROOMS + AMENITIES
        self.stdout.write('Seeding Cinemas...')
        cinema_objs = {}
        for c in CINEMAS_DATA:
            brand = brand_objs[c['brand']]
            amenity_names = c.pop('amenities')

            obj, created = Cinema.objects.update_or_create(
                id=c['id'],
                defaults={
                    'brand': brand,
                    'name': c['name'],
                    'address': c['address'],
                    'district': c['district'],
                    'lat': c['lat'],
                    'lng': c['lng'],
                    'rating': c['rating'],
                    'phone': c['phone'],
                    'image': c['image'],
                    'is_active': True,
                }
            )
            cinema_objs[c['id']] = obj

            # Amenities
            for amenity_name in amenity_names:
                if amenity_name in amenity_objs:
                    is_premium = amenity_name in ['IMAX', '4DX', 'ScreenX', 'Laser']
                    CinemaAmenity.objects.get_or_create(
                        cinema=obj,
                        amenity=amenity_objs[amenity_name],
                        defaults={'is_premium': is_premium}
                    )

            # Screen Rooms
            ScreenRoom.objects.filter(cinema=obj).delete()
            rooms_config = BRAND_ROOMS.get(c['brand'], BRAND_ROOMS['Beta'])
            for room_name, room_type, capacity in rooms_config:
                ScreenRoom.objects.create(
                    cinema=obj,
                    name=room_name,
                    room_type=room_type,
                    capacity=capacity,
                    is_active=True
                )

            self.stdout.write(f"  {'[+]' if created else '[=]'} {obj.name} ({len(amenity_names)} tien ich, {len(rooms_config)} phong)")

        # 4. MOVIES
        self.stdout.write('Seeding Movies...')
        movie_objs = []
        Movie.objects.all().delete()
        for m in MOVIES_DATA:
            price_3d = m.pop('price_3d', 0)
            price_2d = m.pop('price_2d', 90000)
            obj = Movie.objects.create(**m)
            obj._price_3d = price_3d
            obj._price_2d = price_2d
            movie_objs.append(obj)
            self.stdout.write(f"  [+] {obj.title} [{obj.get_status_display()}]")

        # 5. SHOWTIMES
        self.stdout.write('Seeding Showtimes...')
        Showtime.objects.all().delete()
        showtime_count = 0
        today = date.today()

        for cinema in Cinema.objects.filter(is_active=True).prefetch_related('rooms'):
            rooms = {r.room_type: r for r in cinema.rooms.filter(is_active=True)}
            any_room = cinema.rooms.filter(is_active=True).first()

            for movie in movie_objs:
                days = 5 if movie.status == 'now_showing' else 3
                time_configs = SHOWTIME_CONFIGS.get(movie.status, SHOWTIME_CONFIGS['now_showing'])

                for day_offset in range(days):
                    show_date = today + timedelta(days=day_offset)

                    for show_time, room_type, base_price in time_configs:
                        room = rooms.get(room_type, any_room)
                        if not room:
                            continue

                        price_multiplier = {
                            'imax': 2.0, '4dx': 1.8, 'screenx': 1.6,
                            'laser': 1.5, 'dolby': 1.4, '3d': 1.2, 'standard': 1.0
                        }.get(room_type, 1.0)

                        final_price = int(base_price * price_multiplier / 1000) * 1000

                        try:
                            Showtime.objects.create(
                                cinema=cinema,
                                movie=movie,
                                room=room,
                                show_date=show_date,
                                show_time=show_time,
                                price=final_price,
                                available_seats=room.capacity,
                                is_active=True
                            )
                            showtime_count += 1
                        except Exception:
                            pass

        self.stdout.write(f'  Da tao {showtime_count} suat chieu')

        self.stdout.write(self.style.SUCCESS(
            f'\n=== Seed hoan tat! ===\n'
            f'  - {Brand.objects.count()} thuong hieu\n'
            f'  - {Amenity.objects.count()} tien ich\n'
            f'  - {Cinema.objects.count()} rap\n'
            f'  - {ScreenRoom.objects.count()} phong chieu\n'
            f'  - {Movie.objects.count()} phim\n'
            f'  - {Showtime.objects.count()} suat chieu\n'
        ))

import os
import sys
import pygame


def resource_path(relative_path):
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


_image_cache = {}

def load_image_auto_crop(path, target_size):
    """
    Load ảnh, tự động cắt bỏ viền trong suốt thừa rồi scale về kích thước mong muốn.
    Tự động xử lý cả trường hợp ảnh có nền trắng/đen (không trong suốt).
    """
    cache_key = (path, target_size)
    if cache_key in _image_cache:
        return _image_cache[cache_key].copy()

    try:
        img = pygame.image.load(resource_path(path)).convert_alpha()
        
        # 1. Kiểm tra xem ảnh có thực sự có vùng trong suốt không
        has_transparency = False
        # Quét thưa (mỗi 5 pixel) để kiểm tra nhanh
        for x in range(0, img.get_width(), 5):
            for y in range(0, img.get_height(), 5):
                if img.get_at((x, y))[3] < 200: # Nếu có pixel nào mờ/trong suốt
                    has_transparency = True
                    break
            if has_transparency:
                break
                
        # 2. Nếu ảnh KHÔNG trong suốt (nền trắng/đen), tự động xóa nền
        if not has_transparency:
            corner_color = img.get_at((0, 0)) # Lấy màu ở góc trên cùng bên trái
            img.set_colorkey(corner_color)    # Biến màu đó thành trong suốt
            img = img.convert_alpha()         # Cập nhật lại kênh alpha

        # 3. Cắt viền trong suốt thừa
        bounding = img.get_bounding_rect()
        if bounding.width > 0 and bounding.height > 0:
            img = img.subsurface(bounding).copy()
            
        # 4. Scale chính xác về kích thước đích
        img = pygame.transform.smoothscale(img, target_size)
        _image_cache[cache_key] = img
        return img.copy()
    except Exception as e:
        print(f"⚠️ Không load được ảnh '{path}': {e}")
        return None
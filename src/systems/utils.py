import pygame

def load_image_auto_crop(path, target_size):
    """
    Load ảnh, tự động cắt bỏ viền trong suốt thừa rồi scale về kích thước mong muốn.
    Trả về None nếu load thất bại.
    """
    try:
        img = pygame.image.load(path).convert_alpha()
        # Lấy vùng bao quanh phần có nội dung thật (bỏ phần trong suốt)
        bounding = img.get_bounding_rect()
        if bounding.width > 0 and bounding.height > 0:
            img = img.subsurface(bounding).copy()
        # Scale về đúng kích thước mong muốn
        img = pygame.transform.smoothscale(img, target_size)
        return img
    except Exception as e:
        print(f"⚠️ Không load được ảnh '{path}': {e}")
        return None
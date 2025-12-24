"""
Perspective transformation utilities for 3D-like effects
"""
import pygame
try:
    from PIL import Image, ImageDraw
    import numpy as np
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

def apply_perspective_transform(surface, perspective_ratio=0.3, angle=0):
    """
    Apply perspective transformation to a pygame Surface to create a 3D effect.
    
    Args:
        surface: pygame.Surface to transform
        perspective_ratio: How much to shrink the bottom (0.0 = no transform, 1.0 = full transform)
        angle: Rotation angle in degrees (for slight tilt effect)
    
    Returns:
        Transformed pygame.Surface
    """
    # Always use simple method for now (more reliable)
    return _simple_perspective(surface, perspective_ratio)
    
    # Uncomment below if PIL is available and you want better quality
    # if not PIL_AVAILABLE:
    #     return _simple_perspective(surface, perspective_ratio)
    
    # Convert pygame Surface to PIL Image
    size = surface.get_size()
    mode = surface.get_bytesize()
    
    # Get image data
    try:
        # pygame 2.0+
        image_string = pygame.image.tobytes(surface, 'RGBA', False)
    except AttributeError:
        # pygame 1.x
        image_string = pygame.image.tostring(surface, 'RGBA', False)
    pil_image = Image.frombytes('RGBA', size, image_string)
    
    # Calculate perspective transform points
    width, height = size
    shrink_amount = int(width * perspective_ratio)
    
    # Define source and destination points for perspective transform
    # Source: rectangle
    src_points = [(0, 0), (width, 0), (width, height), (0, height)]
    
    # Destination: trapezoid (top wider, bottom narrower)
    dst_points = [
        (shrink_amount // 2, 0),  # Top left
        (width - shrink_amount // 2, 0),  # Top right
        (width, height),  # Bottom right
        (0, height)  # Bottom left
    ]
    
    # Apply perspective transform
    coeffs = _find_coefficients(src_points, dst_points)
    transformed = pil_image.transform(
        (width, height),
        Image.PERSPECTIVE,
        coeffs,
        Image.BICUBIC
    )
    
    # Convert back to pygame Surface
    mode = transformed.mode
    size = transformed.size
    data = transformed.tobytes("raw", mode)
    try:
        # pygame 2.0+
        return pygame.image.frombytes(data, size, mode)
    except AttributeError:
        # pygame 1.x
        return pygame.image.fromstring(data, size, mode)

def _find_coefficients(src_points, dst_points):
    """Find coefficients for perspective transform"""
    matrix = []
    for (x, y), (X, Y) in zip(src_points, dst_points):
        matrix.append([x, y, 1, 0, 0, 0, -X*x, -X*y])
        matrix.append([0, 0, 0, x, y, 1, -Y*x, -Y*y])
    
    A = np.array(matrix, dtype=np.float64)
    B = np.array(dst_points).reshape(8)
    
    try:
        coeffs = np.linalg.solve(A, B)
    except np.linalg.LinAlgError:
        # Fallback if matrix is singular
        return [1, 0, 0, 0, 1, 0, 0, 0]
    
    return list(coeffs) + [1]

def _simple_perspective(surface, perspective_ratio):
    """Simple fallback perspective using scale transformation
    上辺が狭く、下辺が広い台形を作成（机の上に置かれているような効果）
    """
    width, height = surface.get_size()
    shrink_amount = int(width * perspective_ratio)
    
    if shrink_amount == 0:
        return surface.copy()
    
    # Create result surface with same size
    result = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # Divide into horizontal strips and scale each strip
    num_strips = 30  # Number of horizontal strips for smooth effect
    strip_height = max(1, height // num_strips)
    
    for i in range(num_strips):
        y_pos = i * strip_height
        if y_pos >= height:
            break
        
        # Calculate width at this y position (linear interpolation from top to bottom)
        # 上辺が狭く、下辺が広い台形にする（progressが0の時が上辺、1の時が下辺）
        progress = min(1.0, y_pos / height)
        # 上辺（progress=0）で幅が狭く、下辺（progress=1）で幅が広い
        current_width = max(1, width - int(shrink_amount * (1 - progress)))
        
        # Calculate actual strip height
        actual_strip_height = min(strip_height, height - y_pos)
        if actual_strip_height <= 0 or current_width <= 0:
            continue
        
        # Create a temporary surface for this strip
        strip_surface = pygame.Surface((width, actual_strip_height), pygame.SRCALPHA)
        strip_surface.blit(surface, (0, 0), (0, y_pos, width, actual_strip_height))
        
        # Scale strip horizontally to create trapezoid effect
        scaled_strip = pygame.transform.scale(strip_surface, (current_width, actual_strip_height))
        
        # Draw centered horizontally
        x_offset = (width - current_width) // 2
        result.blit(scaled_strip, (x_offset, y_pos))
    
    return result

def draw_shadow(screen, rect, shadow_offset=5, shadow_alpha=50):
    """
    Draw a shadow for the ES to enhance 3D effect.
    
    Args:
        screen: pygame.Surface to draw on
        rect: pygame.Rect of the object
        shadow_offset: How much to offset the shadow
        shadow_alpha: Shadow transparency (0-255)
    """
    import config
    shadow_rect = pygame.Rect(
        rect.x + shadow_offset,
        rect.y + shadow_offset,
        rect.width,
        rect.height
    )
    
    shadow_surface = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
    shadow_surface.set_alpha(shadow_alpha)
    
    # Draw shadow as ellipse for more natural look
    pygame.draw.ellipse(shadow_surface, config.COLOR_BLACK, 
                       (0, 0, shadow_rect.width, shadow_rect.height // 2))
    
    screen.blit(shadow_surface, shadow_rect.topleft)


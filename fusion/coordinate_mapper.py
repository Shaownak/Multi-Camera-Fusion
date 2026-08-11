from typing import Tuple

class CoordinateMapper:
    """Maps coordinates between fused pixel space and physical world space (mm)."""
    
    def __init__(self, origin_x_mm: float, origin_y_mm: float, scale_mm_per_px: float):
        self.origin_x = origin_x_mm
        self.origin_y = origin_y_mm
        self.scale = scale_mm_per_px
        
    def pixel_to_world(self, u: float, v: float) -> Tuple[float, float]:
        """Convert a pixel coordinate on the fused image to world coordinate in mm."""
        x_mm = self.origin_x + (u * self.scale)
        y_mm = self.origin_y + (v * self.scale)
        return (x_mm, y_mm)

    def world_to_pixel(self, x: float, y: float) -> Tuple[float, float]:
        """Convert a world coordinate in mm to pixel coordinate on the fused image."""
        u = (x - self.origin_x) / self.scale
        v = (y - self.origin_y) / self.scale
        return (u, v)

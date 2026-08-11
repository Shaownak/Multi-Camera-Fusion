import cv2
import numpy as np
from typing import Tuple, List, Dict, Any

class GlobalPlaneCalibrator:
    """Calculates homography mapping between an undistorted camera image and a global coordinate plane."""
    
    def __init__(self):
        self.homography_matrix = None
        self.scale_x = None
        self.scale_y = None
        
    def calculate_homography(self, src_points_px: List[Tuple[float, float]], dst_points_mm: List[Tuple[float, float]]) -> np.ndarray:
        """
        Calculates the homography matrix from camera pixel coordinates to global world coordinates (mm).
        Requires at least 4 coplanar point correspondences.
        """
        if len(src_points_px) < 4 or len(dst_points_mm) < 4:
            raise ValueError("At least 4 points are required to compute homography.")
            
        src = np.array(src_points_px, dtype=np.float32)
        dst = np.array(dst_points_mm, dtype=np.float32)
        
        # Find homography
        H, status = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        self.homography_matrix = H
        
        # Estimate scaling (mm/px) at the center of the provided points
        if H is not None:
            # We can calculate an approximate scale from the bounding box or vector transformations
            # A simple approximation for planar scale:
            pts = src[:3] # Take 3 points
            if len(pts) >= 3:
                # distance in px
                d_px_x = np.linalg.norm(pts[1] - pts[0])
                d_px_y = np.linalg.norm(pts[2] - pts[0])
                
                # distance in mm
                pts_mm = dst[:3]
                d_mm_x = np.linalg.norm(pts_mm[1] - pts_mm[0])
                d_mm_y = np.linalg.norm(pts_mm[2] - pts_mm[0])
                
                if d_px_x > 0 and d_px_y > 0:
                    self.scale_x = d_mm_x / d_px_x
                    self.scale_y = d_mm_y / d_px_y
                    
        return self.homography_matrix

    def pixel_to_world(self, u: float, v: float) -> Tuple[float, float]:
        """Convert a pixel coordinate to world coordinate using the homography."""
        if self.homography_matrix is None:
            raise ValueError("Homography not calculated yet.")
            
        pt = np.array([[[u, v]]], dtype=np.float32)
        dst_pt = cv2.perspectiveTransform(pt, self.homography_matrix)
        return (dst_pt[0][0][0], dst_pt[0][0][1])

    def world_to_pixel(self, x: float, y: float) -> Tuple[float, float]:
        """Convert a world coordinate to pixel coordinate."""
        if self.homography_matrix is None:
            raise ValueError("Homography not calculated yet.")
            
        H_inv = np.linalg.inv(self.homography_matrix)
        pt = np.array([[[x, y]]], dtype=np.float32)
        src_pt = cv2.perspectiveTransform(pt, H_inv)
        return (src_pt[0][0][0], src_pt[0][0][1])

    def get_calibration_data(self) -> Dict[str, Any]:
        return {
            "homography_matrix": self.homography_matrix.tolist() if self.homography_matrix is not None else None,
            "scale_x": float(self.scale_x) if self.scale_x is not None else None,
            "scale_y": float(self.scale_y) if self.scale_y is not None else None
        }
    
    def load_calibration_data(self, data: Dict[str, Any]):
        if data.get("homography_matrix"):
            self.homography_matrix = np.array(data["homography_matrix"], dtype=np.float64)
        if data.get("scale_x"):
            self.scale_x = data["scale_x"]
        if data.get("scale_y"):
            self.scale_y = data["scale_y"]

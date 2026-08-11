import cv2
import numpy as np
from typing import Tuple
from calibration.calibration_manager import CameraCalibrationProfile

class Warper:
    """Handles undistortion and perspective warping of a single camera frame."""
    
    def __init__(self, output_resolution: Tuple[int, int], output_origin_mm: Tuple[float, float], output_scale_mm_per_px: float):
        self.out_width, self.out_height = output_resolution
        self.origin_x, self.origin_y = output_origin_mm
        self.scale = output_scale_mm_per_px
        
        # This matrix maps world mm coordinates to the final fused output image pixel coordinates
        self.world_to_fused_pixel = np.array([
            [1.0/self.scale, 0, -self.origin_x/self.scale],
            [0, 1.0/self.scale, -self.origin_y/self.scale],
            [0, 0, 1]
        ], dtype=np.float32)

    def warp(self, image: np.ndarray, profile: CameraCalibrationProfile) -> Tuple[np.ndarray, np.ndarray]:
        """
        Undistorts and warps the image into the global fused coordinate space.
        Returns the warped image and a mask of valid pixels.
        """
        h, w = image.shape[:2]
        
        # Determine homography
        if profile is None or profile.homography_matrix is None:
            H_cam_to_world = np.eye(3, dtype=np.float64)
        else:
            H_cam_to_world = np.array(profile.homography_matrix, dtype=np.float64)
        
        # Undistort if intrinsics are available
        if profile is not None and profile.camera_matrix is not None and profile.dist_coeffs is not None:
            mtx = np.array(profile.camera_matrix, dtype=np.float64)
            dist = np.array(profile.dist_coeffs, dtype=np.float64)
            
            # Use optimal camera matrix to prevent cropping useful pixels
            newcameramtx, roi = cv2.getOptimalNewCameraMatrix(mtx, dist, (w, h), 1, (w, h))
            undistorted = cv2.undistort(image, mtx, dist, None, newcameramtx)
        else:
            undistorted = image
            
        # 2. Total Homography = (World -> Fused Pixel) * (Camera -> World)
        H_total = np.dot(self.world_to_fused_pixel, H_cam_to_world)
        
        # 3. Warp
        warped = cv2.warpPerspective(undistorted, H_total, (self.out_width, self.out_height))
        
        # 4. Create Mask
        mask = np.ones((h, w), dtype=np.uint8) * 255
        warped_mask = cv2.warpPerspective(mask, H_total, (self.out_width, self.out_height))
        
        return warped, warped_mask

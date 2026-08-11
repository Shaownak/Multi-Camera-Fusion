from typing import Dict, Any, Tuple
import numpy as np
from core.frame import Frame, InspectionFrame
from calibration.calibration_manager import CalibrationManager
from fusion.warper import Warper
from fusion.blender import Blender
from fusion.coordinate_mapper import CoordinateMapper
from utils.logger import logger

class FusionEngine:
    """Core engine that takes synchronized frames and fuses them into a single global view."""
    
    def __init__(self, calibration_manager: CalibrationManager):
        self.calibration_manager = calibration_manager
        
        # Configuration
        self.output_resolution = (2000, 2000) # Width, Height (pixels)
        self.output_origin_mm = (0.0, 0.0) # Global top-left coordinate in mm
        self.output_scale = 1.0 # mm per pixel
        self.blend_mode = "feather"
        
        self.blender = Blender(blend_mode=self.blend_mode)
        self.mapper = CoordinateMapper(self.output_origin_mm[0], self.output_origin_mm[1], self.output_scale)
        self.warper = Warper(self.output_resolution, self.output_origin_mm, self.output_scale)
        
    def set_output_config(self, width: int, height: int, origin_x: float, origin_y: float, scale: float):
        self.output_resolution = (width, height)
        self.output_origin_mm = (origin_x, origin_y)
        self.output_scale = scale
        
        self.mapper = CoordinateMapper(origin_x, origin_y, scale)
        self.warper = Warper(self.output_resolution, self.output_origin_mm, self.output_scale)

    def fuse(self, frames: Dict[str, Frame], profile_name: str = "default") -> InspectionFrame:
        """
        Fuses a dictionary of frames (keyed by camera_id) into a single InspectionFrame.
        """
        if not frames:
            logger.warning("No frames provided to fusion engine.")
            empty = np.zeros((self.output_resolution[1], self.output_resolution[0], 3), dtype=np.uint8)
            return InspectionFrame(fused_image=empty, camera_frames={}, calibration_profile=profile_name)
            
        warped_images = []
        masks = []
        
        # Process each camera frame
        for cam_id, frame in frames.items():
            profile = self.calibration_manager.get_profile(cam_id)
            if profile is None:
                logger.warning(f"No calibration profile for {cam_id}, using fallback.")
                
            w_img, w_mask = self.warper.warp(frame.image, profile)
            warped_images.append(w_img)
            masks.append(w_mask)
            
        if not warped_images:
            empty = np.zeros((self.output_resolution[1], self.output_resolution[0], 3), dtype=np.uint8)
            return InspectionFrame(fused_image=empty, camera_frames=frames, calibration_profile=profile_name)

        # Blend
        fused_img = self.blender.blend(warped_images, masks, self.output_resolution)
        
        inspection = InspectionFrame(
            fused_image=fused_img,
            camera_frames=frames,
            calibration_profile=profile_name,
            metadata={
                "origin_mm": self.output_origin_mm,
                "scale_mm_px": self.output_scale,
                "resolution": self.output_resolution
            }
        )
        return inspection

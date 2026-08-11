from typing import Dict, Any, Optional
from pathlib import Path
import yaml
from calibration.intrinsic_calibrator import IntrinsicCalibrator
from calibration.homography import GlobalPlaneCalibrator
from utils.logger import logger

class CameraCalibrationProfile:
    """Holds all calibration data for a single camera."""
    def __init__(self):
        self.camera_matrix = None
        self.dist_coeffs = None
        self.reprojection_error = None
        self.image_size = None
        self.homography_matrix = None
        self.scale_x = None
        self.scale_y = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "intrinsic": {
                "camera_matrix": self.camera_matrix,
                "dist_coeffs": self.dist_coeffs,
                "reprojection_error": self.reprojection_error,
                "image_size": self.image_size
            },
            "extrinsic": {
                "homography_matrix": self.homography_matrix,
                "scale_x": self.scale_x,
                "scale_y": self.scale_y
            }
        }

    def from_dict(self, data: Dict[str, Any]):
        intrinsic = data.get("intrinsic", {})
        self.camera_matrix = intrinsic.get("camera_matrix")
        self.dist_coeffs = intrinsic.get("dist_coeffs")
        self.reprojection_error = intrinsic.get("reprojection_error")
        self.image_size = intrinsic.get("image_size")
        
        extrinsic = data.get("extrinsic", {})
        self.homography_matrix = extrinsic.get("homography_matrix")
        self.scale_x = extrinsic.get("scale_x")
        self.scale_y = extrinsic.get("scale_y")

class CalibrationManager:
    """Manages calibration profiles for all cameras in the system."""
    
    def __init__(self, profiles_dir: str = "calibration_profiles"):
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        
        # Mapping from camera_id to its profile
        self.camera_profiles: Dict[str, CameraCalibrationProfile] = {}
        
    def load_system_profile(self, profile_name: str) -> bool:
        """Load a system-wide calibration profile YAML which references multiple cameras."""
        path = self.profiles_dir / f"{profile_name}.yaml"
        if not path.exists():
            logger.error(f"Calibration profile not found: {path}")
            return False
            
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
            
        for cam_id, cam_data in data.get("cameras", {}).items():
            profile = CameraCalibrationProfile()
            profile.from_dict(cam_data)
            self.camera_profiles[cam_id] = profile
            
        logger.info(f"Loaded calibration profile '{profile_name}' for {len(self.camera_profiles)} cameras.")
        return True

    def save_system_profile(self, profile_name: str) -> bool:
        """Save the current camera profiles to a system-wide YAML."""
        path = self.profiles_dir / f"{profile_name}.yaml"
        
        data = {"cameras": {}}
        for cam_id, profile in self.camera_profiles.items():
            data["cameras"][cam_id] = profile.to_dict()
            
        with open(path, 'w') as f:
            yaml.dump(data, f)
            
        logger.info(f"Saved calibration profile '{profile_name}'.")
        return True

    def get_profile(self, camera_id: str) -> Optional[CameraCalibrationProfile]:
        return self.camera_profiles.get(camera_id)
        
    def set_profile(self, camera_id: str, profile: CameraCalibrationProfile):
        self.camera_profiles[camera_id] = profile

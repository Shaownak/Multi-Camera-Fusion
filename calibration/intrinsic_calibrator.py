import cv2
import numpy as np
import yaml
from pathlib import Path
from typing import Tuple, Dict, Any, Optional

class IntrinsicCalibrator:
    """Handles single-camera intrinsic calibration using Checkerboard/ChArUco."""
    
    def __init__(self, board_type: str = "checkerboard", board_size: Tuple[int, int] = (9, 6), square_size: float = 25.0):
        self.board_type = board_type
        self.board_size = board_size
        self.square_size = square_size # in mm
        
        # Checkerboard setup
        if self.board_type == "checkerboard":
            self.objp = np.zeros((board_size[0] * board_size[1], 3), np.float32)
            self.objp[:, :2] = np.mgrid[0:board_size[0], 0:board_size[1]].T.reshape(-1, 2)
            self.objp *= square_size
            
            # criteria for subpixel corner refinement
            self.criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
            
        # Store collected points
        self.objpoints = [] # 3d point in real world space
        self.imgpoints = [] # 2d points in image plane.
        self.image_size = None

    def add_image(self, image: np.ndarray) -> bool:
        """Process an image and extract calibration points. Return True if points found."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        if self.image_size is None:
            self.image_size = gray.shape[::-1]
            
        if self.board_type == "checkerboard":
            ret, corners = cv2.findChessboardCorners(gray, self.board_size, None)
            if ret:
                corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), self.criteria)
                self.objpoints.append(self.objp)
                self.imgpoints.append(corners2)
                return True
        return False

    def calibrate(self) -> Dict[str, Any]:
        """Performs calibration and returns camera matrix and distortion coefficients."""
        if not self.objpoints or not self.imgpoints:
            raise ValueError("No calibration images provided.")
            
        ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
            self.objpoints, self.imgpoints, self.image_size, None, None
        )
        
        # Calculate reprojection error
        mean_error = 0
        for i in range(len(self.objpoints)):
            imgpoints2, _ = cv2.projectPoints(self.objpoints[i], rvecs[i], tvecs[i], mtx, dist)
            error = cv2.norm(self.imgpoints[i], imgpoints2, cv2.NORM_L2) / len(imgpoints2)
            mean_error += error
            
        reprojection_error = mean_error / len(self.objpoints)
        
        return {
            "camera_matrix": mtx.tolist(),
            "dist_coeffs": dist.tolist(),
            "reprojection_error": reprojection_error,
            "image_size": self.image_size,
            "num_images": len(self.objpoints)
        }

def save_calibration(filepath: str, data: Dict[str, Any]):
    """Save calibration data to a YAML file."""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        yaml.dump(data, f)

def load_calibration(filepath: str) -> Optional[Dict[str, Any]]:
    """Load calibration data from a YAML file."""
    if not Path(filepath).exists():
        return None
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

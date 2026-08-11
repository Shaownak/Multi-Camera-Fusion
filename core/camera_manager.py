from typing import Dict, List, Optional, Any
from cameras.base_camera import BaseCamera
from cameras.opencv_camera import OpenCVCamera
from cameras.replay_camera import ReplayCamera
from utils.logger import logger

class CameraManager:
    """Manages the lifecycle, discovery, and connection of all cameras."""
    
    def __init__(self):
        self.cameras: Dict[str, BaseCamera] = {}
        
    def discover_opencv_cameras(self, max_cameras: int = 10) -> List[int]:
        """Simple discovery of OpenCV local camera indices."""
        available_indices = []
        # Import cv2 locally to avoid hard dependency if using other backends
        import cv2
        for i in range(max_cameras):
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened():
                available_indices.append(i)
                cap.release()
            else:
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    available_indices.append(i)
                    cap.release()
        logger.info(f"Discovered {len(available_indices)} OpenCV cameras at indices: {available_indices}")
        return available_indices

    def add_opencv_camera(self, camera_id: str, device_index: int) -> bool:
        """Adds and connects an OpenCV camera."""
        if camera_id in self.cameras:
            logger.warning(f"Camera ID {camera_id} already exists.")
            return False
            
        camera = OpenCVCamera(camera_id, device_index)
        if camera.connect():
            self.cameras[camera_id] = camera
            return True
        return False

    def add_replay_camera(self, camera_id: str, image_dir: str, target_fps: float = 30.0) -> bool:
        """Adds and connects a replay camera from an image directory."""
        if camera_id in self.cameras:
            logger.warning(f"Camera ID {camera_id} already exists.")
            return False
            
        camera = ReplayCamera(camera_id, image_dir, target_fps)
        if camera.connect():
            self.cameras[camera_id] = camera
            return True
        return False

    def remove_camera(self, camera_id: str) -> None:
        """Disconnects and removes a camera."""
        if camera_id in self.cameras:
            self.cameras[camera_id].disconnect()
            del self.cameras[camera_id]
            logger.info(f"Removed camera {camera_id}")

    def start_all(self):
        """Starts streaming on all connected cameras."""
        for cam in self.cameras.values():
            cam.start_stream()

    def stop_all(self):
        """Stops streaming on all cameras."""
        for cam in self.cameras.values():
            cam.stop_stream()

    def get_camera(self, camera_id: str) -> Optional[BaseCamera]:
        return self.cameras.get(camera_id)

    def get_latest_frames(self) -> Dict[str, Any]:
        """Retrieves the latest frame from all active cameras."""
        frames = {}
        for cam_id, camera in self.cameras.items():
            frame = camera.get_frame()
            if frame and frame.is_valid:
                frames[cam_id] = frame
        return frames

    def get_system_status(self) -> Dict[str, Any]:
        """Aggregates status from all cameras."""
        status = {}
        for cam_id, camera in self.cameras.items():
            status[cam_id] = camera.get_status()
        return status

    def shutdown(self):
        """Disconnects all cameras cleanly."""
        self.stop_all()
        cam_ids = list(self.cameras.keys())
        for cam_id in cam_ids:
            self.remove_camera(cam_id)

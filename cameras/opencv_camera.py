import cv2
import time
import threading
from typing import Optional, Tuple, Dict, Any
from core.frame import Frame, FrameMetadata
from cameras.base_camera import BaseCamera
from utils.logger import logger

class OpenCVCamera(BaseCamera):
    """Camera backend using OpenCV VideoCapture for USB/Webcams."""
    
    def __init__(self, camera_id: str, device_index: int = 0):
        super().__init__(camera_id)
        self.device_index = device_index
        self.cap = None
        self._stop_event = threading.Event()
        self._capture_thread = None
        self._latest_frame: Optional[Frame] = None
        self._frame_lock = threading.Lock()
        self._frame_count = 0
        
        self._width = 640
        self._height = 480
        self._fps = 30.0

    def connect(self) -> bool:
        if self.is_connected:
            return True
            
        logger.info(f"Connecting to OpenCV camera {self.camera_id} at index {self.device_index}")
        # Use CAP_DSHOW on Windows for faster initialization and better controls if needed
        self.cap = cv2.VideoCapture(self.device_index, cv2.CAP_DSHOW)
        
        if not self.cap.isOpened():
            logger.error(f"Failed to open camera {self.camera_id} at index {self.device_index}")
            self.cap = cv2.VideoCapture(self.device_index) # fallback
            
        if not self.cap.isOpened():
            logger.error(f"Fallback also failed for {self.camera_id}")
            return False
            
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
        
        self._width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self._height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        self.is_connected = True
        logger.info(f"Camera {self.camera_id} connected. Resolution: {self._width}x{self._height}")
        return True

    def disconnect(self) -> None:
        self.stop_stream()
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.is_connected = False
        logger.info(f"Camera {self.camera_id} disconnected.")

    def start_stream(self) -> None:
        if not self.is_connected or self.is_streaming:
            return
            
        self._stop_event.clear()
        self._capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._capture_thread.start()
        self.is_streaming = True
        logger.info(f"Camera {self.camera_id} streaming started.")

    def stop_stream(self) -> None:
        if not self.is_streaming:
            return
            
        self._stop_event.set()
        if self._capture_thread is not None:
            self._capture_thread.join(timeout=2.0)
        self.is_streaming = False
        logger.info(f"Camera {self.camera_id} streaming stopped.")

    def _capture_loop(self):
        while not self._stop_event.is_set():
            if self.cap is None or not self.cap.isOpened():
                break
                
            ret, image = self.cap.read()
            timestamp = time.time()
            
            if ret:
                self._frame_count += 1
                metadata = FrameMetadata(
                    camera_id=self.camera_id,
                    frame_id=self._frame_count,
                    timestamp=timestamp,
                    width=image.shape[1],
                    height=image.shape[0]
                )
                frame = Frame(image=image, metadata=metadata)
                
                with self._frame_lock:
                    self._latest_frame = frame
            else:
                logger.warning(f"Camera {self.camera_id} failed to grab frame.")
                time.sleep(0.1)
                
    def get_frame(self, timeout: float = 1.0) -> Optional[Frame]:
        # Simple non-blocking grab for the latest frame
        with self._frame_lock:
            return self._latest_frame

    def set_exposure(self, exposure: float) -> bool:
        if self.cap:
            # OpenCV exposure values are often backend-specific (e.g., negative powers of 2 for DSHOW)
            return self.cap.set(cv2.CAP_PROP_EXPOSURE, exposure)
        return False

    def get_exposure(self) -> Optional[float]:
        if self.cap:
            return self.cap.get(cv2.CAP_PROP_EXPOSURE)
        return None

    def set_gain(self, gain: float) -> bool:
        if self.cap:
            return self.cap.set(cv2.CAP_PROP_GAIN, gain)
        return False

    def get_gain(self) -> Optional[float]:
        if self.cap:
            return self.cap.get(cv2.CAP_PROP_GAIN)
        return None

    def set_resolution(self, width: int, height: int) -> bool:
        self._width = width
        self._height = height
        if self.cap:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            self._width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self._height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return True
        return False

    def get_resolution(self) -> Tuple[int, int]:
        return (self._width, self._height)

    def get_status(self) -> Dict[str, Any]:
        return {
            "connected": self.is_connected,
            "streaming": self.is_streaming,
            "resolution": f"{self._width}x{self._height}",
            "frames_acquired": self._frame_count
        }

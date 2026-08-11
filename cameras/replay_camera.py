import cv2
import time
import threading
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
from core.frame import Frame, FrameMetadata
from cameras.base_camera import BaseCamera
from utils.logger import logger

class ReplayCamera(BaseCamera):
    """Camera backend that reads from a directory of images for simulation/replay."""
    
    def __init__(self, camera_id: str, image_dir: str, target_fps: float = 30.0):
        super().__init__(camera_id)
        self.image_dir = Path(image_dir)
        self.target_fps = target_fps
        self._image_files: List[Path] = []
        
        self._stop_event = threading.Event()
        self._capture_thread = None
        self._latest_frame: Optional[Frame] = None
        self._frame_lock = threading.Lock()
        
        self._frame_count = 0
        self._current_index = 0
        
        self._width = 0
        self._height = 0
        self._is_paused = False

    def connect(self) -> bool:
        if self.is_connected:
            return True
            
        logger.info(f"Connecting ReplayCamera {self.camera_id} to {self.image_dir}")
        if not self.image_dir.exists() or not self.image_dir.is_dir():
            logger.error(f"Image directory {self.image_dir} does not exist.")
            return False
            
        # Support basic image formats
        valid_extensions = {".jpg", ".jpeg", ".png", ".bmp"}
        self._image_files = sorted([
            f for f in self.image_dir.iterdir() 
            if f.is_file() and f.suffix.lower() in valid_extensions
        ])
        
        if not self._image_files:
            logger.error(f"No valid images found in {self.image_dir}")
            return False
            
        # Read the first image to get resolution
        first_img = cv2.imread(str(self._image_files[0]))
        if first_img is None:
            logger.error("Failed to read the first image.")
            return False
            
        self._height, self._width = first_img.shape[:2]
        self.is_connected = True
        logger.info(f"ReplayCamera {self.camera_id} connected. Found {len(self._image_files)} images. Resolution: {self._width}x{self._height}")
        return True

    def disconnect(self) -> None:
        self.stop_stream()
        self.is_connected = False
        logger.info(f"ReplayCamera {self.camera_id} disconnected.")

    def start_stream(self) -> None:
        if not self.is_connected or self.is_streaming:
            return
            
        self._stop_event.clear()
        self._is_paused = False
        self._capture_thread = threading.Thread(target=self._replay_loop, daemon=True)
        self._capture_thread.start()
        self.is_streaming = True
        logger.info(f"ReplayCamera {self.camera_id} streaming started.")

    def stop_stream(self) -> None:
        if not self.is_streaming:
            return
            
        self._stop_event.set()
        if self._capture_thread is not None:
            self._capture_thread.join(timeout=2.0)
        self.is_streaming = False
        logger.info(f"ReplayCamera {self.camera_id} streaming stopped.")
        
    def pause(self):
        self._is_paused = True
        
    def resume(self):
        self._is_paused = False

    def step(self):
        """Advance one frame when paused."""
        if self._is_paused:
            self._read_next_frame()

    def _read_next_frame(self):
        if not self._image_files:
            return
            
        img_path = self._image_files[self._current_index]
        image = cv2.imread(str(img_path))
        
        if image is not None:
            self._frame_count += 1
            metadata = FrameMetadata(
                camera_id=self.camera_id,
                frame_id=self._frame_count,
                timestamp=time.time(),
                width=image.shape[1],
                height=image.shape[0],
                additional_info={"filename": img_path.name}
            )
            frame = Frame(image=image, metadata=metadata)
            
            with self._frame_lock:
                self._latest_frame = frame
                
        # Loop playback
        self._current_index = (self._current_index + 1) % len(self._image_files)

    def _replay_loop(self):
        frame_time = 1.0 / max(0.1, self.target_fps)
        
        while not self._stop_event.is_set():
            start_time = time.time()
            
            if not self._is_paused:
                self._read_next_frame()
                
            elapsed = time.time() - start_time
            sleep_time = frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    def get_frame(self, timeout: float = 1.0) -> Optional[Frame]:
        with self._frame_lock:
            return self._latest_frame

    def set_exposure(self, exposure: float) -> bool:
        return False # Not supported in replay

    def get_exposure(self) -> Optional[float]:
        return None

    def set_gain(self, gain: float) -> bool:
        return False

    def get_gain(self) -> Optional[float]:
        return None

    def set_resolution(self, width: int, height: int) -> bool:
        # We could resize the frame in _read_next_frame, but for now we just keep native
        return False

    def get_resolution(self) -> Tuple[int, int]:
        return (self._width, self._height)

    def get_status(self) -> Dict[str, Any]:
        return {
            "connected": self.is_connected,
            "streaming": self.is_streaming,
            "paused": self._is_paused,
            "resolution": f"{self._width}x{self._height}",
            "frames_acquired": self._frame_count,
            "current_index": self._current_index,
            "total_images": len(self._image_files)
        }

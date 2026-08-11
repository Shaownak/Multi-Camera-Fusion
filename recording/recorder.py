import cv2
import json
import time
from pathlib import Path
from typing import Dict
from core.frame import Frame
from utils.logger import logger

class SessionRecorder:
    """Records synchronized camera frames and metadata to disk."""
    
    def __init__(self, base_dir: str = "recordings"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.is_recording = False
        self.session_dir = None
        self.metadata = {"frames": []}
        
    def start_recording(self, session_name: str = None):
        if self.is_recording:
            return
            
        if session_name is None:
            session_name = time.strftime("session_%Y%m%d_%H%M%S")
            
        self.session_dir = self.base_dir / session_name
        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.metadata = {"session_name": session_name, "start_time": time.time(), "frames": []}
        self.is_recording = True
        logger.info(f"Started recording session: {session_name}")

    def stop_recording(self):
        if not self.is_recording:
            return
            
        self.metadata["end_time"] = time.time()
        
        # Save metadata
        meta_path = self.session_dir / "metadata.json"
        with open(meta_path, "w") as f:
            json.dump(self.metadata, f, indent=4)
            
        self.is_recording = False
        logger.info(f"Stopped recording. Saved to {self.session_dir}")

    def record_frames(self, frames: Dict[str, Frame]):
        """Save a synchronized snapshot of frames."""
        if not self.is_recording or not frames:
            return
            
        timestamp = time.time()
        frame_group_meta = {"timestamp": timestamp, "cameras": {}}
        
        for cam_id, frame in frames.items():
            cam_dir = self.session_dir / cam_id
            cam_dir.mkdir(exist_ok=True)
            
            filename = f"frame_{frame.metadata.frame_id:08d}.png"
            filepath = cam_dir / filename
            
            # Write image
            cv2.imwrite(str(filepath), frame.image)
            
            # Record meta
            frame_group_meta["cameras"][cam_id] = {
                "file": filename,
                "frame_id": frame.metadata.frame_id,
                "exposure": frame.metadata.exposure,
                "gain": frame.metadata.gain
            }
            
        self.metadata["frames"].append(frame_group_meta)

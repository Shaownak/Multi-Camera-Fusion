from dataclasses import dataclass, field
from typing import Dict, Any, Optional
import numpy as np
import time

@dataclass
class FrameMetadata:
    camera_id: str
    frame_id: int
    timestamp: float
    width: int
    height: int
    exposure: Optional[float] = None
    gain: Optional[float] = None
    trigger_id: Optional[str] = None
    additional_info: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Frame:
    """Represents a single raw frame from a camera."""
    image: np.ndarray
    metadata: FrameMetadata
    
    @property
    def is_valid(self):
        return self.image is not None and self.image.size > 0

@dataclass
class InspectionFrame:
    """Represents a fused frame ready for AI processing or display."""
    fused_image: np.ndarray
    camera_frames: Dict[str, Frame]  # Source frames by camera_id
    calibration_profile: str
    metadata: Dict[str, Any] = field(default_factory=dict)

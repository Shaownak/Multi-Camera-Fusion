from abc import ABC, abstractmethod
from typing import Optional, Tuple, Dict, Any
from core.frame import Frame

class BaseCamera(ABC):
    """Abstract base class for all camera backends."""
    
    def __init__(self, camera_id: str):
        self.camera_id = camera_id
        self.is_connected = False
        self.is_streaming = False

    @abstractmethod
    def connect(self) -> bool:
        """Connect to the camera hardware/source."""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from the camera."""
        pass

    @abstractmethod
    def start_stream(self) -> None:
        """Start acquiring frames."""
        pass

    @abstractmethod
    def stop_stream(self) -> None:
        """Stop acquiring frames."""
        pass

    @abstractmethod
    def get_frame(self, timeout: float = 1.0) -> Optional[Frame]:
        """Get the latest frame from the camera."""
        pass

    @abstractmethod
    def set_exposure(self, exposure: float) -> bool:
        pass

    @abstractmethod
    def get_exposure(self) -> Optional[float]:
        pass

    @abstractmethod
    def set_gain(self, gain: float) -> bool:
        pass

    @abstractmethod
    def get_gain(self) -> Optional[float]:
        pass

    @abstractmethod
    def set_resolution(self, width: int, height: int) -> bool:
        pass

    @abstractmethod
    def get_resolution(self) -> Tuple[int, int]:
        pass

    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        """Return a dictionary of health/status information."""
        pass

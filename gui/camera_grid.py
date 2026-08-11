from PyQt5.QtWidgets import QWidget, QGridLayout, QLabel, QVBoxLayout, QFrame
from PyQt5.QtCore import Qt
import math
from typing import Dict
from gui.widgets.image_viewer import ImageViewer
import numpy as np

class CameraGrid(QWidget):
    """Displays a grid of multiple cameras."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QGridLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(2)
        
        self.viewers: Dict[str, ImageViewer] = {}
        self.labels: Dict[str, QLabel] = {}
        self.containers: Dict[str, QWidget] = {}

    def update_grid(self, camera_ids: list):
        """Rebuilds the grid layout based on the number of cameras."""
        # Clear existing layout
        for i in reversed(range(self.layout.count())): 
            widget = self.layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)
                
        self.viewers.clear()
        self.labels.clear()
        self.containers.clear()
        
        n_cameras = len(camera_ids)
        if n_cameras == 0:
            return
            
        cols = math.ceil(math.sqrt(n_cameras))
        
        for i, cam_id in enumerate(camera_ids):
            container = QFrame()
            container.setFrameStyle(QFrame.StyledPanel | QFrame.Plain)
            vbox = QVBoxLayout(container)
            vbox.setContentsMargins(2, 2, 2, 2)
            vbox.setSpacing(0)
            
            label = QLabel(f"{cam_id} - -- FPS")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("background-color: #333; color: white; padding: 2px;")
            
            viewer = ImageViewer()
            viewer.set_fit_to_window(True)
            
            vbox.addWidget(label)
            vbox.addWidget(viewer, 1) # stretch viewer
            
            self.viewers[cam_id] = viewer
            self.labels[cam_id] = label
            self.containers[cam_id] = container
            
            row = i // cols
            col = i % cols
            self.layout.addWidget(container, row, col)

    def update_frame(self, camera_id: str, image: np.ndarray, fps: float = 0.0):
        if camera_id in self.viewers:
            self.viewers[camera_id].set_image(image)
            # Just simple formatting for FPS
            self.labels[camera_id].setText(f"{camera_id} - {fps:.1f} FPS")

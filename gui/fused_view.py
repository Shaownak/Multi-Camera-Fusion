from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
import numpy as np
from gui.widgets.image_viewer import ImageViewer
from fusion.coordinate_mapper import CoordinateMapper

class FusedView(QWidget):
    """Widget to display the fused image and coordinate tooltips."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.viewer = ImageViewer()
        self.viewer.mouseMoved.connect(self.on_mouse_moved)
        
        self.info_label = QLabel("Pixel: (--, --) | Physical: (--, --) mm")
        self.info_label.setStyleSheet("background-color: #222; color: #0f0; padding: 4px; font-family: monospace;")
        self.info_label.setAlignment(Qt.AlignCenter)
        
        self.layout.addWidget(self.viewer, 1)
        self.layout.addWidget(self.info_label, 0)
        
        self.coordinate_mapper = None

    def set_coordinate_mapper(self, mapper: CoordinateMapper):
        self.coordinate_mapper = mapper

    def update_image(self, image: np.ndarray):
        self.viewer.set_image(image)
        
    def on_mouse_moved(self, px, py):
        if self.coordinate_mapper:
            world_x, world_y = self.coordinate_mapper.pixel_to_world(px, py)
            self.info_label.setText(f"Pixel: ({px}, {py}) | Physical: ({world_x:.2f}, {world_y:.2f}) mm")
        else:
            self.info_label.setText(f"Pixel: ({px}, {py}) | Physical: (--, --) mm")

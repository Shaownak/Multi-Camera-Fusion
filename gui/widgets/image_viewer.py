import cv2
import numpy as np
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PyQt5.QtGui import QImage, QPixmap, QPainter
from PyQt5.QtCore import Qt, pyqtSignal, QPointF

class ImageViewer(QGraphicsView):
    """Reusable image viewer with pan, zoom, and coordinate tracking."""
    
    # Signal emitted when mouse moves over the image: (pixel_x, pixel_y)
    mouseMoved = pyqtSignal(int, int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        self.pixmap_item = QGraphicsPixmapItem()
        self.scene.addItem(self.pixmap_item)
        
        self.setRenderHint(QPainter.Antialiasing)
        self.setRenderHint(QPainter.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setMouseTracking(True)
        
        self._zoom_factor = 1.15
        self._current_image = None
        self._fit_to_window = True

    def set_image(self, image: np.ndarray):
        """Sets the image from an OpenCV BGR numpy array."""
        self._current_image = image
        if image is None or image.size == 0:
            return
            
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        
        # We MUST .copy() the QImage so it owns the memory, because rgb_image will be garbage collected
        qimg = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
        
        pixmap = QPixmap.fromImage(qimg)
        self.pixmap_item.setPixmap(pixmap)
        self.scene.setSceneRect(0, 0, w, h)
        
        if self._fit_to_window:
            self.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

    def set_fit_to_window(self, state: bool):
        self._fit_to_window = state
        if state and self._current_image is not None:
            self.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

    def wheelEvent(self, event):
        """Handle zooming."""
        self._fit_to_window = False
        if event.angleDelta().y() > 0:
            factor = self._zoom_factor
        else:
            factor = 1.0 / self._zoom_factor
        
        self.scale(factor, factor)

    def mouseMoveEvent(self, event):
        """Track mouse coordinates in image pixel space."""
        super().mouseMoveEvent(event)
        
        scene_pos = self.mapToScene(event.pos())
        x, y = int(scene_pos.x()), int(scene_pos.y())
        
        if self._current_image is not None:
            h, w = self._current_image.shape[:2]
            if 0 <= x < w and 0 <= y < h:
                self.mouseMoved.emit(x, y)

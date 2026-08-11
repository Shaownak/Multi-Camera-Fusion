import sys
import time
from PyQt5.QtWidgets import (
    QMainWindow, QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QDockWidget, QLabel, QAction, QMenuBar, QMenu, QStatusBar,
    QInputDialog, QTabWidget
)
from PyQt5.QtCore import Qt, QTimer
from gui.camera_grid import CameraGrid
from gui.calibration_wizard import CalibrationWizard
from gui.fused_view import FusedView
from core.camera_manager import CameraManager
from calibration.calibration_manager import CalibrationManager as CalibManager
from fusion.fusion_engine import FusionEngine
from recording.recorder import SessionRecorder
from utils.logger import logger

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Multi-Camera Fabric Inspection System")
        self.resize(1200, 800)
        
        self.camera_manager = CameraManager()
        self.calibration_manager = CalibManager()
        self.fusion_engine = FusionEngine(self.calibration_manager)
        self.recorder = SessionRecorder()
        
        # Load default synthetic profile if exists
        self.calibration_manager.load_system_profile("synthetic")
        
        # Central widget (Tabs for Grid and Fusion)
        self.tabs = QTabWidget()
        
        self.camera_grid = CameraGrid()
        self.tabs.addTab(self.camera_grid, "Multi-Camera Grid")
        
        self.fused_view = FusedView()
        self.fused_view.set_coordinate_mapper(self.fusion_engine.mapper)
        self.tabs.addTab(self.fused_view, "Fused View")
        
        self.setCentralWidget(self.tabs)
        
        self.setup_menu()
        self.setup_docks()
        self.setup_statusbar()
        
        # Frame processing timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frames)
        self.timer.start(33) # ~30 fps gui update
        
        self.last_frame_times = {}

    def update_frames(self):
        frames = self.camera_manager.get_latest_frames()
        current_time = time.time()
        
        # Update grid
        if self.tabs.currentWidget() == self.camera_grid:
            for cam_id, frame in frames.items():
                fps = 0.0
                if cam_id in self.last_frame_times:
                    dt = current_time - self.last_frame_times[cam_id]
                    if dt > 0:
                        fps = 1.0 / dt
                self.last_frame_times[cam_id] = current_time
                self.camera_grid.update_frame(cam_id, frame.image, fps)
                
        # Update fusion
        elif self.tabs.currentWidget() == self.fused_view:
            inspection_frame = self.fusion_engine.fuse(frames, profile_name="synthetic")
            self.fused_view.update_image(inspection_frame.fused_image)
            
        # Record frames if recording
        if self.recorder.is_recording:
            self.recorder.record_frames(frames)

    def setup_menu(self):
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu("File")
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Cameras Menu
        cameras_menu = menubar.addMenu("Cameras")
        add_camera_action = QAction("Add OpenCV Camera...", self)
        add_camera_action.triggered.connect(self.add_opencv_camera)
        cameras_menu.addAction(add_camera_action)
        
        remove_camera_action = QAction("Remove Camera...", self)
        remove_camera_action.triggered.connect(self.remove_camera)
        cameras_menu.addAction(remove_camera_action)
        
        load_synthetic_action = QAction("Load Synthetic Replay", self)
        load_synthetic_action.triggered.connect(self.load_synthetic_replay)
        cameras_menu.addAction(load_synthetic_action)
        
        # Calibration Menu
        calibration_menu = menubar.addMenu("Calibration")
        run_wizard_action = QAction("Calibration Wizard...", self)
        run_wizard_action.triggered.connect(self.run_calibration_wizard)
        calibration_menu.addAction(run_wizard_action)
        
        # Fusion Menu
        fusion_menu = menubar.addMenu("Fusion")
        
        # Tools Menu
        tools_menu = menubar.addMenu("Tools")
        start_rec_action = QAction("Start Recording", self)
        start_rec_action.triggered.connect(lambda: self.recorder.start_recording())
        tools_menu.addAction(start_rec_action)
        
        stop_rec_action = QAction("Stop Recording", self)
        stop_rec_action.triggered.connect(lambda: self.recorder.stop_recording())
        tools_menu.addAction(stop_rec_action)
        
        # Settings Menu
        settings_menu = menubar.addMenu("Settings")

    def setup_docks(self):
        # Camera Panel (Left)
        self.camera_dock = QDockWidget("Camera Panel", self)
        self.camera_dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        camera_widget = QWidget()
        camera_layout = QVBoxLayout(camera_widget)
        camera_layout.addWidget(QLabel("CAM_01 (Placeholder)\nCAM_02 (Placeholder)"))
        self.camera_dock.setWidget(camera_widget)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.camera_dock)

        # System Panel (Right)
        self.system_dock = QDockWidget("System Panel", self)
        self.system_dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        system_widget = QWidget()
        system_layout = QVBoxLayout(system_widget)
        system_layout.addWidget(QLabel("FPS: --\nResolution: --\nCamera Status: --\nSystem Status: READY"))
        self.system_dock.setWidget(system_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, self.system_dock)
        
        # Diagnostics/Logs Panel (Bottom)
        self.diagnostics_dock = QDockWidget("Diagnostics & Logs", self)
        self.diagnostics_dock.setAllowedAreas(Qt.BottomDockWidgetArea)
        diagnostics_widget = QWidget()
        diagnostics_layout = QVBoxLayout(diagnostics_widget)
        diagnostics_layout.addWidget(QLabel("Logs / Warnings..."))
        self.diagnostics_dock.setWidget(diagnostics_widget)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.diagnostics_dock)

    def setup_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("System Initialized and Ready")

    def add_opencv_camera(self):
        device_index, ok = QInputDialog.getInt(self, "Add OpenCV Camera", "Device Index:", 0, 0, 10, 1)
        if ok:
            cam_id = f"CAM_{device_index:02d}"
            success = self.camera_manager.add_opencv_camera(cam_id, device_index)
            if success:
                self.camera_manager.get_camera(cam_id).start_stream()
                self.camera_grid.update_grid(list(self.camera_manager.cameras.keys()))
                self.status.showMessage(f"Added camera {cam_id}")
            else:
                self.status.showMessage(f"Failed to add camera {cam_id}")

    def remove_camera(self):
        cameras = list(self.camera_manager.cameras.keys())
        if not cameras:
            self.status.showMessage("No cameras to remove.")
            return
            
        cam_id, ok = QInputDialog.getItem(self, "Remove Camera", "Select Camera:", cameras, 0, False)
        if ok and cam_id:
            self.camera_manager.remove_camera(cam_id)
            self.camera_grid.update_grid(list(self.camera_manager.cameras.keys()))
            self.status.showMessage(f"Removed camera {cam_id}")

    def load_synthetic_replay(self):
        cams = ["CAM_01", "CAM_02", "CAM_03", "CAM_04"]
        import os
        base_dir = "recordings/synthetic_dataset"
        if not os.path.exists(base_dir):
            self.status.showMessage("Synthetic dataset not found. Run synthetic_generator.py first.")
            return
            
        for c in cams:
            self.camera_manager.add_replay_camera(c, os.path.join(base_dir, c), target_fps=10.0)
            self.camera_manager.get_camera(c).start_stream()
            
        self.camera_grid.update_grid(list(self.camera_manager.cameras.keys()))
        self.status.showMessage("Loaded synthetic 4-camera replay.")

    def run_calibration_wizard(self):
        wizard = CalibrationWizard(self.camera_manager, self.calibration_manager, self)
        wizard.exec_()

    def closeEvent(self, event):
        self.camera_manager.shutdown()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

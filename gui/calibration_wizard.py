import sys
from PyQt5.QtWidgets import (
    QWizard, QWizardPage, QVBoxLayout, QLabel, 
    QComboBox, QPushButton, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt
from calibration.calibration_manager import CalibrationManager
from utils.logger import logger

class CalibrationWizard(QWizard):
    """Wizard for guiding the user through camera calibration."""
    
    def __init__(self, camera_manager, calibration_manager: CalibrationManager, parent=None):
        super().__init__(parent)
        self.camera_manager = camera_manager
        self.calibration_manager = calibration_manager
        
        self.setWindowTitle("Camera Calibration Wizard")
        self.resize(600, 400)
        
        self.addPage(IntroPage())
        self.addPage(SelectCameraPage(self.camera_manager))
        self.addPage(IntrinsicCalibrationPage())
        self.addPage(GlobalPlanePage())
        self.addPage(SaveProfilePage(self.calibration_manager))

class IntroPage(QWizardPage):
    def __init__(self):
        super().__init__()
        self.setTitle("Welcome to the Calibration Wizard")
        layout = QVBoxLayout()
        label = QLabel("This wizard will guide you through the process of:\n\n"
                       "1. Selecting cameras\n"
                       "2. Intrinsic calibration (Checkerboard)\n"
                       "3. Global plane mapping (Homography)\n"
                       "4. Saving the calibration profile.")
        layout.addWidget(label)
        self.setLayout(layout)

class SelectCameraPage(QWizardPage):
    def __init__(self, camera_manager):
        super().__init__()
        self.camera_manager = camera_manager
        self.setTitle("Select Camera")
        
        layout = QVBoxLayout()
        self.camera_combo = QComboBox()
        self.update_cameras()
        
        layout.addWidget(QLabel("Select a camera to calibrate:"))
        layout.addWidget(self.camera_combo)
        self.setLayout(layout)
        
    def update_cameras(self):
        self.camera_combo.clear()
        self.camera_combo.addItems(list(self.camera_manager.cameras.keys()))

class IntrinsicCalibrationPage(QWizardPage):
    def __init__(self):
        super().__init__()
        self.setTitle("Intrinsic Calibration")
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Place the checkerboard in front of the camera.\n"
                                "(Placeholder for actual capture logic)"))
        self.setLayout(layout)

class GlobalPlanePage(QWizardPage):
    def __init__(self):
        super().__init__()
        self.setTitle("Global Plane Calibration")
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Place the global coordinate markers.\n"
                                "(Placeholder for actual capture logic)"))
        self.setLayout(layout)

class SaveProfilePage(QWizardPage):
    def __init__(self, calibration_manager):
        super().__init__()
        self.calibration_manager = calibration_manager
        self.setTitle("Save Calibration Profile")
        layout = QVBoxLayout()
        
        self.save_btn = QPushButton("Save Profile As...")
        self.save_btn.clicked.connect(self.save_profile)
        
        layout.addWidget(QLabel("Calibration complete. Save your profile."))
        layout.addWidget(self.save_btn)
        self.setLayout(layout)

    def save_profile(self):
        name, _ = QFileDialog.getSaveFileName(self, "Save Profile", str(self.calibration_manager.profiles_dir), "YAML Files (*.yaml)")
        if name:
            profile_name = Path(name).stem
            self.calibration_manager.save_system_profile(profile_name)
            QMessageBox.information(self, "Success", f"Profile '{profile_name}' saved.")

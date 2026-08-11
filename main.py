import sys
from PyQt5.QtWidgets import QApplication
from gui.main_window import MainWindow
from utils.logger import logger

def main():
    logger.info("Starting Multi-Camera Fabric Inspection System...")
    app = QApplication(sys.argv)
    
    # Apply a modern dark theme stylesheet
    app.setStyle("Fusion")
    dark_stylesheet = """
    QMainWindow {
        background-color: #1e1e1e;
        color: #ffffff;
    }
    QWidget {
        background-color: #1e1e1e;
        color: #ffffff;
        font-family: 'Segoe UI', Arial, sans-serif;
    }
    QMenuBar {
        background-color: #2d2d30;
        color: #ffffff;
    }
    QMenuBar::item:selected {
        background-color: #3e3e42;
    }
    QMenu {
        background-color: #2d2d30;
        color: #ffffff;
        border: 1px solid #3e3e42;
    }
    QMenu::item:selected {
        background-color: #007acc;
    }
    QDockWidget {
        titlebar-close-icon: url(close.png);
        titlebar-normal-icon: url(float.png);
    }
    QDockWidget::title {
        background: #2d2d30;
        text-align: center;
        padding: 5px;
        color: #ffffff;
        font-weight: bold;
    }
    QLabel {
        color: #cccccc;
    }
    QTabWidget::pane {
        border: 1px solid #3e3e42;
        background: #1e1e1e;
    }
    QTabBar::tab {
        background: #2d2d30;
        color: #cccccc;
        padding: 8px 16px;
        border: 1px solid #3e3e42;
        border-bottom-color: transparent;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
    }
    QTabBar::tab:selected {
        background: #1e1e1e;
        color: #ffffff;
        border-top: 2px solid #007acc;
    }
    QStatusBar {
        background: #007acc;
        color: #ffffff;
        font-weight: bold;
    }
    QPushButton {
        background-color: #007acc;
        color: white;
        border: none;
        padding: 6px 12px;
        border-radius: 3px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #0098ff;
    }
    """
    app.setStyleSheet(dark_stylesheet)
    
    # Initialize the main window
    window = MainWindow()
    window.show()
    
    # Execute the application loop
    exit_code = app.exec_()
    logger.info(f"System shutting down with exit code {exit_code}.")
    sys.exit(exit_code)

if __name__ == "__main__":
    main()

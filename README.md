# Multi-Camera Fabric Inspection System

A Python, PyQt5, and OpenCV-based multi-camera inspection system. The software takes overlapping views from multiple lower-cost cameras and fuses them into one unified, high-resolution view of a stationary fabric/garment. 

## System Architecture

The architecture is highly modular, splitting concerns into discrete components:
- **Core / Camera Manager**: Discovery, thread-safe frame acquisition, synchronization.
- **Calibration Subsystem**: Intrinsic calibration, Global planar coordinate calibration (Homography).
- **Fusion Engine**: Maps pixels to world coordinates, undistorts, warps via homography, and blends images together.
- **GUI**: Separated from core processing. Contains multiple views (Single, Grid, Fused).
- **Recording / Replay**: Allows simulated hardware-free operation.

## Installation

1. Create a Python 3.11+ virtual environment.
2. `pip install -r requirements.txt`

## How to Run

```bash
python main.py
```

### Replay Mode (No physical cameras required)

1. First, generate the synthetic dataset:
   `python utils/synthetic_generator.py`
2. Start the application:
   `python main.py`
3. Go to the menu: `Cameras -> Load Synthetic Replay`
4. Switch the main view tab to **Fused View** to see the cameras seamlessly stitched.

## Adding Cameras

1. Run the application.
2. In the `Cameras` menu, select `Add OpenCV Camera...`.
3. Provide the device index (e.g., 0, 1, 2) to connect the camera.

## Calibration Workflow

1. Open `Calibration -> Calibration Wizard...`.
2. Follow the wizard steps (Currently a skeleton UI outlining the 4-step process).
3. The wizard requires an intrinsic check with a checkerboard and a global physical coordinate mapping phase (homography). 
4. The calibration profile is saved as a YAML file in `calibration_profiles/` and used by the Fusion Engine.

## Recording and Replay

Use the `Tools` menu to Start and Stop recording. Frame sets and metadata will be saved into the `recordings/` directory with a timestamped folder.

## Future AI Integration

The `FusionEngine.fuse()` method returns an `InspectionFrame` object containing the fully fused global image array, as well as dictionary references to the original individual camera frames, the calibration profile, and metadata. An AI module can consume this object directly, run inference on the fused image, and use the `CoordinateMapper` to trace bounding box defect pixels back to exact physical world coordinates (mm) or to original camera sources.

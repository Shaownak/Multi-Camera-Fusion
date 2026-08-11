import cv2
import numpy as np
from pathlib import Path
import yaml
from utils.logger import logger

def generate_synthetic_dataset(output_dir: str = "recordings/synthetic_dataset"):
    """Generates a synthetic 4-camera dataset observing a moving checkerboard and fabric."""
    out_dir = Path(output_dir)
    
    cams = ["CAM_01", "CAM_02", "CAM_03", "CAM_04"]
    for c in cams:
        (out_dir / c).mkdir(parents=True, exist_ok=True)
        
    width, height = 800, 600
    
    # Create a large "fabric" image
    fabric = np.ones((1200, 1600, 3), dtype=np.uint8) * 200
    cv2.putText(fabric, "SYNTHETIC FABRIC", (400, 600), cv2.FONT_HERSHEY_SIMPLEX, 5, (100, 100, 100), 10)
    
    # Generate frames
    for i in range(10):
        # Simulate slight movement
        offset_x = int(np.sin(i * 0.5) * 20)
        
        # Crop 4 overlapping regions
        # CAM_01: Top Left
        c1 = fabric[0:height, 0:width].copy()
        # CAM_02: Top Right (overlap 200px)
        c2 = fabric[0:height, width-200:2*width-200].copy()
        # CAM_03: Bottom Left (overlap 200px)
        c3 = fabric[height-200:2*height-200, 0:width].copy()
        # CAM_04: Bottom Right
        c4 = fabric[height-200:2*height-200, width-200:2*width-200].copy()
        
        # Add some noise/text to show it's moving/live
        for idx, img in enumerate([c1, c2, c3, c4]):
            cv2.putText(img, f"Frame {i}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            filepath = out_dir / cams[idx] / f"frame_{i:08d}.png"
            cv2.imwrite(str(filepath), img)
            
    # Generate fake calibration profile mapping these exactly
    profile_data = {"cameras": {}}
    
    # Define ideal homographies mapping them back to the 1600x1200 canvas
    # The warper uses output scale, let's say 1mm = 1px for simplicity
    H1 = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=np.float64)
    H2 = np.array([[1, 0, width-200], [0, 1, 0], [0, 0, 1]], dtype=np.float64)
    H3 = np.array([[1, 0, 0], [0, 1, height-200], [0, 0, 1]], dtype=np.float64)
    H4 = np.array([[1, 0, width-200], [0, 1, height-200], [0, 0, 1]], dtype=np.float64)
    
    # No distortion
    camera_matrix = [[800, 0, 400], [0, 800, 300], [0, 0, 1]]
    dist_coeffs = [0, 0, 0, 0, 0]
    
    for idx, H in enumerate([H1, H2, H3, H4]):
        profile_data["cameras"][cams[idx]] = {
            "intrinsic": {
                "camera_matrix": camera_matrix,
                "dist_coeffs": dist_coeffs,
                "image_size": [width, height],
                "reprojection_error": 0.0
            },
            "extrinsic": {
                "homography_matrix": H.tolist(),
                "scale_x": 1.0,
                "scale_y": 1.0
            }
        }
        
    Path("calibration_profiles").mkdir(exist_ok=True)
    with open("calibration_profiles/synthetic.yaml", "w") as f:
        yaml.dump(profile_data, f)
        
    logger.info(f"Synthetic dataset created at {out_dir}")
    logger.info(f"Synthetic calibration profile created at calibration_profiles/synthetic.yaml")

if __name__ == "__main__":
    generate_synthetic_dataset()

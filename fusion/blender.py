import cv2
import numpy as np
from typing import List, Tuple

class Blender:
    """Blends multiple warped images together."""
    
    def __init__(self, blend_mode: str = "feather"):
        self.blend_mode = blend_mode
        
    def blend(self, images: List[np.ndarray], masks: List[np.ndarray], out_shape: Tuple[int, int]) -> np.ndarray:
        if not images:
            return np.zeros((out_shape[1], out_shape[0], 3), dtype=np.uint8)
            
        if self.blend_mode == "hard":
            return self._blend_hard(images, masks, out_shape)
        elif self.blend_mode == "feather":
            return self._blend_feather(images, masks, out_shape)
        else:
            return self._blend_hard(images, masks, out_shape)

    def _blend_hard(self, images: List[np.ndarray], masks: List[np.ndarray], out_shape: Tuple[int, int]) -> np.ndarray:
        # Simple overwrite blending
        out_img = np.zeros((out_shape[1], out_shape[0], 3), dtype=np.uint8)
        
        for img, mask in zip(images, masks):
            # Where mask is > 0, overwrite out_img
            indices = mask > 0
            out_img[indices] = img[indices]
            
        return out_img

    def _blend_feather(self, images: List[np.ndarray], masks: List[np.ndarray], out_shape: Tuple[int, int]) -> np.ndarray:
        # Feather blending using distance transform for weights
        out_img_float = np.zeros((out_shape[1], out_shape[0], 3), dtype=np.float32)
        weight_sum = np.zeros((out_shape[1], out_shape[0], 1), dtype=np.float32)
        
        for img, mask in zip(images, masks):
            # Calculate distance to edge
            dist = cv2.distanceTransform(mask, cv2.DIST_L2, 3)
            # Normalize dist slightly to avoid tiny weights dominating
            dist = dist / (dist.max() + 1e-5)
            dist_3ch = np.expand_dims(dist, axis=2)
            
            out_img_float += img.astype(np.float32) * dist_3ch
            weight_sum += dist_3ch
            
        # Avoid division by zero
        weight_sum[weight_sum == 0] = 1.0
        
        out_img_float = out_img_float / weight_sum
        return np.clip(out_img_float, 0, 255).astype(np.uint8)

import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import torch

# ==========================================
# SCIENTIFIC VISUALIZATION SYSTEM (Numpy)
# ==========================================

class FeatureExtractor:
    @staticmethod
    def calculate_ndvi(nir, red):
        return np.clip((nir - red) / (nir + red + 1e-8), -1, 1)

class HeatmapGenerator:
    @staticmethod
    def generate_risk_heatmap(risk_map, output_path, region_name='Forest'):
        """Visualizes fire risk probabilities spatially"""
        # Ensure input is numpy
        if not isinstance(risk_map, np.ndarray):
            risk_map = np.array(risk_map, dtype=np.float32)
            
        plt.figure(figsize=(10, 8))
        sns.heatmap(risk_map, cmap='YlOrRd', vmin=0, vmax=1)
        plt.title(f'Scientific Fire Risk: {region_name}')
        plt.savefig(output_path, bbox_inches='tight')
        plt.close()

class SegmentationGenerator:
    @staticmethod
    def generate_segmentation_mask(image_tensor, fire_prob, output_path):
        """Creates a Fire-Alert overlay mask"""
        try:
            # Handle image
            if hasattr(image_tensor, 'detach'):
                img = image_tensor.detach().cpu().numpy().transpose(1, 2, 0)
            else:
                img = np.array(image_tensor).transpose(1, 2, 0)
                
            # Handle probability
            f_prob = float(fire_prob.item()) if hasattr(fire_prob, 'item') else float(fire_prob)
            
            # 2. Process
            mask = img[:, :, 0] * f_prob 
            binary_mask = (mask > 0.4).astype(np.float32)
            
            h, w = binary_mask.shape
            overlay = np.zeros((h, w, 4), dtype=np.float32)
            overlay[:, :, 0] = 1.0  # Red
            overlay[:, :, 3] = binary_mask * 0.6  # Alpha
            
            plt.figure(figsize=(8, 8))
            plt.imshow(img)
            plt.imshow(overlay, interpolation='bilinear')
            plt.axis('off')
            plt.savefig(output_path, bbox_inches='tight', transparent=True)
            plt.close()
        except Exception as e:
            print(f"Visualization Error: {e}")

def preprocess_satellite_image(image_path, target_size=(256, 256)):
    """Standard PIL to Tensor conversion"""
    img = Image.open(image_path).convert('RGB').resize(target_size)
    img_array = np.array(img, dtype=np.float32) / 255.0
    return torch.from_numpy(img_array).permute(2, 0, 1)

"""
Image Preprocessor - Handles image preprocessing for AI analysis
Optimizes images for defect detection models
"""

import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter
import logging
from typing import Tuple, Optional, Dict, Any

logger = logging.getLogger(__name__)

class ImagePreprocessor:
    """
    Preprocesses images for optimal AI defect detection
    Handles various image formats, lighting conditions, and quality enhancement
    """
    
    def __init__(self):
        self.target_size = (224, 224)  # Standard input size for most models
        self.max_image_size = (1920, 1080)  # Maximum size to prevent memory issues
        self.min_image_size = (100, 100)   # Minimum size for meaningful analysis
        
    def preprocess(self, image: Image.Image, enhance_quality: bool = True) -> np.ndarray:
        """
        Main preprocessing pipeline for images
        
        Args:
            image: PIL Image object
            enhance_quality: Whether to apply quality enhancement filters
            
        Returns:
            Preprocessed image as numpy array
        """
        try:
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Validate image size
            if not self._is_valid_size(image):
                image = self._resize_to_valid_range(image)
            
            # Enhance image quality if requested
            if enhance_quality:
                image = self._enhance_image_quality(image)
            
            # Resize to target size for model input
            image = image.resize(self.target_size, Image.Resampling.LANCZOS)
            
            # Convert to numpy array
            image_array = np.array(image)
            
            # Normalize pixel values to [0, 1]
            image_array = image_array.astype(np.float32) / 255.0
            
            return image_array
            
        except Exception as e:
            logger.error(f"Image preprocessing failed: {str(e)}")
            # Return a black image as fallback
            return np.zeros((*self.target_size, 3), dtype=np.float32)
    
    def _is_valid_size(self, image: Image.Image) -> bool:
        """Check if image size is within acceptable range"""
        width, height = image.size
        
        if width < self.min_image_size[0] or height < self.min_image_size[1]:
            return False
        if width > self.max_image_size[0] or height > self.max_image_size[1]:
            return False
            
        return True
    
    def _resize_to_valid_range(self, image: Image.Image) -> Image.Image:
        """Resize image to valid range while maintaining aspect ratio"""
        width, height = image.size
        
        # If too small, resize to minimum size
        if width < self.min_image_size[0] or height < self.min_image_size[1]:
            scale = max(self.min_image_size[0] / width, self.min_image_size[1] / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # If too large, resize to maximum size
        if width > self.max_image_size[0] or height > self.max_image_size[1]:
            scale = min(self.max_image_size[0] / width, self.max_image_size[1] / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
    
    def _enhance_image_quality(self, image: Image.Image) -> Image.Image:
        """Apply quality enhancement filters to improve defect detection"""
        try:
            # Calculate image statistics for adaptive enhancement
            image_array = np.array(image)
            brightness = np.mean(image_array)
            contrast = np.std(image_array)
            
            # Adaptive brightness adjustment
            if brightness < 100:  # Dark image
                enhancer = ImageEnhance.Brightness(image)
                image = enhancer.enhance(1.2)
            elif brightness > 180:  # Bright image
                enhancer = ImageEnhance.Brightness(image)
                image = enhancer.enhance(0.9)
            
            # Adaptive contrast adjustment
            if contrast < 30:  # Low contrast
                enhancer = ImageEnhance.Contrast(image)
                image = enhancer.enhance(1.3)
            elif contrast > 80:  # High contrast
                enhancer = ImageEnhance.Contrast(image)
                image = enhancer.enhance(0.9)
            
            # Sharpen slightly to enhance defect visibility
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.1)
            
            # Reduce noise with gentle filter
            image = image.filter(ImageFilter.MedianFilter(size=3))
            
            return image
            
        except Exception as e:
            logger.warning(f"Image enhancement failed: {str(e)}")
            return image  # Return original if enhancement fails
    
    def preprocess_for_analysis(self, image: Image.Image, analysis_type: str = 'defect_detection') -> Dict[str, np.ndarray]:
        """
        Preprocess image for specific analysis types
        
        Args:
            image: Input PIL Image
            analysis_type: Type of analysis ('defect_detection', 'crack_analysis', 'surface_quality')
            
        Returns:
            Dictionary containing different preprocessed versions
        """
        results = {}
        
        try:
            # Standard preprocessing
            results['standard'] = self.preprocess(image, enhance_quality=True)
            
            # Analysis-specific preprocessing
            if analysis_type == 'crack_analysis':
                results['edges'] = self._preprocess_for_crack_detection(image)
            elif analysis_type == 'surface_quality':
                results['texture'] = self._preprocess_for_texture_analysis(image)
            elif analysis_type == 'color_analysis':
                results['color'] = self._preprocess_for_color_analysis(image)
            
            return results
            
        except Exception as e:
            logger.error(f"Specialized preprocessing failed: {str(e)}")
            return {'standard': self.preprocess(image)}
    
    def _preprocess_for_crack_detection(self, image: Image.Image) -> np.ndarray:
        """Preprocess image specifically for crack detection"""
        # Convert to grayscale
        gray_image = image.convert('L')
        
        # Resize to target size
        gray_image = gray_image.resize(self.target_size, Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        image_array = np.array(gray_image)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(image_array, (5, 5), 0)
        
        # Apply adaptive histogram equalization
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(blurred)
        
        # Normalize
        enhanced = enhanced.astype(np.float32) / 255.0
        
        # Add channel dimension for consistency
        return np.expand_dims(enhanced, axis=-1)
    
    def _preprocess_for_texture_analysis(self, image: Image.Image) -> np.ndarray:
        """Preprocess image for texture and surface quality analysis"""
        # Convert to LAB color space for better texture analysis
        image_array = np.array(image)
        lab_image = cv2.cvtColor(image_array, cv2.COLOR_RGB2LAB)
        
        # Resize
        lab_image = cv2.resize(lab_image, self.target_size, interpolation=cv2.INTER_LANCZOS4)
        
        # Enhance L channel (lightness) for texture visibility
        lab_image[:, :, 0] = cv2.equalizeHist(lab_image[:, :, 0])
        
        # Convert back to RGB
        rgb_image = cv2.cvtColor(lab_image, cv2.COLOR_LAB2RGB)
        
        # Normalize
        return rgb_image.astype(np.float32) / 255.0
    
    def _preprocess_for_color_analysis(self, image: Image.Image) -> np.ndarray:
        """Preprocess image for color-based defect detection"""
        # Preserve original colors but enhance saturation
        enhancer = ImageEnhance.Color(image)
        enhanced_image = enhancer.enhance(1.2)
        
        # Resize
        enhanced_image = enhanced_image.resize(self.target_size, Image.Resampling.LANCZOS)
        
        # Convert to numpy and normalize
        image_array = np.array(enhanced_image)
        return image_array.astype(np.float32) / 255.0
    
    def analyze_image_properties(self, image: Image.Image) -> Dict[str, Any]:
        """
        Analyze image properties to determine optimal preprocessing strategy
        
        Returns:
            Dictionary containing image analysis results
        """
        try:
            image_array = np.array(image)
            
            # Basic properties
            height, width = image_array.shape[:2]
            channels = image_array.shape[2] if len(image_array.shape) > 2 else 1
            
            # Quality metrics
            brightness = np.mean(image_array)
            contrast = np.std(image_array)
            
            # Calculate sharpness (variance of Laplacian)
            gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY) if channels > 1 else image_array
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Noise estimation (using high-frequency components)
            noise_estimate = np.std(cv2.GaussianBlur(gray, (5, 5), 0) - gray)
            
            return {
                'dimensions': (width, height),
                'channels': channels,
                'brightness': float(brightness),
                'contrast': float(contrast),
                'sharpness': float(laplacian_var),
                'noise_level': float(noise_estimate),
                'is_blurry': laplacian_var < 100,
                'is_dark': brightness < 80,
                'is_bright': brightness > 200,
                'is_low_contrast': contrast < 40,
                'needs_enhancement': laplacian_var < 100 or contrast < 40 or brightness < 80
            }
            
        except Exception as e:
            logger.error(f"Image property analysis failed: {str(e)}")
            return {
                'dimensions': (0, 0),
                'channels': 0,
                'brightness': 0.0,
                'contrast': 0.0,
                'sharpness': 0.0,
                'noise_level': 0.0,
                'is_blurry': True,
                'is_dark': False,
                'is_bright': False,
                'is_low_contrast': True,
                'needs_enhancement': True
            }
    
    def get_preprocessing_config(self) -> Dict[str, Any]:
        """Get current preprocessing configuration"""
        return {
            'target_size': self.target_size,
            'max_image_size': self.max_image_size,
            'min_image_size': self.min_image_size,
            'supported_formats': ['RGB', 'RGBA', 'L', 'P'],
            'enhancement_enabled': True,
            'noise_reduction_enabled': True
        }

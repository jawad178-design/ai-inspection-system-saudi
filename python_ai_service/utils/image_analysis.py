"""
Image Analysis Utility
Provides advanced image analysis capabilities for construction inspection
"""

import cv2
import numpy as np
from PIL import Image
import logging
from typing import Dict, List, Tuple, Any, Optional

logger = logging.getLogger(__name__)

class ImageAnalyzer:
    """
    Advanced image analysis for construction defect detection
    Provides context analysis, quality assessment, and feature extraction
    """
    
    def __init__(self):
        self.quality_thresholds = {
            'sharpness_min': 100,
            'brightness_min': 50,
            'brightness_max': 200,
            'contrast_min': 30
        }
        
    def analyze_image_context(self, image: Image.Image, category: str) -> Dict[str, Any]:
        """
        Analyze image context and provide insights for better defect detection
        
        Args:
            image: PIL Image object
            category: Inspection category
            
        Returns:
            Dictionary containing context analysis results
        """
        try:
            image_array = np.array(image)
            
            # Basic image properties
            height, width = image_array.shape[:2]
            
            # Quality assessment
            quality_score = self._assess_image_quality(image_array)
            
            # Lighting analysis
            lighting_analysis = self._analyze_lighting_conditions(image_array)
            
            # Surface analysis
            surface_analysis = self._analyze_surface_properties(image_array, category)
            
            # Color analysis
            color_analysis = self._analyze_color_distribution(image_array)
            
            # Feature detection
            features = self._detect_structural_features(image_array, category)
            
            return {
                'image_dimensions': (width, height),
                'quality_score': quality_score,
                'lighting': lighting_analysis,
                'surface': surface_analysis,
                'color': color_analysis,
                'features': features,
                'analysis_timestamp': self._get_timestamp(),
                'suitable_for_ai_analysis': quality_score > 0.6,
                'recommended_enhancements': self._recommend_enhancements(
                    quality_score, lighting_analysis
                )
            }
            
        except Exception as e:
            logger.error(f"Image context analysis failed: {str(e)}")
            return self._get_default_analysis()
    
    def _assess_image_quality(self, image_array: np.ndarray) -> float:
        """Assess overall image quality for AI analysis"""
        
        # Convert to grayscale for analysis
        if len(image_array.shape) == 3:
            gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = image_array
        
        # Sharpness (Laplacian variance)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(sharpness / 200.0, 1.0)
        
        # Brightness
        brightness = np.mean(gray)
        brightness_score = 1.0 - abs(brightness - 128) / 128.0
        
        # Contrast
        contrast = np.std(gray)
        contrast_score = min(contrast / 64.0, 1.0)
        
        # Noise level (inverse of noise as quality indicator)
        noise_level = self._estimate_noise_level(gray)
        noise_score = max(0.0, 1.0 - noise_level / 20.0)
        
        # Weighted combination
        quality_score = (
            sharpness_score * 0.3 +
            brightness_score * 0.25 +
            contrast_score * 0.25 +
            noise_score * 0.2
        )
        
        return round(quality_score, 3)
    
    def _analyze_lighting_conditions(self, image_array: np.ndarray) -> Dict[str, Any]:
        """Analyze lighting conditions in the image"""
        
        # Convert to LAB color space for better lighting analysis
        lab_image = cv2.cvtColor(image_array, cv2.COLOR_RGB2LAB)
        l_channel = lab_image[:, :, 0]
        
        # Lighting statistics
        mean_brightness = np.mean(l_channel)
        brightness_std = np.std(l_channel)
        
        # Shadow and highlight analysis
        shadows = np.sum(l_channel < 50) / l_channel.size
        highlights = np.sum(l_channel > 200) / l_channel.size
        
        # Lighting uniformity
        uniformity = 1.0 - (brightness_std / 128.0)
        
        # Classify lighting condition
        if mean_brightness < 80:
            condition = 'dark'
        elif mean_brightness > 180:
            condition = 'bright'
        elif uniformity < 0.5:
            condition = 'uneven'
        else:
            condition = 'good'
        
        return {
            'condition': condition,
            'mean_brightness': round(mean_brightness, 2),
            'uniformity': round(uniformity, 3),
            'shadow_percentage': round(shadows * 100, 2),
            'highlight_percentage': round(highlights * 100, 2),
            'suitable_for_analysis': condition in ['good', 'bright'] and uniformity > 0.4
        }
    
    def _analyze_surface_properties(self, image_array: np.ndarray, category: str) -> Dict[str, Any]:
        """Analyze surface properties relevant to the inspection category"""
        
        # Convert to grayscale for texture analysis
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        
        # Texture analysis using Local Binary Patterns approximation
        texture_variance = self._calculate_texture_variance(gray)
        
        # Edge density (indicator of detail level)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # Surface roughness estimation
        roughness = self._estimate_surface_roughness(gray)
        
        # Category-specific analysis
        category_specific = self._category_specific_surface_analysis(gray, category)
        
        return {
            'texture_variance': round(texture_variance, 3),
            'edge_density': round(edge_density, 3),
            'surface_roughness': round(roughness, 3),
            'detail_level': 'high' if edge_density > 0.1 else 'medium' if edge_density > 0.05 else 'low',
            'category_analysis': category_specific
        }
    
    def _analyze_color_distribution(self, image_array: np.ndarray) -> Dict[str, Any]:
        """Analyze color distribution for defect detection insights"""
        
        # Calculate color histograms
        hist_r = cv2.calcHist([image_array], [0], None, [256], [0, 256])
        hist_g = cv2.calcHist([image_array], [1], None, [256], [0, 256])
        hist_b = cv2.calcHist([image_array], [2], None, [256], [0, 256])
        
        # Color dominance
        mean_colors = np.mean(image_array, axis=(0, 1))
        dominant_channel = np.argmax(mean_colors)
        channel_names = ['red', 'green', 'blue']
        
        # Color variety (entropy-based measure)
        color_variety = self._calculate_color_variety(image_array)
        
        # Unusual color detection (for stains, corrosion, etc.)
        unusual_colors = self._detect_unusual_colors(image_array)
        
        return {
            'dominant_color_channel': channel_names[dominant_channel],
            'mean_rgb': [round(float(c), 2) for c in mean_colors],
            'color_variety': round(color_variety, 3),
            'unusual_color_regions': unusual_colors,
            'overall_tone': self._classify_overall_tone(mean_colors)
        }
    
    def _detect_structural_features(self, image_array: np.ndarray, category: str) -> Dict[str, Any]:
        """Detect structural features relevant to the inspection category"""
        
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        
        features = {
            'lines': self._detect_lines(gray),
            'corners': self._detect_corners(gray),
            'contours': self._detect_contours(gray),
            'patterns': self._detect_patterns(gray, category)
        }
        
        return features
    
    def _detect_lines(self, gray: np.ndarray) -> Dict[str, Any]:
        """Detect lines using Hough transform"""
        
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, 
                               minLineLength=50, maxLineGap=10)
        
        line_count = len(lines) if lines is not None else 0
        
        return {
            'count': line_count,
            'density': 'high' if line_count > 50 else 'medium' if line_count > 20 else 'low'
        }
    
    def _detect_corners(self, gray: np.ndarray) -> Dict[str, Any]:
        """Detect corners using Harris corner detection"""
        
        corners = cv2.cornerHarris(gray, 2, 3, 0.04)
        corner_count = np.sum(corners > 0.01 * corners.max())
        
        return {
            'count': int(corner_count),
            'density': 'high' if corner_count > 100 else 'medium' if corner_count > 50 else 'low'
        }
    
    def _detect_contours(self, gray: np.ndarray) -> Dict[str, Any]:
        """Detect contours for shape analysis"""
        
        # Apply threshold to get binary image
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter significant contours
        significant_contours = [c for c in contours if cv2.contourArea(c) > 100]
        
        return {
            'total_count': len(contours),
            'significant_count': len(significant_contours),
            'complexity': 'high' if len(significant_contours) > 20 else 'medium' if len(significant_contours) > 10 else 'low'
        }
    
    def _detect_patterns(self, gray: np.ndarray, category: str) -> Dict[str, Any]:
        """Detect category-specific patterns"""
        
        patterns = {}
        
        if category in ['tiles', 'floors']:
            # Detect grid patterns for tiles
            patterns['grid_detected'] = self._detect_grid_pattern(gray)
        
        if category in ['walls', 'structural']:
            # Detect crack patterns
            patterns['potential_cracks'] = self._detect_crack_patterns(gray)
        
        if category == 'electrical':
            # Detect circular patterns (outlets, fixtures)
            patterns['circular_features'] = self._detect_circular_features(gray)
        
        return patterns
    
    def _detect_grid_pattern(self, gray: np.ndarray) -> bool:
        """Detect grid patterns typical in tiled surfaces"""
        
        # Use FFT to detect periodic patterns
        f_transform = np.fft.fft2(gray)
        f_shift = np.fft.fftshift(f_transform)
        magnitude_spectrum = np.abs(f_shift)
        
        # Look for peaks in frequency domain indicating regular patterns
        # Simplified approach: check for high-frequency regularity
        mean_magnitude = np.mean(magnitude_spectrum)
        peak_threshold = mean_magnitude * 3
        
        peaks = np.sum(magnitude_spectrum > peak_threshold)
        
        return peaks > 10  # Arbitrary threshold for grid detection
    
    def _detect_crack_patterns(self, gray: np.ndarray) -> int:
        """Detect potential crack patterns"""
        
        # Use morphological operations to enhance linear features
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 10))
        enhanced = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        
        # Find contours of enhanced linear features
        _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter for crack-like contours (long and thin)
        crack_candidates = 0
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = max(w, h) / min(w, h) if min(w, h) > 0 else 0
            
            if aspect_ratio > 5 and cv2.contourArea(contour) > 50:
                crack_candidates += 1
        
        return crack_candidates
    
    def _detect_circular_features(self, gray: np.ndarray) -> int:
        """Detect circular features using Hough circles"""
        
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1, minDist=30,
                                  param1=50, param2=30, minRadius=10, maxRadius=100)
        
        return len(circles[0]) if circles is not None else 0
    
    def _calculate_texture_variance(self, gray: np.ndarray) -> float:
        """Calculate texture variance using local standard deviation"""
        
        # Calculate local standard deviation using a kernel
        kernel = np.ones((9, 9), np.float32) / 81
        mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
        sqr_mean = cv2.filter2D((gray.astype(np.float32))**2, -1, kernel)
        
        texture_variance = np.mean(sqr_mean - mean**2)
        
        return texture_variance
    
    def _estimate_surface_roughness(self, gray: np.ndarray) -> float:
        """Estimate surface roughness using gradient analysis"""
        
        # Calculate gradients
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate gradient magnitude
        gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # Roughness as mean gradient magnitude
        roughness = np.mean(gradient_magnitude)
        
        return roughness
    
    def _category_specific_surface_analysis(self, gray: np.ndarray, category: str) -> Dict[str, Any]:
        """Perform category-specific surface analysis"""
        
        analysis = {}
        
        if category == 'painting':
            # Analyze paint uniformity
            analysis['paint_uniformity'] = self._analyze_paint_uniformity(gray)
        
        elif category == 'tiles':
            # Analyze tile alignment
            analysis['tile_alignment'] = self._analyze_tile_alignment(gray)
        
        elif category == 'concrete':
            # Analyze concrete surface quality
            analysis['surface_quality'] = self._analyze_concrete_surface(gray)
        
        return analysis
    
    def _analyze_paint_uniformity(self, gray: np.ndarray) -> Dict[str, Any]:
        """Analyze paint surface uniformity"""
        
        # Calculate local variance to detect uneven areas
        kernel = np.ones((15, 15), np.float32) / 225
        local_mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
        local_variance = cv2.filter2D((gray.astype(np.float32) - local_mean)**2, -1, kernel)
        
        uniformity_score = 1.0 - (np.mean(local_variance) / 1000.0)
        uniformity_score = max(0.0, min(1.0, uniformity_score))
        
        return {
            'uniformity_score': round(uniformity_score, 3),
            'quality': 'good' if uniformity_score > 0.7 else 'poor'
        }
    
    def _analyze_tile_alignment(self, gray: np.ndarray) -> Dict[str, Any]:
        """Analyze tile alignment and grout lines"""
        
        # Detect horizontal and vertical lines for grout analysis
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
        
        horizontal_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, horizontal_kernel)
        vertical_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, vertical_kernel)
        
        h_line_strength = np.mean(horizontal_lines)
        v_line_strength = np.mean(vertical_lines)
        
        alignment_score = (h_line_strength + v_line_strength) / 255.0
        
        return {
            'alignment_score': round(alignment_score, 3),
            'horizontal_alignment': round(h_line_strength / 255.0, 3),
            'vertical_alignment': round(v_line_strength / 255.0, 3),
            'quality': 'good' if alignment_score > 0.3 else 'poor'
        }
    
    def _analyze_concrete_surface(self, gray: np.ndarray) -> Dict[str, Any]:
        """Analyze concrete surface quality"""
        
        # Analyze texture consistency
        texture_std = np.std(gray)
        
        # Detect honeycomb patterns (irregular texture variations)
        honeycomb_score = texture_std / 255.0
        
        # Detect potential voids or inconsistencies
        binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                     cv2.THRESH_BINARY, 11, 2)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        void_count = len([c for c in contours if cv2.contourArea(c) > 100])
        
        return {
            'texture_consistency': round(1.0 - honeycomb_score, 3),
            'potential_voids': void_count,
            'surface_quality': 'good' if honeycomb_score < 0.3 and void_count < 10 else 'poor'
        }
    
    def _estimate_noise_level(self, gray: np.ndarray) -> float:
        """Estimate noise level in the image"""
        
        # Use high-pass filter to isolate noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        noise = gray.astype(np.float32) - blurred.astype(np.float32)
        
        noise_level = np.std(noise)
        
        return noise_level
    
    def _calculate_color_variety(self, image_array: np.ndarray) -> float:
        """Calculate color variety using histogram entropy"""
        
        # Calculate histogram for each channel
        histograms = []
        for i in range(3):
            hist = cv2.calcHist([image_array], [i], None, [256], [0, 256])
            hist = hist.flatten() / hist.sum()  # Normalize
            histograms.append(hist)
        
        # Calculate entropy for each channel
        entropies = []
        for hist in histograms:
            # Avoid log(0) by adding small epsilon
            hist = hist + 1e-10
            entropy = -np.sum(hist * np.log2(hist))
            entropies.append(entropy)
        
        # Average entropy as color variety measure
        color_variety = np.mean(entropies) / 8.0  # Normalize to [0, 1]
        
        return color_variety
    
    def _detect_unusual_colors(self, image_array: np.ndarray) -> List[Dict[str, Any]]:
        """Detect unusual color regions that might indicate defects"""
        
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(image_array, cv2.COLOR_RGB2HSV)
        
        unusual_regions = []
        
        # Define ranges for unusual colors (rust, stains, discoloration)
        unusual_color_ranges = [
            # Rust/orange discoloration
            {'name': 'rust', 'lower': np.array([10, 100, 100]), 'upper': np.array([25, 255, 255])},
            # Green discoloration (mold, algae)
            {'name': 'green_discoloration', 'lower': np.array([40, 50, 50]), 'upper': np.array([80, 255, 255])},
            # Dark stains
            {'name': 'dark_stains', 'lower': np.array([0, 0, 0]), 'upper': np.array([180, 255, 50])}
        ]
        
        for color_range in unusual_color_ranges:
            mask = cv2.inRange(hsv, color_range['lower'], color_range['upper'])
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 100:  # Filter small regions
                    x, y, w, h = cv2.boundingRect(contour)
                    unusual_regions.append({
                        'type': color_range['name'],
                        'area': int(area),
                        'location': {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)},
                        'percentage': round(area / (image_array.shape[0] * image_array.shape[1]) * 100, 2)
                    })
        
        return unusual_regions
    
    def _classify_overall_tone(self, mean_colors: np.ndarray) -> str:
        """Classify the overall tone of the image"""
        
        brightness = np.mean(mean_colors)
        
        if brightness < 85:
            return 'dark'
        elif brightness > 170:
            return 'bright'
        else:
            # Check color balance
            color_std = np.std(mean_colors)
            if color_std < 20:
                return 'neutral'
            else:
                dominant_channel = np.argmax(mean_colors)
                if dominant_channel == 0:
                    return 'warm'  # Red dominant
                elif dominant_channel == 2:
                    return 'cool'  # Blue dominant
                else:
                    return 'balanced'
    
    def _recommend_enhancements(self, quality_score: float, 
                              lighting_analysis: Dict[str, Any]) -> List[str]:
        """Recommend image enhancements based on analysis"""
        
        recommendations = []
        
        if quality_score < 0.5:
            recommendations.append("Consider retaking the photo with better focus")
        
        if lighting_analysis['condition'] == 'dark':
            recommendations.append("Increase lighting or use flash")
        elif lighting_analysis['condition'] == 'bright':
            recommendations.append("Reduce lighting or avoid direct sunlight")
        elif lighting_analysis['condition'] == 'uneven':
            recommendations.append("Ensure even lighting across the surface")
        
        if lighting_analysis['uniformity'] < 0.4:
            recommendations.append("Use diffused lighting for better uniformity")
        
        if quality_score > 0.8 and lighting_analysis['suitable_for_analysis']:
            recommendations.append("Image quality is excellent for AI analysis")
        
        return recommendations
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _get_default_analysis(self) -> Dict[str, Any]:
        """Return default analysis when processing fails"""
        return {
            'image_dimensions': (0, 0),
            'quality_score': 0.0,
            'lighting': {'condition': 'unknown', 'suitable_for_analysis': False},
            'surface': {'detail_level': 'unknown'},
            'color': {'dominant_color_channel': 'unknown'},
            'features': {'lines': {'count': 0}, 'corners': {'count': 0}},
            'analysis_timestamp': self._get_timestamp(),
            'suitable_for_ai_analysis': False,
            'recommended_enhancements': ['Unable to analyze image, please check image format and quality']
        }

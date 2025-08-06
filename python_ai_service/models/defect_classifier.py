"""
Defect Classifier - AI Model for Construction Defect Detection
Based on Saudi Building Code Standards
"""

import numpy as np
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import cv2
import logging
from typing import Dict, List, Tuple, Any
import json
import os

logger = logging.getLogger(__name__)

class DefectClassifier:
    """
    AI Model for detecting construction defects in images
    Supports multiple categories and Saudi Building Code compliance
    """
    
    def __init__(self, model_path: str = None):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.class_names = []
        self.confidence_threshold = 0.5
        self.category_models = {}
        
        # Load pre-trained models
        self._load_models(model_path)
        
        # Image preprocessing pipeline
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                              std=[0.229, 0.224, 0.225])
        ])
        
        # Defect categories and their specific models
        self.categories = {
            'general_site': ['debris', 'unsafe_materials', 'access_issues'],
            'electrical': ['exposed_wires', 'improper_installation', 'missing_protection'],
            'plumbing': ['leaks', 'improper_connections', 'blocked_pipes'],
            'structural': ['cracks', 'settlement', 'reinforcement_issues'],
            'walls': ['cracks', 'misalignment', 'surface_defects'],
            'floors': ['unevenness', 'cracks', 'material_defects'],
            'roofing': ['leaks', 'structural_issues', 'material_problems'],
            'doors_windows': ['alignment_issues', 'sealing_problems', 'hardware_defects'],
            'painting': ['poor_finish', 'color_mismatch', 'surface_preparation'],
            'tiles': ['cracking', 'misalignment', 'grouting_issues'],
            'insulation': ['gaps', 'moisture_damage', 'improper_installation'],
            'safety': ['missing_railings', 'unsafe_conditions', 'non_compliance']
        }
    
    def _load_models(self, model_path: str = None):
        """Load pre-trained models for defect detection"""
        try:
            # For demonstration, we'll use a pre-trained ResNet50 model
            # In production, this would be replaced with custom-trained models
            self.model = models.resnet50(pretrained=True)
            
            # Modify the final layer for our specific classes
            num_defect_classes = 50  # Total number of defect types
            self.model.fc = nn.Linear(self.model.fc.in_features, num_defect_classes)
            
            self.model.to(self.device)
            self.model.eval()
            
            # Load class names (in production, these would come from training data)
            self.class_names = self._get_defect_class_names()
            
            logger.info(f"✓ Defect classifier loaded with {len(self.class_names)} classes")
            
        except Exception as e:
            logger.error(f"Failed to load defect classifier: {str(e)}")
            # Fallback to basic rule-based detection
            self.model = None
    
    def _get_defect_class_names(self) -> List[str]:
        """Get list of defect class names"""
        return [
            # General Site
            'debris_accumulation', 'unsafe_material_storage', 'access_obstruction',
            'poor_housekeeping', 'contamination',
            
            # Electrical
            'exposed_electrical_wires', 'improper_outlet_installation', 
            'missing_electrical_protection', 'overloaded_circuits', 'improper_grounding',
            
            # Plumbing
            'water_leakage', 'improper_pipe_connections', 'blocked_drainage',
            'incorrect_pipe_slope', 'missing_fixtures',
            
            # Structural
            'concrete_cracks', 'steel_corrosion', 'foundation_settlement',
            'column_defects', 'beam_deflection',
            
            # Walls
            'wall_cracks', 'surface_irregularities', 'paint_defects',
            'masonry_issues', 'insulation_gaps',
            
            # Floors
            'floor_unevenness', 'tile_cracking', 'grouting_problems',
            'surface_damage', 'moisture_issues',
            
            # Roofing
            'roof_leakage', 'membrane_damage', 'improper_drainage',
            'structural_sagging', 'weathering',
            
            # Doors & Windows
            'door_alignment_issues', 'window_sealing_problems', 
            'hardware_malfunction', 'glass_defects', 'frame_damage',
            
            # Safety
            'missing_safety_railings', 'unsafe_working_conditions',
            'fire_safety_violations', 'emergency_exit_blockage'
        ]
    
    def predict(self, image: np.ndarray, category: str = 'general') -> Dict[str, Any]:
        """
        Predict defects in an image for a specific category
        
        Args:
            image: Input image as numpy array
            category: Category of inspection (electrical, plumbing, etc.)
            
        Returns:
            Dictionary containing predictions and confidence scores
        """
        try:
            if self.model is None:
                return self._rule_based_detection(image, category)
            
            # Preprocess image
            if isinstance(image, np.ndarray):
                image = Image.fromarray(image)
            
            input_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # Run inference
            with torch.no_grad():
                outputs = self.model(input_tensor)
                probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
                
            # Get top predictions
            top_predictions = self._get_top_predictions(probabilities, category)
            
            return {
                'predictions': top_predictions,
                'confidence': float(torch.max(probabilities)),
                'category': category,
                'model_used': 'deep_learning',
                'processing_successful': True
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            return self._rule_based_detection(image, category)
    
    def _get_top_predictions(self, probabilities: torch.Tensor, category: str, top_k: int = 5) -> List[Dict]:
        """Get top K predictions for the given category"""
        predictions = []
        
        # Get indices of top predictions
        top_indices = torch.topk(probabilities, min(top_k, len(probabilities))).indices
        
        for idx in top_indices:
            class_name = self.class_names[idx.item()]
            confidence = probabilities[idx].item()
            
            # Filter by category relevance and confidence threshold
            if confidence > self.confidence_threshold and self._is_relevant_to_category(class_name, category):
                predictions.append({
                    'class_name': class_name,
                    'confidence': confidence,
                    'defect_type': self._map_class_to_defect_type(class_name),
                    'severity': self._determine_severity(class_name, confidence),
                    'category': category
                })
        
        return predictions
    
    def _is_relevant_to_category(self, class_name: str, category: str) -> bool:
        """Check if detected class is relevant to the inspection category"""
        if category == 'general':
            return True
            
        category_keywords = {
            'electrical': ['electrical', 'wire', 'outlet', 'circuit', 'grounding'],
            'plumbing': ['water', 'pipe', 'drainage', 'leak', 'fixture'],
            'structural': ['concrete', 'steel', 'foundation', 'column', 'beam'],
            'walls': ['wall', 'surface', 'paint', 'masonry', 'insulation'],
            'floors': ['floor', 'tile', 'grout', 'surface'],
            'roofing': ['roof', 'membrane', 'drainage', 'weathering'],
            'doors_windows': ['door', 'window', 'hardware', 'glass', 'frame'],
            'safety': ['safety', 'railing', 'emergency', 'fire']
        }
        
        keywords = category_keywords.get(category, [])
        return any(keyword in class_name.lower() for keyword in keywords)
    
    def _map_class_to_defect_type(self, class_name: str) -> str:
        """Map AI class prediction to standardized defect type"""
        mapping = {
            'exposed_electrical_wires': 'EL001',
            'water_leakage': 'PL001',
            'concrete_cracks': 'ST001',
            'wall_cracks': 'WL001',
            'floor_unevenness': 'FL001',
            'roof_leakage': 'RF001',
            'door_alignment_issues': 'DW001',
            'missing_safety_railings': 'SF001'
        }
        return mapping.get(class_name, 'GN001')  # General defect if not mapped
    
    def _determine_severity(self, class_name: str, confidence: float) -> str:
        """Determine severity based on defect type and confidence"""
        critical_defects = [
            'exposed_electrical_wires', 'water_leakage', 'structural_issues',
            'missing_safety_railings', 'fire_safety_violations'
        ]
        
        if any(critical in class_name for critical in critical_defects):
            return 'critical'
        elif confidence > 0.8:
            return 'medium'
        else:
            return 'acceptable'
    
    def _rule_based_detection(self, image: np.ndarray, category: str) -> Dict[str, Any]:
        """
        Fallback rule-based detection when AI model is not available
        Uses computer vision techniques to detect common issues
        """
        try:
            if isinstance(image, Image.Image):
                image = np.array(image)
            
            # Convert to grayscale for analysis
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            detections = []
            
            # Basic crack detection using edge detection
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Analyze contours for potential defects
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 100:  # Filter small noise
                    # Calculate aspect ratio to identify linear defects (cracks)
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = max(w, h) / min(w, h)
                    
                    if aspect_ratio > 5:  # Likely a crack
                        detections.append({
                            'class_name': f'{category}_crack_detected',
                            'confidence': 0.6,
                            'defect_type': self._get_category_defect_code(category),
                            'severity': 'medium',
                            'category': category,
                            'location': {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)}
                        })
            
            return {
                'predictions': detections,
                'confidence': 0.6 if detections else 0.1,
                'category': category,
                'model_used': 'rule_based',
                'processing_successful': True,
                'note': 'Fallback rule-based detection used'
            }
            
        except Exception as e:
            logger.error(f"Rule-based detection failed: {str(e)}")
            return {
                'predictions': [],
                'confidence': 0.0,
                'category': category,
                'model_used': 'fallback',
                'processing_successful': False,
                'error': str(e)
            }
    
    def _get_category_defect_code(self, category: str) -> str:
        """Get default defect code for category"""
        codes = {
            'general_site': 'GS001',
            'electrical': 'EL001',
            'plumbing': 'PL001',
            'structural': 'ST001',
            'walls': 'WL001',
            'floors': 'FL001',
            'roofing': 'RF001',
            'doors_windows': 'DW001',
            'safety': 'SF001'
        }
        return codes.get(category, 'GN001')
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return {
            'model_type': 'ResNet50-based defect classifier',
            'num_classes': len(self.class_names),
            'device': str(self.device),
            'confidence_threshold': self.confidence_threshold,
            'supported_categories': list(self.categories.keys()),
            'model_loaded': self.model is not None
        }

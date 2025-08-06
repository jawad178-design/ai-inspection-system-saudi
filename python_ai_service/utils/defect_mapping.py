"""
Defect Mapping Utility
Maps AI predictions to Saudi Building Code defect database
"""

import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class DefectMapper:
    """
    Maps AI model predictions to standardized defect database entries
    with Saudi Building Code compliance information
    """
    
    def __init__(self, defect_database):
        self.defect_database = defect_database
        self.saudi_building_code_mapping = self._load_saudi_code_mapping()
        self.cost_database = self._load_cost_database()
        
    def map_predictions_to_defects(self, predictions: Dict[str, Any], 
                                 category: str, 
                                 saudi_building_code: bool = True) -> List[Dict[str, Any]]:
        """
        Map AI predictions to structured defect entries
        
        Args:
            predictions: AI model predictions
            category: Inspection category
            saudi_building_code: Whether to include SBC compliance info
            
        Returns:
            List of structured defect entries
        """
        mapped_defects = []
        
        if not predictions.get('processing_successful', False):
            return mapped_defects
            
        for prediction in predictions.get('predictions', []):
            try:
                defect_entry = self._create_defect_entry(
                    prediction, category, saudi_building_code
                )
                if defect_entry:
                    mapped_defects.append(defect_entry)
                    
            except Exception as e:
                logger.error(f"Failed to map prediction {prediction}: {str(e)}")
                continue
                
        return mapped_defects
    
    def _create_defect_entry(self, prediction: Dict[str, Any], 
                           category: str, 
                           saudi_building_code: bool) -> Optional[Dict[str, Any]]:
        """Create a structured defect entry from AI prediction"""
        
        defect_code = prediction.get('defect_type', 'UNKNOWN')
        class_name = prediction.get('class_name', '')
        confidence = prediction.get('confidence', 0.0)
        severity = prediction.get('severity', 'medium')
        
        # Get defect information from database
        defect_info = self.defect_database.get_defect_info(defect_code)
        
        if not defect_info:
            # Create basic defect info if not found in database
            defect_info = self._create_fallback_defect_info(class_name, category)
        
        # Calculate estimated cost
        estimated_cost = self._calculate_repair_cost(defect_code, severity, category)
        
        # Get Saudi Building Code reference if applicable
        saudi_code_ref = ''
        if saudi_building_code:
            saudi_code_ref = self._get_saudi_code_reference(defect_code, category)
        
        # Create structured defect entry
        defect_entry = {
            'defect_id': f"{defect_code}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'defect_code': defect_code,
            'defect_name_ar': defect_info.get('name_ar', 'عيب غير محدد'),
            'defect_name_en': defect_info.get('name_en', 'Unknown Defect'),
            'category': category,
            'severity': severity,
            'confidence': round(confidence, 3),
            'description': defect_info.get('description', ''),
            'location': prediction.get('location', None),
            'estimated_cost': estimated_cost,
            'repair_method': defect_info.get('repair_method', ''),
            'recommendation': self._generate_recommendation(defect_info, severity),
            'saudi_code_reference': saudi_code_ref,
            'detected_in_image': prediction.get('image_id', None),
            'bounding_box': prediction.get('bounding_box', None),
            'detection_timestamp': datetime.now().isoformat(),
            'ai_model_confidence': confidence,
            'requires_immediate_attention': severity == 'critical',
            'estimated_repair_time': self._estimate_repair_time(defect_code, severity),
            'priority_level': self._calculate_priority_level(severity, confidence),
            'compliance_status': self._check_compliance_status(defect_code, saudi_building_code)
        }
        
        return defect_entry
    
    def _create_fallback_defect_info(self, class_name: str, category: str) -> Dict[str, Any]:
        """Create basic defect info when not found in database"""
        return {
            'name_ar': f'عيب في {category}',
            'name_en': f'{category.replace("_", " ").title()} Defect',
            'description': f'Defect detected in {category} category: {class_name}',
            'repair_method': 'يتطلب فحص من قبل مهندس متخصص'
        }
    
    def _calculate_repair_cost(self, defect_code: str, severity: str, category: str) -> float:
        """Calculate estimated repair cost based on defect type and severity"""
        
        # Base costs by category (in SAR)
        base_costs = {
            'general_site': 500.0,
            'electrical': 300.0,
            'plumbing': 800.0,
            'structural': 2000.0,
            'walls': 600.0,
            'floors': 1000.0,
            'roofing': 1500.0,
            'doors_windows': 400.0,
            'painting': 200.0,
            'tiles': 500.0,
            'insulation': 700.0,
            'safety': 1000.0
        }
        
        base_cost = base_costs.get(category, 500.0)
        
        # Severity multipliers
        severity_multipliers = {
            'critical': 3.0,
            'medium': 1.5,
            'acceptable': 1.0
        }
        
        multiplier = severity_multipliers.get(severity, 1.5)
        
        # Specific defect cost adjustments
        defect_adjustments = self.cost_database.get(defect_code, 1.0)
        
        final_cost = base_cost * multiplier * defect_adjustments
        
        return round(final_cost, 2)
    
    def _generate_recommendation(self, defect_info: Dict[str, Any], severity: str) -> str:
        """Generate recommendation based on defect info and severity"""
        
        base_recommendation = defect_info.get('repair_method', '')
        
        severity_recommendations = {
            'critical': 'يتطلب إصلاحاً فورياً قبل التسليم. ',
            'medium': 'يُنصح بالإصلاح في أقرب وقت ممكن. ',
            'acceptable': 'يمكن تأجيل الإصلاح ولكن يُنصح بالمتابعة. '
        }
        
        severity_text = severity_recommendations.get(severity, '')
        
        return severity_text + base_recommendation
    
    def _get_saudi_code_reference(self, defect_code: str, category: str) -> str:
        """Get Saudi Building Code reference for the defect"""
        
        # Saudi Building Code mappings
        sbc_mappings = {
            'EL001': 'SBC 401 - 4.2.1 (Electrical Safety)',
            'PL001': 'SBC 501 - 5.1.3 (Plumbing Systems)',
            'ST001': 'SBC 301 - 3.4.2 (Structural Requirements)',
            'WL001': 'SBC 201 - 2.3.1 (Wall Construction)',
            'FL001': 'SBC 201 - 2.4.1 (Floor Systems)',
            'RF001': 'SBC 201 - 2.2.1 (Roofing Systems)',
            'SF001': 'SBC 101 - 1.5.1 (Safety Requirements)',
            'DW001': 'SBC 201 - 2.6.1 (Doors and Windows)'
        }
        
        return sbc_mappings.get(defect_code, f'SBC - {category.upper()} Standards')
    
    def _estimate_repair_time(self, defect_code: str, severity: str) -> str:
        """Estimate repair time based on defect type and severity"""
        
        # Base repair times in hours
        base_times = {
            'EL001': 4,
            'PL001': 8,
            'ST001': 24,
            'WL001': 6,
            'FL001': 12,
            'RF001': 16,
            'SF001': 2,
            'DW001': 3
        }
        
        base_time = base_times.get(defect_code, 4)
        
        # Severity multipliers
        if severity == 'critical':
            base_time *= 1.5
        elif severity == 'acceptable':
            base_time *= 0.7
        
        return f"{int(base_time)} ساعة"
    
    def _calculate_priority_level(self, severity: str, confidence: float) -> int:
        """Calculate priority level (1-5, where 1 is highest priority)"""
        
        if severity == 'critical':
            return 1 if confidence > 0.8 else 2
        elif severity == 'medium':
            return 2 if confidence > 0.7 else 3
        else:
            return 4 if confidence > 0.6 else 5
    
    def _check_compliance_status(self, defect_code: str, saudi_building_code: bool) -> str:
        """Check compliance status with Saudi Building Code"""
        
        if not saudi_building_code:
            return 'not_applicable'
        
        critical_compliance_defects = ['EL001', 'SF001', 'ST001']
        
        if defect_code in critical_compliance_defects:
            return 'non_compliant'
        else:
            return 'requires_review'
    
    def _load_saudi_code_mapping(self) -> Dict[str, str]:
        """Load Saudi Building Code mapping data"""
        # In production, this would load from a file or database
        return {
            'electrical': 'SBC 401 - Electrical Code',
            'plumbing': 'SBC 501 - Plumbing Code',
            'structural': 'SBC 301 - Structural Code',
            'general_site': 'SBC 101 - General Requirements',
            'safety': 'SBC 101 - Safety Requirements'
        }
    
    def _load_cost_database(self) -> Dict[str, float]:
        """Load cost adjustment factors for different defect types"""
        return {
            'EL001': 1.2,  # Electrical defects often require specialized work
            'PL001': 1.5,  # Plumbing repairs can be extensive
            'ST001': 2.0,  # Structural issues are typically expensive
            'SF001': 0.8,  # Safety fixes are often straightforward
            'WL001': 1.0,  # Wall defects are standard cost
            'FL001': 1.3,  # Floor repairs require materials
            'RF001': 1.8,  # Roofing work is complex
            'DW001': 0.9   # Door/window adjustments are usually minor
        }
    
    def get_mapping_statistics(self) -> Dict[str, Any]:
        """Get statistics about the mapping process"""
        return {
            'total_defect_codes': len(self.cost_database),
            'saudi_code_mappings': len(self.saudi_building_code_mapping),
            'supported_categories': [
                'general_site', 'electrical', 'plumbing', 'structural',
                'walls', 'floors', 'roofing', 'doors_windows',
                'painting', 'tiles', 'insulation', 'safety'
            ],
            'severity_levels': ['critical', 'medium', 'acceptable'],
            'priority_levels': [1, 2, 3, 4, 5],
            'compliance_statuses': ['compliant', 'non_compliant', 'requires_review', 'not_applicable']
        }

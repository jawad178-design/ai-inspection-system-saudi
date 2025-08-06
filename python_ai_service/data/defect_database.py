"""
Defect Database - Saudi Building Code Compliant Defect Information
Contains comprehensive defect database with repair costs and recommendations
"""

import json
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class DefectDatabase:
    """
    Comprehensive database of construction defects based on Saudi Building Code
    Contains defect definitions, repair methods, costs, and compliance information
    """
    
    def __init__(self):
        self.defects = self._initialize_defect_database()
        self.categories = self._initialize_categories()
        self.saudi_building_codes = self._initialize_saudi_codes()
        
    def get_defect_info(self, defect_code: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive information about a specific defect"""
        return self.defects.get(defect_code)
    
    def get_defects_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get all defects for a specific category"""
        return [
            defect for defect in self.defects.values()
            if defect.get('category') == category
        ]
    
    def search_defects(self, search_term: str, language: str = 'ar') -> List[Dict[str, Any]]:
        """Search defects by name or description"""
        results = []
        search_term = search_term.lower()
        
        for defect in self.defects.values():
            name_field = f'name_{language}'
            description_field = f'description_{language}'
            
            if (search_term in defect.get(name_field, '').lower() or
                search_term in defect.get(description_field, '').lower()):
                results.append(defect)
        
        return results
    
    def _initialize_defect_database(self) -> Dict[str, Dict[str, Any]]:
        """Initialize comprehensive defect database"""
        
        return {
            # General Site Defects
            'GS001': {
                'code': 'GS001',
                'name_ar': 'عدم تنظيف الموقع',
                'name_en': 'Site Not Cleaned',
                'category': 'general_site',
                'severity': 'medium',
                'description_ar': 'وجود مخلفات بناء ومواد غير منظفة في الموقع',
                'description_en': 'Construction debris and unclean materials present at site',
                'repair_method_ar': 'تنظيف شامل للموقع وإزالة جميع المخلفات',
                'repair_method_en': 'Complete site cleaning and debris removal',
                'estimated_cost_sar': 500.00,
                'repair_time_hours': 4,
                'saudi_code_reference': 'SBC 101 - General Requirements',
                'priority': 3,
                'images_required': True,
                'specialist_required': False
            },
            
            'GS002': {
                'code': 'GS002',
                'name_ar': 'تخزين غير آمن للمواد',
                'name_en': 'Unsafe Material Storage',
                'category': 'general_site',
                'severity': 'critical',
                'description_ar': 'تخزين المواد بطريقة غير آمنة تشكل خطراً على السلامة',
                'description_en': 'Materials stored unsafely posing safety hazards',
                'repair_method_ar': 'إعادة تنظيم وتأمين مناطق التخزين حسب معايير السلامة',
                'repair_method_en': 'Reorganize and secure storage areas according to safety standards',
                'estimated_cost_sar': 800.00,
                'repair_time_hours': 6,
                'saudi_code_reference': 'SBC 101 - Safety Requirements',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            # Electrical Defects
            'EL001': {
                'code': 'EL001',
                'name_ar': 'أسلاك كهربائية مكشوفة',
                'name_en': 'Exposed Electrical Wires',
                'category': 'electrical',
                'severity': 'critical',
                'description_ar': 'وجود أسلاك كهربائية مكشوفة تشكل خطر صعق كهربائي',
                'description_en': 'Exposed electrical wires presenting electrocution hazard',
                'repair_method_ar': 'تغطية الأسلاك بواقيات مناسبة وفحص العزل',
                'repair_method_en': 'Cover wires with appropriate protection and check insulation',
                'estimated_cost_sar': 300.00,
                'repair_time_hours': 3,
                'saudi_code_reference': 'SBC 401 - Electrical Code 4.2.1',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            'EL002': {
                'code': 'EL002',
                'name_ar': 'مقابس كهربائية غير محمية',
                'name_en': 'Unprotected Electrical Outlets',
                'category': 'electrical',
                'severity': 'medium',
                'description_ar': 'مقابس كهربائية بدون واقيات أو أغطية حماية',
                'description_en': 'Electrical outlets without protective covers or guards',
                'repair_method_ar': 'تركيب واقيات وأغطية حماية للمقابس',
                'repair_method_en': 'Install protective covers and guards for outlets',
                'estimated_cost_sar': 150.00,
                'repair_time_hours': 2,
                'saudi_code_reference': 'SBC 401 - Electrical Code 4.3.2',
                'priority': 2,
                'images_required': True,
                'specialist_required': True
            },
            
            # Plumbing Defects
            'PL001': {
                'code': 'PL001',
                'name_ar': 'تسرب في الأنابيب',
                'name_en': 'Pipe Leakage',
                'category': 'plumbing',
                'severity': 'critical',
                'description_ar': 'وجود تسريب في أنابيب المياه أو الصرف الصحي',
                'description_en': 'Water or sewage pipe leakage detected',
                'repair_method_ar': 'إصلاح التسريب واستبدال الأجزاء التالفة',
                'repair_method_en': 'Repair leakage and replace damaged parts',
                'estimated_cost_sar': 800.00,
                'repair_time_hours': 6,
                'saudi_code_reference': 'SBC 501 - Plumbing Code 5.1.3',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            'PL002': {
                'code': 'PL002',
                'name_ar': 'توصيلات أنابيب غير صحيحة',
                'name_en': 'Improper Pipe Connections',
                'category': 'plumbing',
                'severity': 'medium',
                'description_ar': 'توصيلات أنابيب غير مطابقة للمواصفات الفنية',
                'description_en': 'Pipe connections not meeting technical specifications',
                'repair_method_ar': 'إعادة توصيل الأنابيب حسب المواصفات المعتمدة',
                'repair_method_en': 'Reconnect pipes according to approved specifications',
                'estimated_cost_sar': 600.00,
                'repair_time_hours': 4,
                'saudi_code_reference': 'SBC 501 - Plumbing Code 5.2.1',
                'priority': 2,
                'images_required': True,
                'specialist_required': True
            },
            
            # Structural Defects
            'ST001': {
                'code': 'ST001',
                'name_ar': 'شقوق في الخرسانة',
                'name_en': 'Concrete Cracks',
                'category': 'structural',
                'severity': 'critical',
                'description_ar': 'وجود شقوق في العناصر الخرسانية المسلحة',
                'description_en': 'Cracks in reinforced concrete structural elements',
                'repair_method_ar': 'فحص هندسي متخصص وإصلاح الشقوق بمواد مناسبة',
                'repair_method_en': 'Specialized engineering inspection and crack repair with suitable materials',
                'estimated_cost_sar': 2000.00,
                'repair_time_hours': 12,
                'saudi_code_reference': 'SBC 301 - Structural Code 3.4.2',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            'ST002': {
                'code': 'ST002',
                'name_ar': 'تآكل في حديد التسليح',
                'name_en': 'Steel Reinforcement Corrosion',
                'category': 'structural',
                'severity': 'critical',
                'description_ar': 'ظهور علامات تآكل على حديد التسليح',
                'description_en': 'Signs of corrosion on steel reinforcement',
                'repair_method_ar': 'إزالة الخرسانة المتضررة ومعالجة التآكل وإعادة الترميم',
                'repair_method_en': 'Remove damaged concrete, treat corrosion, and restore',
                'estimated_cost_sar': 3000.00,
                'repair_time_hours': 16,
                'saudi_code_reference': 'SBC 301 - Structural Code 3.5.1',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            # Wall Defects
            'WL001': {
                'code': 'WL001',
                'name_ar': 'شقوق في الجدران',
                'name_en': 'Wall Cracks',
                'category': 'walls',
                'severity': 'medium',
                'description_ar': 'وجود شقوق في الجدران الداخلية أو الخارجية',
                'description_en': 'Cracks in interior or exterior walls',
                'repair_method_ar': 'إصلاح الشقوق بمعجون مناسب وإعادة الطلاء',
                'repair_method_en': 'Repair cracks with suitable filler and repaint',
                'estimated_cost_sar': 400.00,
                'repair_time_hours': 4,
                'saudi_code_reference': 'SBC 201 - Building Code 2.3.1',
                'priority': 3,
                'images_required': True,
                'specialist_required': False
            },
            
            'WL002': {
                'code': 'WL002',
                'name_ar': 'عدم استواء سطح الجدار',
                'name_en': 'Wall Surface Irregularities',
                'category': 'walls',
                'severity': 'acceptable',
                'description_ar': 'عدم استواء أو نعومة سطح الجدران',
                'description_en': 'Wall surface unevenness or roughness',
                'repair_method_ar': 'صنفرة وتنعيم السطح وإعادة الطلاء',
                'repair_method_en': 'Sand and smooth surface, then repaint',
                'estimated_cost_sar': 300.00,
                'repair_time_hours': 3,
                'saudi_code_reference': 'SBC 201 - Building Code 2.3.2',
                'priority': 4,
                'images_required': True,
                'specialist_required': False
            },
            
            # Floor Defects
            'FL001': {
                'code': 'FL001',
                'name_ar': 'عدم استواء الأرضيات',
                'name_en': 'Floor Unevenness',
                'category': 'floors',
                'severity': 'medium',
                'description_ar': 'وجود عدم استواء أو ميول غير مناسبة في الأرضيات',
                'description_en': 'Floor unevenness or inappropriate slopes',
                'repair_method_ar': 'تسوية الأرضيات باستخدام مواد تسوية مناسبة',
                'repair_method_en': 'Level floors using appropriate leveling materials',
                'estimated_cost_sar': 1200.00,
                'repair_time_hours': 8,
                'saudi_code_reference': 'SBC 201 - Building Code 2.4.1',
                'priority': 2,
                'images_required': True,
                'specialist_required': False
            },
            
            'FL002': {
                'code': 'FL002',
                'name_ar': 'تشققات في البلاط',
                'name_en': 'Tile Cracking',
                'category': 'floors',
                'severity': 'medium',
                'description_ar': 'وجود تشققات أو كسور في بلاط الأرضيات',
                'description_en': 'Cracks or breaks in floor tiles',
                'repair_method_ar': 'استبدال البلاط المتضرر وإعادة اللحام',
                'repair_method_en': 'Replace damaged tiles and re-grout',
                'estimated_cost_sar': 600.00,
                'repair_time_hours': 5,
                'saudi_code_reference': 'SBC 201 - Building Code 2.4.3',
                'priority': 3,
                'images_required': True,
                'specialist_required': False
            },
            
            # Roofing Defects
            'RF001': {
                'code': 'RF001',
                'name_ar': 'تسرب في السقف',
                'name_en': 'Roof Leakage',
                'category': 'roofing',
                'severity': 'critical',
                'description_ar': 'وجود تسريب مياه من السقف',
                'description_en': 'Water leakage from roof',
                'repair_method_ar': 'إصلاح مصدر التسرب وإعادة العزل المائي',
                'repair_method_en': 'Repair leak source and restore waterproof membrane',
                'estimated_cost_sar': 1800.00,
                'repair_time_hours': 10,
                'saudi_code_reference': 'SBC 201 - Building Code 2.2.1',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            'RF002': {
                'code': 'RF002',
                'name_ar': 'تلف في العزل المائي',
                'name_en': 'Waterproof Membrane Damage',
                'category': 'roofing',
                'severity': 'medium',
                'description_ar': 'تلف أو تشقق في العزل المائي للسقف',
                'description_en': 'Damage or cracking in roof waterproof membrane',
                'repair_method_ar': 'استبدال العزل المتضرر وتطبيق طبقة حماية جديدة',
                'repair_method_en': 'Replace damaged membrane and apply new protective layer',
                'estimated_cost_sar': 1500.00,
                'repair_time_hours': 8,
                'saudi_code_reference': 'SBC 201 - Building Code 2.2.2',
                'priority': 2,
                'images_required': True,
                'specialist_required': True
            },
            
            # Doors & Windows Defects
            'DW001': {
                'code': 'DW001',
                'name_ar': 'عدم استواء الأبواب',
                'name_en': 'Door Alignment Issues',
                'category': 'doors_windows',
                'severity': 'medium',
                'description_ar': 'عدم استواء الأبواب أو صعوبة في الفتح والإغلاق',
                'description_en': 'Door misalignment or difficulty in opening/closing',
                'repair_method_ar': 'تعديل وضبط مفصلات الأبواب',
                'repair_method_en': 'Adjust and align door hinges',
                'estimated_cost_sar': 200.00,
                'repair_time_hours': 2,
                'saudi_code_reference': 'SBC 201 - Building Code 2.6.1',
                'priority': 3,
                'images_required': True,
                'specialist_required': False
            },
            
            'DW002': {
                'code': 'DW002',
                'name_ar': 'مشاكل في إحكام النوافذ',
                'name_en': 'Window Sealing Problems',
                'category': 'doors_windows',
                'severity': 'medium',
                'description_ar': 'عدم إحكام النوافذ أو دخول الهواء والماء',
                'description_en': 'Poor window sealing allowing air and water infiltration',
                'repair_method_ar': 'إعادة السيليكون وتركيب عازل مطاطي جديد',
                'repair_method_en': 'Re-seal with silicone and install new rubber gaskets',
                'estimated_cost_sar': 300.00,
                'repair_time_hours': 3,
                'saudi_code_reference': 'SBC 201 - Building Code 2.6.2',
                'priority': 3,
                'images_required': True,
                'specialist_required': False
            },
            
            # Safety Defects
            'SF001': {
                'code': 'SF001',
                'name_ar': 'نقص في حواجز السلامة',
                'name_en': 'Missing Safety Railings',
                'category': 'safety',
                'severity': 'critical',
                'description_ar': 'عدم وجود حواجز سلامة في المناطق المرتفعة',
                'description_en': 'Missing safety railings in elevated areas',
                'repair_method_ar': 'تركيب حواجز سلامة مطابقة للمواصفات',
                'repair_method_en': 'Install safety railings meeting specifications',
                'estimated_cost_sar': 1000.00,
                'repair_time_hours': 6,
                'saudi_code_reference': 'SBC 101 - Safety Code 1.5.1',
                'priority': 1,
                'images_required': True,
                'specialist_required': True
            },
            
            'SF002': {
                'code': 'SF002',
                'name_ar': 'إعاقة مخارج الطوارئ',
                'name_en': 'Emergency Exit Obstruction',
                'category': 'safety',
                'severity': 'critical',
                'description_ar': 'وجود عوائق أمام مخارج الطوارئ',
                'description_en': 'Obstructions blocking emergency exits',
                'repair_method_ar': 'إزالة العوائق وضمان وضوح مسارات الهروب',
                'repair_method_en': 'Remove obstructions and ensure clear escape routes',
                'estimated_cost_sar': 300.00,
                'repair_time_hours': 2,
                'saudi_code_reference': 'SBC 801 - Fire Safety Code 8.2.1',
                'priority': 1,
                'images_required': True,
                'specialist_required': False
            }
        }
    
    def _initialize_categories(self) -> Dict[str, Dict[str, Any]]:
        """Initialize inspection categories with metadata"""
        return {
            'general_site': {
                'name_ar': 'الموقع العام',
                'name_en': 'General Site',
                'description_ar': 'فحص الحالة العامة للموقع والنظافة والأمان',
                'description_en': 'General site condition, cleanliness, and safety inspection',
                'icon': 'construction',
                'color': '#6b7280'
            },
            'electrical': {
                'name_ar': 'الأعمال الكهربائية',
                'name_en': 'Electrical Works',
                'description_ar': 'فحص التركيبات والتوصيلات الكهربائية',
                'description_en': 'Electrical installations and connections inspection',
                'icon': 'electrical_services',
                'color': '#f59e0b'
            },
            'plumbing': {
                'name_ar': 'أعمال السباكة',
                'name_en': 'Plumbing Works',
                'description_ar': 'فحص أنظمة المياه والصرف الصحي',
                'description_en': 'Water and sewage systems inspection',
                'icon': 'plumbing',
                'color': '#3b82f6'
            },
            'structural': {
                'name_ar': 'الأعمال الإنشائية',
                'name_en': 'Structural Works',
                'description_ar': 'فحص العناصر الإنشائية والخرسانية',
                'description_en': 'Structural and concrete elements inspection',
                'icon': 'foundation',
                'color': '#ef4444'
            },
            'walls': {
                'name_ar': 'الجدران',
                'name_en': 'Walls',
                'description_ar': 'فحص جودة الجدران والتشطيبات',
                'description_en': 'Wall quality and finishing inspection',
                'icon': 'wall',
                'color': '#8b5cf6'
            },
            'floors': {
                'name_ar': 'الأرضيات',
                'name_en': 'Floors',
                'description_ar': 'فحص أعمال الأرضيات والبلاط',
                'description_en': 'Flooring and tile work inspection',
                'icon': 'floor',
                'color': '#10b981'
            },
            'roofing': {
                'name_ar': 'الأسقف',
                'name_en': 'Roofing',
                'description_ar': 'فحص أعمال الأسقف والعزل',
                'description_en': 'Roofing and insulation work inspection',
                'icon': 'roofing',
                'color': '#f97316'
            },
            'doors_windows': {
                'name_ar': 'الأبواب والنوافذ',
                'name_en': 'Doors & Windows',
                'description_ar': 'فحص تركيب الأبواب والنوافذ',
                'description_en': 'Door and window installation inspection',
                'icon': 'door_front',
                'color': '#06b6d4'
            },
            'safety': {
                'name_ar': 'السلامة',
                'name_en': 'Safety',
                'description_ar': 'فحص متطلبات السلامة والأمان',
                'description_en': 'Safety and security requirements inspection',
                'icon': 'security',
                'color': '#dc2626'
            }
        }
    
    def _initialize_saudi_codes(self) -> Dict[str, Dict[str, Any]]:
        """Initialize Saudi Building Code references"""
        return {
            'SBC 101': {
                'title_ar': 'الكود العام والمتطلبات الإدارية',
                'title_en': 'General and Administrative Requirements',
                'sections': [
                    {'code': '1.1', 'title_ar': 'النطاق والتطبيق'},
                    {'code': '1.5', 'title_ar': 'متطلبات السلامة العامة'}
                ]
            },
            'SBC 201': {
                'title_ar': 'كود البناء',
                'title_en': 'Building Code',
                'sections': [
                    {'code': '2.2', 'title_ar': 'أنظمة الأسقف'},
                    {'code': '2.3', 'title_ar': 'الجدران'},
                    {'code': '2.4', 'title_ar': 'أنظمة الأرضيات'},
                    {'code': '2.6', 'title_ar': 'الأبواب والنوافذ'}
                ]
            },
            'SBC 301': {
                'title_ar': 'الكود الإنشائي',
                'title_en': 'Structural Code',
                'sections': [
                    {'code': '3.4', 'title_ar': 'الخرسانة المسلحة'},
                    {'code': '3.5', 'title_ar': 'الحديد والمعادن'}
                ]
            },
            'SBC 401': {
                'title_ar': 'الكود الكهربائي',
                'title_en': 'Electrical Code',
                'sections': [
                    {'code': '4.2', 'title_ar': 'السلامة الكهربائية'},
                    {'code': '4.3', 'title_ar': 'التركيبات الكهربائية'}
                ]
            },
            'SBC 501': {
                'title_ar': 'كود السباكة',
                'title_en': 'Plumbing Code',
                'sections': [
                    {'code': '5.1', 'title_ar': 'أنظمة المياه'},
                    {'code': '5.2', 'title_ar': 'أنظمة الصرف الصحي'}
                ]
            },
            'SBC 801': {
                'title_ar': 'كود الحماية من الحريق',
                'title_en': 'Fire Protection Code',
                'sections': [
                    {'code': '8.2', 'title_ar': 'مخارج الطوارئ'},
                    {'code': '8.3', 'title_ar': 'أنظمة الإنذار'}
                ]
            }
        }
    
    def get_database_statistics(self) -> Dict[str, Any]:
        """Get statistics about the defect database"""
        severity_counts = {}
        category_counts = {}
        
        for defect in self.defects.values():
            severity = defect.get('severity', 'unknown')
            category = defect.get('category', 'unknown')
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            category_counts[category] = category_counts.get(category, 0) + 1
        
        return {
            'total_defects': len(self.defects),
            'categories': len(self.categories),
            'saudi_codes': len(self.saudi_building_codes),
            'severity_distribution': severity_counts,
            'category_distribution': category_counts,
            'avg_repair_cost': sum(d.get('estimated_cost_sar', 0) for d in self.defects.values()) / len(self.defects),
            'avg_repair_time': sum(d.get('repair_time_hours', 0) for d in self.defects.values()) / len(self.defects)
        }

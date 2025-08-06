<?php

namespace App\Services;

use App\Models\InspectionItem;
use App\Models\Report;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;

class ReportGenerationService
{
    /**
     * Generate comprehensive report from AI analysis
     */
    public function generateReport(int $inspectionItemId, array $aiAnalysis): array
    {
        try {
            $inspectionItem = InspectionItem::findOrFail($inspectionItemId);
            
            // Create report record
            $report = $this->createReportRecord($inspectionItem, $aiAnalysis);
            
            // Generate recommendations
            $recommendations = $this->generateRecommendations($aiAnalysis);
            
            // Calculate costs and priorities
            $costAnalysis = $this->calculateCostAnalysis($aiAnalysis);
            
            // Generate executive summary
            $executiveSummary = $this->generateExecutiveSummary($aiAnalysis, $costAnalysis);
            
            return [
                'report_id' => $report->id,
                'inspection_item_id' => $inspectionItemId,
                'executive_summary' => $executiveSummary,
                'detected_defects' => $aiAnalysis['detected_defects'] ?? [],
                'recommendations' => $recommendations,
                'cost_analysis' => $costAnalysis,
                'priority_actions' => $this->getPriorityActions($aiAnalysis),
                'compliance_status' => $this->getComplianceStatus($aiAnalysis),
                'next_steps' => $this->getNextSteps($aiAnalysis),
                'report_metadata' => [
                    'generated_at' => now(),
                    'ai_confidence' => $aiAnalysis['confidence_score'] ?? 0,
                    'analysis_type' => $aiAnalysis['analysis_status'] ?? 'unknown',
                    'category' => $inspectionItem->category
                ]
            ];
            
        } catch (\Exception $e) {
            Log::error('Report generation failed', [
                'inspection_item_id' => $inspectionItemId,
                'error' => $e->getMessage()
            ]);
            
            throw new \Exception('فشل في إنشاء التقرير: ' . $e->getMessage());
        }
    }
    
    /**
     * Create report database record
     */
    protected function createReportRecord(InspectionItem $inspectionItem, array $aiAnalysis): Report
    {
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        $totalCost = array_sum(array_column($detectedDefects, 'estimated_cost'));
        
        return Report::create([
            'inspection_item_id' => $inspectionItem->id,
            'report_type' => 'ai_analysis',
            'detected_defects' => $detectedDefects,
            'total_defects_count' => count($detectedDefects),
            'critical_defects_count' => count(array_filter($detectedDefects, function($defect) {
                return ($defect['severity'] ?? 'medium') === 'critical';
            })),
            'total_estimated_cost' => $totalCost,
            'confidence_score' => $aiAnalysis['confidence_score'] ?? 0,
            'ai_model_version' => $aiAnalysis['ai_model_version'] ?? '1.0',
            'processing_time' => $aiAnalysis['processing_time'] ?? 0,
            'status' => 'completed',
            'metadata' => [
                'category' => $inspectionItem->category,
                'images_analyzed' => $aiAnalysis['total_images_analyzed'] ?? 0,
                'analysis_timestamp' => $aiAnalysis['analysis_timestamp'] ?? now()
            ]
        ]);
    }
    
    /**
     * Generate recommendations based on AI analysis
     */
    protected function generateRecommendations(array $aiAnalysis): array
    {
        $recommendations = [];
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        
        // Add AI-generated recommendations
        if (!empty($aiAnalysis['recommendations'])) {
            $recommendations = array_merge($recommendations, $aiAnalysis['recommendations']);
        }
        
        // Generate category-specific recommendations
        $criticalDefects = array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'critical';
        });
        
        if (!empty($criticalDefects)) {
            $recommendations[] = [
                'type' => 'critical',
                'title_ar' => 'إجراءات عاجلة مطلوبة',
                'title_en' => 'Urgent Actions Required',
                'description_ar' => 'توجد ' . count($criticalDefects) . ' مشاكل حرجة تتطلب إصلاحاً فورياً قبل التسليم',
                'description_en' => 'There are ' . count($criticalDefects) . ' critical issues requiring immediate repair before handover',
                'priority' => 1,
                'estimated_time' => $this->calculateTotalRepairTime($criticalDefects) . ' ساعة'
            ];
        }
        
        // Add Saudi Building Code compliance recommendations
        $nonCompliantDefects = array_filter($detectedDefects, function($defect) {
            return ($defect['compliance_status'] ?? 'compliant') === 'non_compliant';
        });
        
        if (!empty($nonCompliantDefects)) {
            $recommendations[] = [
                'type' => 'compliance',
                'title_ar' => 'مطابقة كود البناء السعودي',
                'title_en' => 'Saudi Building Code Compliance',
                'description_ar' => 'يجب معالجة المخالفات لضمان المطابقة مع كود البناء السعودي',
                'description_en' => 'Violations must be addressed to ensure Saudi Building Code compliance',
                'priority' => 1,
                'affected_codes' => array_unique(array_column($nonCompliantDefects, 'saudi_code_reference'))
            ];
        }
        
        // Add cost optimization recommendations
        $totalCost = array_sum(array_column($detectedDefects, 'estimated_cost'));
        if ($totalCost > 5000) {
            $recommendations[] = [
                'type' => 'cost_optimization',
                'title_ar' => 'تحسين التكاليف',
                'title_en' => 'Cost Optimization',
                'description_ar' => 'يُنصح بالحصول على عروض أسعار متعددة لتقليل تكلفة الإصلاحات',
                'description_en' => 'Consider obtaining multiple quotes to reduce repair costs',
                'priority' => 3,
                'potential_savings' => 'حتى 20% من التكلفة الإجمالية'
            ];
        }
        
        return $recommendations;
    }
    
    /**
     * Calculate comprehensive cost analysis
     */
    protected function calculateCostAnalysis(array $aiAnalysis): array
    {
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        
        if (empty($detectedDefects)) {
            return [
                'total_cost' => 0,
                'cost_breakdown' => [],
                'cost_by_severity' => [],
                'cost_by_category' => [],
                'cost_priority' => 'low'
            ];
        }
        
        // Calculate total cost
        $totalCost = array_sum(array_column($detectedDefects, 'estimated_cost'));
        
        // Cost breakdown by defect
        $costBreakdown = array_map(function($defect) {
            return [
                'defect_name_ar' => $defect['defect_name_ar'] ?? 'عيب غير محدد',
                'defect_code' => $defect['defect_code'] ?? 'UNKNOWN',
                'cost' => $defect['estimated_cost'] ?? 0,
                'percentage' => 0 // Will be calculated below
            ];
        }, $detectedDefects);
        
        // Calculate percentages
        foreach ($costBreakdown as &$item) {
            $item['percentage'] = $totalCost > 0 ? round(($item['cost'] / $totalCost) * 100, 1) : 0;
        }
        
        // Cost by severity
        $costBySeverity = [];
        foreach ($detectedDefects as $defect) {
            $severity = $defect['severity'] ?? 'medium';
            $cost = $defect['estimated_cost'] ?? 0;
            
            if (!isset($costBySeverity[$severity])) {
                $costBySeverity[$severity] = ['cost' => 0, 'count' => 0];
            }
            
            $costBySeverity[$severity]['cost'] += $cost;
            $costBySeverity[$severity]['count']++;
        }
        
        // Cost by category
        $costByCategory = [];
        foreach ($detectedDefects as $defect) {
            $category = $defect['category'] ?? 'unknown';
            $cost = $defect['estimated_cost'] ?? 0;
            
            if (!isset($costByCategory[$category])) {
                $costByCategory[$category] = ['cost' => 0, 'count' => 0];
            }
            
            $costByCategory[$category]['cost'] += $cost;
            $costByCategory[$category]['count']++;
        }
        
        // Determine cost priority
        $costPriority = 'low';
        if ($totalCost > 10000) {
            $costPriority = 'high';
        } elseif ($totalCost > 3000) {
            $costPriority = 'medium';
        }
        
        return [
            'total_cost' => $totalCost,
            'cost_breakdown' => $costBreakdown,
            'cost_by_severity' => $costBySeverity,
            'cost_by_category' => $costByCategory,
            'cost_priority' => $costPriority,
            'currency' => 'SAR',
            'cost_confidence' => $aiAnalysis['confidence_score'] ?? 0,
            'cost_notes' => [
                'التكاليف تقديرية وقد تختلف حسب المنطقة ومقاول التنفيذ',
                'يُنصح بالحصول على عروض أسعار مباشرة من المقاولين',
                'التكاليف لا تشمل ضريبة القيمة المضافة'
            ]
        ];
    }
    
    /**
     * Generate executive summary
     */
    protected function generateExecutiveSummary(array $aiAnalysis, array $costAnalysis): array
    {
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        $totalDefects = count($detectedDefects);
        
        $criticalCount = count(array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'critical';
        }));
        
        $mediumCount = count(array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'medium';
        }));
        
        $acceptableCount = count(array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'acceptable';
        }));
        
        // Determine overall status
        $overallStatus = 'excellent';
        if ($criticalCount > 0) {
            $overallStatus = 'needs_attention';
        } elseif ($mediumCount > 3) {
            $overallStatus = 'fair';
        } elseif ($totalDefects > 0) {
            $overallStatus = 'good';
        }
        
        // Generate summary text
        $summaryText = $this->generateSummaryText($totalDefects, $criticalCount, $mediumCount, $costAnalysis['total_cost']);
        
        return [
            'overall_status' => $overallStatus,
            'total_defects' => $totalDefects,
            'critical_defects' => $criticalCount,
            'medium_defects' => $mediumCount,
            'acceptable_defects' => $acceptableCount,
            'total_estimated_cost' => $costAnalysis['total_cost'],
            'confidence_score' => $aiAnalysis['confidence_score'] ?? 0,
            'summary_text_ar' => $summaryText['ar'],
            'summary_text_en' => $summaryText['en'],
            'status_color' => $this->getStatusColor($overallStatus),
            'completion_percentage' => $this->calculateCompletionPercentage($overallStatus),
            'key_findings' => $this->getKeyFindings($detectedDefects)
        ];
    }
    
    /**
     * Generate summary text in Arabic and English
     */
    protected function generateSummaryText(int $totalDefects, int $criticalCount, int $mediumCount, float $totalCost): array
    {
        if ($totalDefects === 0) {
            return [
                'ar' => 'تم فحص الصور بنجاح ولم يتم اكتشاف أي مشاكل واضحة. يُنصح بالفحص الميداني للتأكد من جودة الأعمال.',
                'en' => 'Images analyzed successfully with no obvious issues detected. Field inspection is recommended to confirm work quality.'
            ];
        }
        
        $summaryAr = "تم اكتشاف {$totalDefects} مشكلة في الصور المرفوعة";
        $summaryEn = "Detected {$totalDefects} issues in the uploaded images";
        
        if ($criticalCount > 0) {
            $summaryAr .= "، منها {$criticalCount} مشاكل حرجة تتطلب إصلاحاً فورياً";
            $summaryEn .= ", including {$criticalCount} critical issues requiring immediate repair";
        }
        
        if ($mediumCount > 0) {
            $summaryAr .= " و {$mediumCount} مشاكل متوسطة";
            $summaryEn .= " and {$mediumCount} medium-priority issues";
        }
        
        if ($totalCost > 0) {
            $summaryAr .= ". التكلفة التقديرية للإصلاحات: " . number_format($totalCost, 2) . " ريال سعودي";
            $summaryEn .= ". Estimated repair cost: " . number_format($totalCost, 2) . " SAR";
        }
        
        return ['ar' => $summaryAr, 'en' => $summaryEn];
    }
    
    /**
     * Get priority actions
     */
    protected function getPriorityActions(array $aiAnalysis): array
    {
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        $actions = [];
        
        // Critical actions first
        $criticalDefects = array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'critical' && ($defect['priority_level'] ?? 5) <= 2;
        });
        
        foreach ($criticalDefects as $defect) {
            $actions[] = [
                'priority' => 1,
                'type' => 'critical_repair',
                'title_ar' => 'إصلاح عاجل: ' . ($defect['defect_name_ar'] ?? 'عيب حرج'),
                'title_en' => 'Urgent Repair: ' . ($defect['defect_name_en'] ?? 'Critical Defect'),
                'description_ar' => $defect['recommendation'] ?? 'يتطلب إصلاحاً فورياً',
                'estimated_cost' => $defect['estimated_cost'] ?? 0,
                'estimated_time' => $defect['estimated_repair_time'] ?? '4 ساعات',
                'requires_specialist' => true,
                'saudi_code_reference' => $defect['saudi_code_reference'] ?? ''
            ];
        }
        
        // Add compliance actions
        $nonCompliantDefects = array_filter($detectedDefects, function($defect) {
            return ($defect['compliance_status'] ?? 'compliant') === 'non_compliant';
        });
        
        if (!empty($nonCompliantDefects)) {
            $actions[] = [
                'priority' => 1,
                'type' => 'compliance',
                'title_ar' => 'ضمان المطابقة مع كود البناء السعودي',
                'title_en' => 'Ensure Saudi Building Code Compliance',
                'description_ar' => 'مراجعة وإصلاح جميع المخالفات المكتشفة',
                'affected_defects_count' => count($nonCompliantDefects),
                'requires_specialist' => true
            ];
        }
        
        // Sort by priority
        usort($actions, function($a, $b) {
            return $a['priority'] <=> $b['priority'];
        });
        
        return array_slice($actions, 0, 5); // Return top 5 priority actions
    }
    
    /**
     * Get compliance status
     */
    protected function getComplianceStatus(array $aiAnalysis): array
    {
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        
        $compliantCount = 0;
        $nonCompliantCount = 0;
        $reviewRequiredCount = 0;
        
        foreach ($detectedDefects as $defect) {
            $status = $defect['compliance_status'] ?? 'requires_review';
            
            switch ($status) {
                case 'compliant':
                    $compliantCount++;
                    break;
                case 'non_compliant':
                    $nonCompliantCount++;
                    break;
                default:
                    $reviewRequiredCount++;
                    break;
            }
        }
        
        $totalDefects = count($detectedDefects);
        $overallCompliance = 'compliant';
        
        if ($nonCompliantCount > 0) {
            $overallCompliance = 'non_compliant';
        } elseif ($reviewRequiredCount > 0) {
            $overallCompliance = 'requires_review';
        }
        
        return [
            'overall_status' => $overallCompliance,
            'compliant_items' => $compliantCount,
            'non_compliant_items' => $nonCompliantCount,
            'review_required_items' => $reviewRequiredCount,
            'total_items' => $totalDefects,
            'compliance_percentage' => $totalDefects > 0 ? round(($compliantCount / $totalDefects) * 100, 1) : 100,
            'saudi_codes_referenced' => array_unique(array_filter(array_column($detectedDefects, 'saudi_code_reference')))
        ];
    }
    
    /**
     * Get next steps
     */
    protected function getNextSteps(array $aiAnalysis): array
    {
        $detectedDefects = $aiAnalysis['detected_defects'] ?? [];
        $steps = [];
        
        if (empty($detectedDefects)) {
            return [
                [
                    'step' => 1,
                    'title_ar' => 'إجراء فحص ميداني شامل',
                    'title_en' => 'Conduct comprehensive field inspection',
                    'description_ar' => 'على الرغم من عدم اكتشاف مشاكل في الصور، يُنصح بالفحص الميداني للتأكد',
                    'timeline' => 'في أقرب وقت ممكن',
                    'responsible' => 'مهندس متخصص'
                ],
                [
                    'step' => 2,
                    'title_ar' => 'التحضير للتسليم',
                    'title_en' => 'Prepare for handover',
                    'description_ar' => 'التأكد من جميع المتطلبات قبل التسليم النهائي',
                    'timeline' => 'حسب الجدول المحدد',
                    'responsible' => 'فريق المشروع'
                ]
            ];
        }
        
        // Step 1: Handle critical issues
        $criticalDefects = array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'critical';
        });
        
        if (!empty($criticalDefects)) {
            $steps[] = [
                'step' => 1,
                'title_ar' => 'إصلاح المشاكل الحرجة فوراً',
                'title_en' => 'Fix critical issues immediately',
                'description_ar' => 'معالجة ' . count($criticalDefects) . ' مشاكل حرجة قبل المتابعة',
                'timeline' => 'خلال 24-48 ساعة',
                'responsible' => 'مقاول متخصص',
                'estimated_cost' => array_sum(array_column($criticalDefects, 'estimated_cost'))
            ];
        }
        
        // Step 2: Medium priority issues
        $mediumDefects = array_filter($detectedDefects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'medium';
        });
        
        if (!empty($mediumDefects)) {
            $steps[] = [
                'step' => count($steps) + 1,
                'title_ar' => 'معالجة المشاكل المتوسطة',
                'title_en' => 'Address medium priority issues',
                'description_ar' => 'إصلاح ' . count($mediumDefects) . ' مشاكل متوسطة الأولوية',
                'timeline' => 'خلال أسبوع',
                'responsible' => 'فريق الصيانة',
                'estimated_cost' => array_sum(array_column($mediumDefects, 'estimated_cost'))
            ];
        }
        
        // Step 3: Final inspection
        $steps[] = [
            'step' => count($steps) + 1,
            'title_ar' => 'فحص نهائي شامل',
            'title_en' => 'Comprehensive final inspection',
            'description_ar' => 'فحص ميداني شامل للتأكد من جودة الإصلاحات',
            'timeline' => 'بعد اكتمال الإصلاحات',
            'responsible' => 'مهندس مستقل',
            'deliverables' => ['تقرير فحص نهائي', 'شهادة مطابقة', 'صور موثقة']
        ];
        
        // Step 4: Documentation and handover
        $steps[] = [
            'step' => count($steps) + 1,
            'title_ar' => 'التوثيق والتسليم',
            'title_en' => 'Documentation and handover',
            'description_ar' => 'إعداد التقارير النهائية وتسليم المشروع',
            'timeline' => 'بعد الفحص النهائي',
            'responsible' => 'مدير المشروع',
            'deliverables' => ['ملف المشروع الكامل', 'ضمانات الأعمال', 'دليل الصيانة']
        ];
        
        return $steps;
    }
    
    /**
     * Calculate total repair time for defects
     */
    protected function calculateTotalRepairTime(array $defects): int
    {
        $totalHours = 0;
        
        foreach ($defects as $defect) {
            $timeString = $defect['estimated_repair_time'] ?? '4 ساعة';
            // Extract number from Arabic time string
            preg_match('/\d+/', $timeString, $matches);
            $hours = isset($matches[0]) ? (int)$matches[0] : 4;
            $totalHours += $hours;
        }
        
        return $totalHours;
    }
    
    /**
     * Get status color based on overall status
     */
    protected function getStatusColor(string $status): string
    {
        $colors = [
            'excellent' => '#16a34a',
            'good' => '#65a30d',
            'fair' => '#eab308',
            'needs_attention' => '#f97316',
            'poor' => '#dc2626'
        ];
        
        return $colors[$status] ?? '#6b7280';
    }
    
    /**
     * Calculate completion percentage based on status
     */
    protected function calculateCompletionPercentage(string $status): int
    {
        $percentages = [
            'excellent' => 95,
            'good' => 85,
            'fair' => 70,
            'needs_attention' => 50,
            'poor' => 25
        ];
        
        return $percentages[$status] ?? 60;
    }
    
    /**
     * Get key findings from detected defects
     */
    protected function getKeyFindings(array $detectedDefects): array
    {
        $findings = [];
        
        // Group by severity
        $bySeverity = [];
        foreach ($detectedDefects as $defect) {
            $severity = $defect['severity'] ?? 'medium';
            if (!isset($bySeverity[$severity])) {
                $bySeverity[$severity] = [];
            }
            $bySeverity[$severity][] = $defect;
        }
        
        // Critical findings
        if (!empty($bySeverity['critical'])) {
            $findings[] = [
                'type' => 'critical',
                'title_ar' => 'مشاكل حرجة مكتشفة',
                'title_en' => 'Critical Issues Detected',
                'count' => count($bySeverity['critical']),
                'description_ar' => 'تتطلب إجراءات فورية قبل التسليم',
                'icon' => 'error',
                'color' => '#dc2626'
            ];
        }
        
        // Most expensive defect
        if (!empty($detectedDefects)) {
            $mostExpensive = array_reduce($detectedDefects, function($carry, $defect) {
                $cost = $defect['estimated_cost'] ?? 0;
                return ($carry === null || $cost > $carry['estimated_cost']) ? $defect : $carry;
            });
            
            if ($mostExpensive && $mostExpensive['estimated_cost'] > 500) {
                $findings[] = [
                    'type' => 'cost',
                    'title_ar' => 'أعلى تكلفة إصلاح',
                    'title_en' => 'Highest Repair Cost',
                    'defect_name' => $mostExpensive['defect_name_ar'] ?? 'عيب غير محدد',
                    'cost' => $mostExpensive['estimated_cost'],
                    'description_ar' => 'يُنصح بالحصول على عروض أسعار متعددة',
                    'icon' => 'monetization_on',
                    'color' => '#f59e0b'
                ];
            }
        }
        
        // Compliance issues
        $nonCompliant = array_filter($detectedDefects, function($defect) {
            return ($defect['compliance_status'] ?? 'compliant') === 'non_compliant';
        });
        
        if (!empty($nonCompliant)) {
            $findings[] = [
                'type' => 'compliance',
                'title_ar' => 'مخالفات كود البناء',
                'title_en' => 'Building Code Violations',
                'count' => count($nonCompliant),
                'description_ar' => 'يجب معالجتها لضمان المطابقة',
                'icon' => 'gavel',
                'color' => '#dc2626'
            ];
        }
        
        return $findings;
    }
}

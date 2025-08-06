<?php

namespace App\Services;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;

class AIImageAnalysisService
{
    protected $aiServiceUrl;
    protected $timeout;

    public function __construct()
    {
        $this->aiServiceUrl = config('services.ai.url', 'http://localhost:5000');
        $this->timeout = config('services.ai.timeout', 120); // 2 minutes
    }

    /**
     * Analyze images using AI service
     */
    public function analyzeImages(array $images, string $category): array
    {
        try {
            // Prepare images for AI analysis
            $imageData = $this->prepareImagesForAnalysis($images);

            // Call Python AI service
            $response = Http::timeout($this->timeout)
                ->post("{$this->aiServiceUrl}/analyze-images", [
                    'images' => $imageData,
                    'category' => $category,
                    'analysis_type' => 'comprehensive',
                    'saudi_building_code' => true
                ]);

            if ($response->successful()) {
                $result = $response->json();
                return $this->processAIResponse($result, $category);
            }

            // Fallback if AI service is unavailable
            Log::warning('AI service unavailable, using fallback analysis', [
                'category' => $category,
                'image_count' => count($images)
            ]);

            return $this->getFallbackAnalysis($images, $category);

        } catch (\Exception $e) {
            Log::error('AI analysis failed', [
                'error' => $e->getMessage(),
                'category' => $category,
                'image_count' => count($images)
            ]);

            return $this->getFallbackAnalysis($images, $category);
        }
    }

    /**
     * Prepare images for AI analysis
     */
    protected function prepareImagesForAnalysis(array $images): array
    {
        $imageData = [];

        foreach ($images as $image) {
            try {
                $imagePath = $image['path'];
                
                if (Storage::disk('public')->exists($imagePath)) {
                    $fullPath = Storage::disk('public')->path($imagePath);
                    $imageContent = base64_encode(file_get_contents($fullPath));
                    
                    $imageData[] = [
                        'id' => $image['path'],
                        'content' => $imageContent,
                        'format' => pathinfo($imagePath, PATHINFO_EXTENSION),
                        'size' => $image['size'] ?? 0,
                        'uploaded_at' => $image['uploaded_at'] ?? now()
                    ];
                }
            } catch (\Exception $e) {
                Log::warning('Failed to prepare image for analysis', [
                    'image_path' => $image['path'],
                    'error' => $e->getMessage()
                ]);
            }
        }

        return $imageData;
    }

    /**
     * Process AI service response
     */
    protected function processAIResponse(array $response, string $category): array
    {
        $detectedDefects = [];
        $overallConfidence = $response['overall_confidence'] ?? 0.0;

        // Process each detected defect
        foreach ($response['detections'] ?? [] as $detection) {
            $defectedDefects[] = [
                'defect_id' => $detection['defect_id'] ?? null,
                'defect_code' => $detection['defect_code'] ?? 'UNKNOWN',
                'defect_name_ar' => $detection['defect_name_ar'] ?? 'عيب غير محدد',
                'defect_name_en' => $detection['defect_name_en'] ?? 'Unknown Defect',
                'category' => $category,
                'severity' => $detection['severity'] ?? 'medium',
                'confidence' => $detection['confidence'] ?? 0.0,
                'description' => $detection['description'] ?? '',
                'location' => $detection['location'] ?? null,
                'estimated_cost' => $detection['estimated_cost'] ?? 0.0,
                'repair_method' => $detection['repair_method'] ?? '',
                'recommendation' => $detection['recommendation'] ?? '',
                'saudi_code_reference' => $detection['saudi_code_reference'] ?? '',
                'detected_in_image' => $detection['image_id'] ?? null,
                'bounding_box' => $detection['bounding_box'] ?? null
            ];
        }

        return [
            'analysis_status' => 'completed',
            'analysis_timestamp' => now(),
            'category' => $category,
            'total_images_analyzed' => count($response['analyzed_images'] ?? []),
            'detected_defects' => $detectedDefects,
            'defect_count' => count($detectedDefects),
            'confidence_score' => $overallConfidence,
            'critical_issues_count' => count(array_filter($detectedDefects, function($defect) {
                return $defect['severity'] === 'critical';
            })),
            'total_estimated_cost' => array_sum(array_column($detectedDefects, 'estimated_cost')),
            'recommendations' => $response['recommendations'] ?? [],
            'ai_model_version' => $response['model_version'] ?? '1.0',
            'processing_time' => $response['processing_time'] ?? 0
        ];
    }

    /**
     * Fallback analysis when AI service is unavailable
     */
    protected function getFallbackAnalysis(array $images, string $category): array
    {
        // Basic analysis based on category and common issues
        $commonDefects = $this->getCommonDefectsByCategory($category);
        
        return [
            'analysis_status' => 'fallback',
            'analysis_timestamp' => now(),
            'category' => $category,
            'total_images_analyzed' => count($images),
            'detected_defects' => $commonDefects,
            'defect_count' => count($commonDefects),
            'confidence_score' => 0.3, // Low confidence for fallback
            'critical_issues_count' => 0,
            'total_estimated_cost' => array_sum(array_column($commonDefects, 'estimated_cost')),
            'recommendations' => [
                'يُنصح بإعادة الفحص بواسطة مهندس متخصص',
                'تحقق من مطابقة الأعمال لكود البناء السعودي',
                'قم بتوثيق أي مشاكل إضافية قد تكتشفها'
            ],
            'ai_model_version' => 'fallback',
            'processing_time' => 0,
            'note' => 'تم إجراء تحليل أساسي بسبب عدم توفر خدمة الذكاء الاصطناعي'
        ];
    }

    /**
     * Get common defects by category for fallback
     */
    protected function getCommonDefectsByCategory(string $category): array
    {
        $commonDefects = [
            'general_site' => [
                [
                    'defect_code' => 'GS001',
                    'defect_name_ar' => 'عدم تنظيف الموقع',
                    'defect_name_en' => 'Site not cleaned',
                    'severity' => 'medium',
                    'estimated_cost' => 500.00,
                    'recommendation' => 'تنظيف شامل للموقع قبل التسليم'
                ]
            ],
            'electrical' => [
                [
                    'defect_code' => 'EL001',
                    'defect_name_ar' => 'أفياش كهربائية غير محمية',
                    'defect_name_en' => 'Unprotected electrical outlets',
                    'severity' => 'critical',
                    'estimated_cost' => 200.00,
                    'recommendation' => 'تركيب أفياش محمية حسب كود البناء السعودي'
                ]
            ],
            'plumbing' => [
                [
                    'defect_code' => 'PL001',
                    'defect_name_ar' => 'تسريب في الأنابيب',
                    'defect_name_en' => 'Pipe leakage',
                    'severity' => 'critical',
                    'estimated_cost' => 800.00,
                    'recommendation' => 'إصلاح التسريب فوراً لتجنب الأضرار'
                ]
            ]
        ];

        return $commonDefects[$category] ?? [];
    }

    /**
     * Get analysis statistics
     */
    public function getAnalysisStatistics(): array
    {
        try {
            $response = Http::timeout(10)->get("{$this->aiServiceUrl}/statistics");
            
            if ($response->successful()) {
                return $response->json();
            }
        } catch (\Exception $e) {
            Log::warning('Failed to get AI statistics', ['error' => $e->getMessage()]);
        }

        return [
            'total_analyses' => 0,
            'accuracy_rate' => 0.0,
            'avg_processing_time' => 0.0,
            'available_models' => [],
            'service_status' => 'unavailable'
        ];
    }

    /**
     * Check if AI service is available
     */
    public function isServiceAvailable(): bool
    {
        try {
            $response = Http::timeout(5)->get("{$this->aiServiceUrl}/health");
            return $response->successful();
        } catch (\Exception $e) {
            return false;
        }
    }
}

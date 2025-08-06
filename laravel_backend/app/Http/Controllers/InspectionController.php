<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Http\JsonResponse;
use App\Services\AIImageAnalysisService;
use App\Services\ReportGenerationService;
use App\Models\Inspection;
use App\Models\InspectionItem;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Facades\Validator;
use Intervention\Image\Facades\Image;

class InspectionController extends Controller
{
    protected $aiService;
    protected $reportService;

    public function __construct(
        AIImageAnalysisService $aiService,
        ReportGenerationService $reportService
    ) {
        $this->aiService = $aiService;
        $this->reportService = $reportService;
    }

    /**
     * Create a new inspection
     */
    public function create(Request $request): JsonResponse
    {
        $validator = Validator::make($request->all(), [
            'client_id' => 'required|exists:clients,id',
            'engineer_id' => 'required|exists:users,id',
            'project_name' => 'required|string|max:255',
            'project_location' => 'required|string',
            'inspection_date' => 'required|date',
        ]);

        if ($validator->fails()) {
            return response()->json([
                'status' => 'error',
                'errors' => $validator->errors()
            ], 422);
        }

        $inspection = Inspection::create([
            'client_id' => $request->client_id,
            'engineer_id' => $request->engineer_id,
            'project_name' => $request->project_name,
            'project_location' => $request->project_location,
            'inspection_date' => $request->inspection_date,
            'status' => 'draft',
            'report_id' => 'RS' . date('YmdHis') . rand(100, 999)
        ]);

        return response()->json([
            'status' => 'success',
            'data' => $inspection,
            'message' => 'تم إنشاء الفحص بنجاح'
        ]);
    }

    /**
     * Upload images for inspection item
     */
    public function uploadImages(Request $request): JsonResponse
    {
        $validator = Validator::make($request->all(), [
            'inspection_id' => 'required|exists:inspections,id',
            'category' => 'required|string',
            'images' => 'required|array|min:1|max:10',
            'images.*' => 'image|mimes:jpeg,png,jpg|max:10240' // 10MB max
        ]);

        if ($validator->fails()) {
            return response()->json([
                'status' => 'error',
                'errors' => $validator->errors()
            ], 422);
        }

        try {
            $inspection = Inspection::findOrFail($request->inspection_id);
            
            // Find or create inspection item
            $inspectionItem = InspectionItem::firstOrCreate([
                'inspection_id' => $inspection->id,
                'category' => $request->category
            ]);

            $uploadedImages = [];
            $existingImages = $inspectionItem->images ?? [];

            foreach ($request->file('images') as $image) {
                // Generate unique filename
                $filename = time() . '_' . uniqid() . '.' . $image->getClientOriginalExtension();
                $path = 'inspections/' . $inspection->id . '/' . $request->category . '/' . $filename;

                // Resize and compress image
                $processedImage = Image::make($image)
                    ->resize(1920, 1080, function ($constraint) {
                        $constraint->aspectRatio();
                        $constraint->upsize();
                    })
                    ->encode('jpg', 85);

                // Store the image
                Storage::disk('public')->put($path, $processedImage);

                $uploadedImages[] = [
                    'path' => $path,
                    'url' => Storage::url($path),
                    'original_name' => $image->getClientOriginalName(),
                    'size' => $image->getSize(),
                    'uploaded_at' => now(),
                ];
            }

            // Merge with existing images
            $allImages = array_merge($existingImages, $uploadedImages);
            $inspectionItem->update(['images' => $allImages]);

            return response()->json([
                'status' => 'success',
                'data' => [
                    'inspection_item_id' => $inspectionItem->id,
                    'uploaded_images' => $uploadedImages,
                    'total_images' => count($allImages)
                ],
                'message' => 'تم رفع الصور بنجاح'
            ]);

        } catch (\Exception $e) {
            return response()->json([
                'status' => 'error',
                'message' => 'خطأ في رفع الصور: ' . $e->getMessage()
            ], 500);
        }
    }

    /**
     * Generate AI-powered report for inspection item
     */
    public function generateReport(Request $request): JsonResponse
    {
        $validator = Validator::make($request->all(), [
            'inspection_item_id' => 'required|exists:inspection_items,id',
        ]);

        if ($validator->fails()) {
            return response()->json([
                'status' => 'error',
                'errors' => $validator->errors()
            ], 422);
        }

        try {
            $inspectionItem = InspectionItem::findOrFail($request->inspection_item_id);
            
            if (empty($inspectionItem->images)) {
                return response()->json([
                    'status' => 'error',
                    'message' => 'لا توجد صور لتحليلها'
                ], 400);
            }

            // Call AI service for image analysis
            $aiAnalysis = $this->aiService->analyzeImages(
                $inspectionItem->images, 
                $inspectionItem->category
            );

            // Generate comprehensive report
            $report = $this->reportService->generateReport(
                $inspectionItem->id, 
                $aiAnalysis
            );

            // Update inspection item with AI analysis
            $inspectionItem->update([
                'ai_analysis' => $aiAnalysis,
                'report_generated' => true,
                'analysis_completed_at' => now()
            ]);

            return response()->json([
                'status' => 'success',
                'data' => [
                    'inspection_item_id' => $inspectionItem->id,
                    'ai_analysis' => $aiAnalysis,
                    'report' => $report,
                    'total_defects_found' => count($aiAnalysis['detected_defects'] ?? []),
                    'estimated_total_cost' => $report['total_estimated_cost'] ?? 0
                ],
                'message' => 'تم إنشاء التقرير الذكي بنجاح'
            ]);

        } catch (\Exception $e) {
            return response()->json([
                'status' => 'error',
                'message' => 'خطأ في إنشاء التقرير: ' . $e->getMessage()
            ], 500);
        }
    }

    /**
     * Get inspection details with all items
     */
    public function show($id): JsonResponse
    {
        try {
            $inspection = Inspection::with([
                'client',
                'engineer',
                'items.reports.defectTypes'
            ])->findOrFail($id);

            return response()->json([
                'status' => 'success',
                'data' => $inspection
            ]);

        } catch (\Exception $e) {
            return response()->json([
                'status' => 'error',
                'message' => 'Inspection not found'
            ], 404);
        }
    }

    /**
     * Get all inspections with filters
     */
    public function index(Request $request): JsonResponse
    {
        $query = Inspection::with(['client', 'engineer']);

        // Apply filters
        if ($request->has('status')) {
            $query->where('status', $request->status);
        }

        if ($request->has('engineer_id')) {
            $query->where('engineer_id', $request->engineer_id);
        }

        if ($request->has('client_id')) {
            $query->where('client_id', $request->client_id);
        }

        if ($request->has('date_from')) {
            $query->whereDate('inspection_date', '>=', $request->date_from);
        }

        if ($request->has('date_to')) {
            $query->whereDate('inspection_date', '<=', $request->date_to);
        }

        $inspections = $query->orderBy('created_at', 'desc')
                           ->paginate($request->get('per_page', 15));

        return response()->json([
            'status' => 'success',
            'data' => $inspections
        ]);
    }

    /**
     * Update inspection status
     */
    public function updateStatus(Request $request, $id): JsonResponse
    {
        $validator = Validator::make($request->all(), [
            'status' => 'required|in:draft,in_progress,completed,submitted'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'status' => 'error',
                'errors' => $validator->errors()
            ], 422);
        }

        try {
            $inspection = Inspection::findOrFail($id);
            $inspection->update(['status' => $request->status]);

            return response()->json([
                'status' => 'success',
                'data' => $inspection,
                'message' => 'تم تحديث حالة الفحص بنجاح'
            ]);

        } catch (\Exception $e) {
            return response()->json([
                'status' => 'error',
                'message' => 'خطأ في تحديث الحالة'
            ], 500);
        }
    }

    /**
     * Delete inspection item image
     */
    public function deleteImage(Request $request): JsonResponse
    {
        $validator = Validator::make($request->all(), [
            'inspection_item_id' => 'required|exists:inspection_items,id',
            'image_path' => 'required|string'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'status' => 'error',
                'errors' => $validator->errors()
            ], 422);
        }

        try {
            $inspectionItem = InspectionItem::findOrFail($request->inspection_item_id);
            $images = $inspectionItem->images ?? [];

            // Find and remove the image
            $updatedImages = array_filter($images, function($image) use ($request) {
                return $image['path'] !== $request->image_path;
            });

            // Delete physical file
            if (Storage::disk('public')->exists($request->image_path)) {
                Storage::disk('public')->delete($request->image_path);
            }

            $inspectionItem->update(['images' => array_values($updatedImages)]);

            return response()->json([
                'status' => 'success',
                'message' => 'تم حذف الصورة بنجاح'
            ]);

        } catch (\Exception $e) {
            return response()->json([
                'status' => 'error',
                'message' => 'خطأ في حذف الصورة'
            ], 500);
        }
    }
}

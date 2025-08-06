<?php

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\InspectionController;
use App\Http\Controllers\DashboardController;
use App\Http\Controllers\StatisticsController;

/*
|--------------------------------------------------------------------------
| API Routes
|--------------------------------------------------------------------------
|
| Here is where you can register API routes for your application. These
| routes are loaded by the RouteServiceProvider and all of them will
| be assigned to the "api" middleware group. Make something great!
|
*/

// Health check
Route::get('/health', function () {
    return response()->json([
        'status' => 'ok',
        'timestamp' => now()->toISOString(),
        'version' => '1.0.0',
        'services' => [
            'database' => 'connected',
            'ai_service' => 'connected'
        ]
    ]);
});

// Authentication routes (if needed in future)
Route::prefix('auth')->group(function () {
    // Route::post('/login', [AuthController::class, 'login']);
    // Route::post('/logout', [AuthController::class, 'logout'])->middleware('auth:sanctum');
    // Route::get('/user', [AuthController::class, 'user'])->middleware('auth:sanctum');
});

// Main inspection routes
Route::prefix('inspections')->group(function () {
    // List inspections with filtering and pagination
    Route::get('/', [InspectionController::class, 'index']);
    
    // Create new inspection
    Route::post('/', [InspectionController::class, 'store']);
    
    // Get specific inspection details
    Route::get('/{inspection}', [InspectionController::class, 'show']);
    
    // Update inspection details
    Route::put('/{inspection}', [InspectionController::class, 'update']);
    
    // Delete inspection
    Route::delete('/{inspection}', [InspectionController::class, 'destroy']);
    
    // Upload images for specific inspection category
    Route::post('/{inspection}/upload-images', [InspectionController::class, 'uploadImages']);
    
    // Generate AI analysis report for specific category
    Route::post('/{inspection}/generate-report', [InspectionController::class, 'generateReport']);
    
    // Get AI analysis results for specific category
    Route::get('/{inspection}/ai-results/{category}', [InspectionController::class, 'getAIResults']);
    
    // Generate complete inspection report (PDF)
    Route::post('/{inspection}/generate-pdf', [InspectionController::class, 'generatePDF']);
    
    // Download inspection report
    Route::get('/{inspection}/download-report', [InspectionController::class, 'downloadReport']);
    
    // Get inspection statistics
    Route::get('/{inspection}/statistics', [InspectionController::class, 'getStatistics']);
    
    // Manual defect recording (engineer override)
    Route::post('/{inspection}/manual-defect', [InspectionController::class, 'recordManualDefect']);
    
    // Update defect status
    Route::put('/{inspection}/defects/{defect}', [InspectionController::class, 'updateDefect']);
});

// Inspection items (categories) routes
Route::prefix('inspection-items')->group(function () {
    // Get all items for an inspection
    Route::get('/inspection/{inspection}', [InspectionController::class, 'getInspectionItems']);
    
    // Update specific inspection item
    Route::put('/{item}', [InspectionController::class, 'updateInspectionItem']);
    
    // Get images for specific inspection item
    Route::get('/{item}/images', [InspectionController::class, 'getItemImages']);
    
    // Delete image from inspection item
    Route::delete('/{item}/images/{image}', [InspectionController::class, 'deleteImage']);
});

// Dashboard and analytics routes
Route::prefix('dashboard')->group(function () {
    // Engineer dashboard data
    Route::get('/engineer', [DashboardController::class, 'engineerDashboard']);
    
    // Client dashboard data
    Route::get('/client', [DashboardController::class, 'clientDashboard']);
    
    // Recent inspections
    Route::get('/recent-inspections', [DashboardController::class, 'recentInspections']);
    
    // System health and AI service status
    Route::get('/system-status', [DashboardController::class, 'systemStatus']);
});

// Statistics and analytics routes
Route::prefix('statistics')->group(function () {
    // Overall system statistics
    Route::get('/overview', [StatisticsController::class, 'overview']);
    
    // Defect trends and patterns
    Route::get('/defect-trends', [StatisticsController::class, 'defectTrends']);
    
    // Cost analysis
    Route::get('/cost-analysis', [StatisticsController::class, 'costAnalysis']);
    
    // Saudi Building Code compliance stats
    Route::get('/sbc-compliance', [StatisticsController::class, 'sbcCompliance']);
    
    // Engineer performance metrics
    Route::get('/engineer-performance', [StatisticsController::class, 'engineerPerformance']);
    
    // Monthly/yearly reports
    Route::get('/periodic-reports', [StatisticsController::class, 'periodicReports']);
});

// Defects management routes
Route::prefix('defects')->group(function () {
    // Get all defects with filtering
    Route::get('/', [InspectionController::class, 'getAllDefects']);
    
    // Get defect details
    Route::get('/{defect}', [InspectionController::class, 'getDefectDetails']);
    
    // Update defect resolution status
    Route::put('/{defect}/resolve', [InspectionController::class, 'resolveDefect']);
    
    // Add engineer notes to defect
    Route::post('/{defect}/notes', [InspectionController::class, 'addDefectNotes']);
    
    // Get defects by category
    Route::get('/category/{category}', [InspectionController::class, 'getDefectsByCategory']);
    
    // Get defects by severity
    Route::get('/severity/{severity}', [InspectionController::class, 'getDefectsBySeverity']);
});

// AI Service integration routes
Route::prefix('ai')->group(function () {
    // Test AI service connectivity
    Route::get('/health', [InspectionController::class, 'checkAIService']);
    
    // Trigger AI analysis manually
    Route::post('/analyze', [InspectionController::class, 'triggerAIAnalysis']);
    
    // Get AI model information
    Route::get('/model-info', [InspectionController::class, 'getAIModelInfo']);
    
    // Retrain or update AI model (admin only)
    Route::post('/retrain', [InspectionController::class, 'retrainAIModel']);
});

// File management routes
Route::prefix('files')->group(function () {
    // Upload inspection images
    Route::post('/upload', [InspectionController::class, 'uploadFile']);
    
    // Get image by ID
    Route::get('/image/{image}', [InspectionController::class, 'getImage']);
    
    // Download report file
    Route::get('/report/{inspection}', [InspectionController::class, 'downloadReportFile']);
    
    // Delete file
    Route::delete('/{file}', [InspectionController::class, 'deleteFile']);
});

// Saudi Building Code reference routes
Route::prefix('sbc')->group(function () {
    // Get SBC requirements for category
    Route::get('/requirements/{category}', [InspectionController::class, 'getSBCRequirements']);
    
    // Check SBC compliance
    Route::post('/check-compliance', [InspectionController::class, 'checkSBCCompliance']);
    
    // Get SBC violation details
    Route::get('/violations/{violation}', [InspectionController::class, 'getSBCViolationDetails']);
});

// Export and import routes
Route::prefix('export')->group(function () {
    // Export inspection data to Excel
    Route::get('/excel/{inspection}', [InspectionController::class, 'exportToExcel']);
    
    // Export inspection data to CSV
    Route::get('/csv/{inspection}', [InspectionController::class, 'exportToCSV']);
    
    // Export defects summary
    Route::get('/defects-summary/{inspection}', [InspectionController::class, 'exportDefectsSummary']);
    
    // Bulk export multiple inspections
    Route::post('/bulk', [InspectionController::class, 'bulkExport']);
});

// Import routes
Route::prefix('import')->group(function () {
    // Import inspection data from Excel
    Route::post('/excel', [InspectionController::class, 'importFromExcel']);
    
    // Import defects data
    Route::post('/defects', [InspectionController::class, 'importDefects']);
});

// Settings and configuration routes
Route::prefix('settings')->group(function () {
    // Get system settings
    Route::get('/', [InspectionController::class, 'getSettings']);
    
    // Update system settings
    Route::put('/', [InspectionController::class, 'updateSettings']);
    
    // Get inspection categories configuration
    Route::get('/categories', [InspectionController::class, 'getInspectionCategories']);
    
    // Update inspection categories
    Route::put('/categories', [InspectionController::class, 'updateInspectionCategories']);
});

// Notifications and alerts routes
Route::prefix('notifications')->group(function () {
    // Get notifications for current user
    Route::get('/', [InspectionController::class, 'getNotifications']);
    
    // Mark notification as read
    Route::put('/{notification}/read', [InspectionController::class, 'markNotificationRead']);
    
    // Get system alerts
    Route::get('/alerts', [InspectionController::class, 'getSystemAlerts']);
});

// WebSocket routes for real-time updates (if using Laravel WebSockets)
Route::prefix('websocket')->group(function () {
    // Trigger real-time updates
    Route::post('/trigger', [InspectionController::class, 'triggerWebSocketUpdate']);
});

// Development and testing routes (remove in production)
if (app()->environment('local')) {
    Route::prefix('dev')->group(function () {
        // Seed test data
        Route::post('/seed-test-data', [InspectionController::class, 'seedTestData']);
        
        // Clear all data
        Route::delete('/clear-data', [InspectionController::class, 'clearTestData']);
        
        // Generate fake AI results
        Route::post('/fake-ai-results', [InspectionController::class, 'generateFakeAIResults']);
        
        // Test email notifications
        Route::post('/test-email', [InspectionController::class, 'testEmailNotification']);
    });
}

// Fallback route for API documentation
Route::fallback(function () {
    return response()->json([
        'message' => 'API endpoint not found',
        'available_endpoints' => [
            'GET /api/health' => 'System health check',
            'GET /api/inspections' => 'List all inspections',
            'POST /api/inspections' => 'Create new inspection',
            'GET /api/inspections/{id}' => 'Get inspection details',
            'POST /api/inspections/{id}/upload-images' => 'Upload images for analysis',
            'POST /api/inspections/{id}/generate-report' => 'Generate AI analysis report',
            'GET /api/dashboard/engineer' => 'Engineer dashboard data',
            'GET /api/statistics/overview' => 'System statistics overview'
        ],
        'documentation' => 'Visit /api/docs for complete API documentation'
    ], 404);
});

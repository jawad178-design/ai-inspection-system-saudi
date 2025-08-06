<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::create('inspection_images', function (Blueprint $table) {
            $table->id();
            $table->foreignId('inspection_item_id')->constrained()->onDelete('cascade');
            
            // Image file information
            $table->string('original_filename');
            $table->string('stored_filename');
            $table->string('file_path');
            $table->string('mime_type');
            $table->integer('file_size'); // in bytes
            $table->integer('width')->nullable();
            $table->integer('height')->nullable();
            
            // Image metadata
            $table->json('exif_data')->nullable();
            $table->timestamp('taken_at')->nullable(); // from EXIF data
            $table->string('camera_model')->nullable();
            $table->decimal('gps_latitude', 10, 8)->nullable();
            $table->decimal('gps_longitude', 11, 8)->nullable();
            
            // AI Analysis results for this specific image
            $table->json('ai_analysis_results')->nullable();
            $table->json('detected_objects')->nullable();
            $table->json('detected_defects')->nullable();
            $table->decimal('quality_score', 5, 4)->nullable(); // Image quality assessment
            $table->decimal('analysis_confidence', 5, 4)->nullable();
            
            // Processing status
            $table->enum('processing_status', ['pending', 'processing', 'completed', 'failed'])->default('pending');
            $table->text('processing_error')->nullable();
            $table->integer('processing_time_ms')->nullable();
            $table->timestamp('processed_at')->nullable();
            
            // Annotations and manual review
            $table->json('manual_annotations')->nullable(); // Engineer's manual annotations
            $table->boolean('reviewed_by_engineer')->default(false);
            $table->text('engineer_notes')->nullable();
            $table->timestamp('reviewed_at')->nullable();
            
            $table->timestamps();
            
            // Indexes
            $table->index(['inspection_item_id', 'processing_status']);
            $table->index('processing_status');
            $table->index('processed_at');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('inspection_images');
    }
};

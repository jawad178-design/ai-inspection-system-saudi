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
        Schema::create('inspection_items', function (Blueprint $table) {
            $table->id();
            $table->foreignId('inspection_id')->constrained()->onDelete('cascade');
            
            // Category information
            $table->string('category_id'); // general_site, electrical, plumbing, etc.
            $table->string('category_name_ar');
            $table->string('category_name_en');
            $table->text('category_description')->nullable();
            
            // Status and progress
            $table->enum('status', ['pending', 'in_progress', 'completed', 'skipped', 'error'])->default('pending');
            $table->integer('images_count')->default(0);
            $table->timestamp('completed_at')->nullable();
            
            // AI Analysis results
            $table->json('ai_analysis_results')->nullable();
            $table->integer('defects_count')->default(0);
            $table->decimal('estimated_repair_cost', 10, 2)->default(0);
            $table->decimal('confidence_score', 5, 4)->nullable();
            
            // Processing information
            $table->integer('processing_time_seconds')->nullable();
            $table->string('ai_model_version')->nullable();
            $table->timestamp('ai_analysis_completed_at')->nullable();
            
            // Saudi Building Code compliance
            $table->json('sbc_violations')->nullable();
            $table->integer('sbc_violations_count')->default(0);
            $table->enum('sbc_compliance_level', ['compliant', 'minor_violations', 'major_violations', 'critical_violations'])->nullable();
            
            $table->timestamps();
            
            // Indexes
            $table->index(['inspection_id', 'category_id']);
            $table->index(['status', 'completed_at']);
            $table->index('category_id');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('inspection_items');
    }
};

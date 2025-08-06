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
        Schema::create('inspections', function (Blueprint $table) {
            $table->id();
            $table->string('inspection_id')->unique(); // RS-2025-001 format
            $table->string('project_name');
            $table->string('engineer_name');
            $table->date('inspection_date');
            $table->string('location')->nullable();
            $table->text('description')->nullable();
            
            // Project details
            $table->string('client_name')->nullable();
            $table->string('contractor_name')->nullable();
            $table->string('project_type')->nullable();
            $table->decimal('project_area', 10, 2)->nullable();
            
            // Inspection status
            $table->enum('status', ['draft', 'in_progress', 'completed', 'reviewed', 'approved'])->default('draft');
            $table->integer('completion_percentage')->default(0);
            
            // AI Analysis summary
            $table->integer('total_defects_found')->default(0);
            $table->decimal('total_estimated_cost', 12, 2)->default(0);
            $table->decimal('overall_confidence_score', 5, 4)->nullable(); // 0.0000 to 1.0000
            $table->json('ai_analysis_summary')->nullable();
            
            // Report generation
            $table->boolean('report_generated')->default(false);
            $table->string('report_file_path')->nullable();
            $table->timestamp('report_generated_at')->nullable();
            
            // Saudi Building Code compliance
            $table->json('sbc_compliance_summary')->nullable();
            $table->integer('sbc_violations_count')->default(0);
            
            // Timestamps
            $table->timestamps();
            $table->softDeletes();
            
            // Indexes
            $table->index(['status', 'inspection_date']);
            $table->index(['engineer_name', 'created_at']);
            $table->index('inspection_date');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('inspections');
    }
};

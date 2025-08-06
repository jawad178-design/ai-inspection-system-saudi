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
        Schema::create('detected_defects', function (Blueprint $table) {
            $table->id();
            $table->foreignId('inspection_item_id')->constrained()->onDelete('cascade');
            $table->foreignId('inspection_image_id')->nullable()->constrained()->onDelete('set null');
            
            // Defect identification
            $table->string('defect_id'); // From DefectDatabase
            $table->string('defect_name_ar');
            $table->string('defect_name_en');
            $table->string('defect_category');
            $table->text('defect_description')->nullable();
            
            // Severity and classification
            $table->enum('severity', ['acceptable', 'minor', 'moderate', 'major', 'critical'])->default('minor');
            $table->decimal('confidence_score', 5, 4); // AI confidence 0.0000 to 1.0000
            $table->string('detection_method')->default('ai'); // 'ai', 'manual', 'hybrid'
            
            // Location and dimensions
            $table->json('bounding_box')->nullable(); // x, y, width, height coordinates
            $table->decimal('defect_area_cm2', 10, 2)->nullable();
            $table->text('location_description')->nullable();
            
            // Cost estimation
            $table->decimal('estimated_cost', 10, 2);
            $table->string('cost_currency', 3)->default('SAR');
            $table->integer('estimated_repair_time_hours')->nullable();
            $table->text('repair_method')->nullable();
            
            // Saudi Building Code compliance
            $table->string('sbc_reference')->nullable(); // SBC section reference
            $table->text('sbc_violation_description')->nullable();
            $table->enum('sbc_compliance_impact', ['none', 'minor', 'major', 'critical'])->default('none');
            
            // Risk assessment
            $table->enum('safety_risk', ['low', 'medium', 'high', 'critical'])->default('low');
            $table->enum('structural_risk', ['low', 'medium', 'high', 'critical'])->default('low');
            $table->enum('financial_risk', ['low', 'medium', 'high', 'critical'])->default('low');
            
            // Recommendations
            $table->text('immediate_action_required')->nullable();
            $table->text('recommended_solution')->nullable();
            $table->text('prevention_measures')->nullable();
            $table->integer('priority_order')->default(1); // 1 = highest priority
            
            // Review and validation
            $table->boolean('reviewed_by_engineer')->default(false);
            $table->boolean('engineer_confirmed')->nullable(); // true, false, or null (pending)
            $table->text('engineer_notes')->nullable();
            $table->timestamp('reviewed_at')->nullable();
            
            // Resolution tracking
            $table->enum('resolution_status', ['pending', 'in_progress', 'resolved', 'not_applicable'])->default('pending');
            $table->text('resolution_notes')->nullable();
            $table->timestamp('resolved_at')->nullable();
            
            $table->timestamps();
            
            // Indexes
            $table->index(['inspection_item_id', 'severity']);
            $table->index(['defect_category', 'severity']);
            $table->index(['sbc_compliance_impact', 'safety_risk']);
            $table->index('resolution_status');
            $table->index('priority_order');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('detected_defects');
    }
};

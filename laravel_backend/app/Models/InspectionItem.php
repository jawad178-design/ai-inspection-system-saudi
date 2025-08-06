<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

class InspectionItem extends Model
{
    use HasFactory;

    protected $fillable = [
        'inspection_id',
        'category',
        'images',
        'ai_analysis',
        'report_generated',
        'analysis_completed_at',
        'notes',
        'status'
    ];

    protected $casts = [
        'images' => 'array',
        'ai_analysis' => 'array',
        'report_generated' => 'boolean',
        'analysis_completed_at' => 'datetime'
    ];

    /**
     * Get the inspection that owns this item
     */
    public function inspection(): BelongsTo
    {
        return $this->belongsTo(Inspection::class);
    }

    /**
     * Get all reports for this inspection item
     */
    public function reports(): HasMany
    {
        return $this->hasMany(Report::class);
    }

    /**
     * Get the number of images uploaded
     */
    public function getImageCountAttribute(): int
    {
        return count($this->images ?? []);
    }

    /**
     * Get the number of defects detected
     */
    public function getDefectCountAttribute(): int
    {
        if (!$this->ai_analysis || !isset($this->ai_analysis['detected_defects'])) {
            return 0;
        }
        return count($this->ai_analysis['detected_defects']);
    }

    /**
     * Get total estimated cost for repairs
     */
    public function getTotalEstimatedCostAttribute(): float
    {
        if (!$this->ai_analysis || !isset($this->ai_analysis['detected_defects'])) {
            return 0.0;
        }

        $totalCost = 0;
        foreach ($this->ai_analysis['detected_defects'] as $defect) {
            $totalCost += $defect['estimated_cost'] ?? 0;
        }

        return $totalCost;
    }

    /**
     * Get critical defects only
     */
    public function getCriticalDefectsAttribute(): array
    {
        if (!$this->ai_analysis || !isset($this->ai_analysis['detected_defects'])) {
            return [];
        }

        return array_filter($this->ai_analysis['detected_defects'], function($defect) {
            return ($defect['severity'] ?? 'medium') === 'critical';
        });
    }

    /**
     * Check if analysis is completed
     */
    public function getIsAnalyzedAttribute(): bool
    {
        return $this->report_generated && !empty($this->ai_analysis);
    }

    /**
     * Get analysis summary
     */
    public function getAnalysisSummary(): array
    {
        if (!$this->ai_analysis) {
            return [
                'status' => 'pending',
                'defects_found' => 0,
                'critical_issues' => 0,
                'estimated_cost' => 0,
                'confidence_score' => 0
            ];
        }

        $defects = $this->ai_analysis['detected_defects'] ?? [];
        $criticalCount = count(array_filter($defects, function($defect) {
            return ($defect['severity'] ?? 'medium') === 'critical';
        }));

        return [
            'status' => 'completed',
            'defects_found' => count($defects),
            'critical_issues' => $criticalCount,
            'estimated_cost' => $this->total_estimated_cost,
            'confidence_score' => $this->ai_analysis['confidence_score'] ?? 0,
            'analysis_date' => $this->analysis_completed_at?->format('Y-m-d H:i:s')
        ];
    }

    /**
     * Scope for items with reports generated
     */
    public function scopeWithReports($query)
    {
        return $query->where('report_generated', true);
    }

    /**
     * Scope for specific category
     */
    public function scopeByCategory($query, $category)
    {
        return $query->where('category', $category);
    }

    /**
     * Scope for items with critical defects
     */
    public function scopeWithCriticalDefects($query)
    {
        return $query->whereJsonLength('ai_analysis->detected_defects', '>', 0)
                    ->whereJsonContains('ai_analysis->detected_defects', [['severity' => 'critical']]);
    }
}

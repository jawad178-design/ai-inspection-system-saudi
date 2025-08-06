<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Inspection extends Model
{
    use HasFactory;

    protected $fillable = [
        'client_id',
        'engineer_id',
        'project_name',
        'project_location',
        'inspection_date',
        'status',
        'report_id',
        'overall_score',
        'total_items',
        'completed_items',
        'metadata',
        'submitted_at',
        'completed_at'
    ];

    protected $casts = [
        'inspection_date' => 'date',
        'metadata' => 'array',
        'submitted_at' => 'datetime',
        'completed_at' => 'datetime',
        'overall_score' => 'decimal:2'
    ];

    /**
     * Get the client that owns the inspection
     */
    public function client(): BelongsTo
    {
        return $this->belongsTo(Client::class);
    }

    /**
     * Get the engineer that performs the inspection
     */
    public function engineer(): BelongsTo
    {
        return $this->belongsTo(User::class, 'engineer_id');
    }

    /**
     * Get all inspection items for this inspection
     */
    public function items(): HasMany
    {
        return $this->hasMany(InspectionItem::class);
    }

    /**
     * Calculate overall progress percentage
     */
    public function getProgressPercentageAttribute(): int
    {
        if ($this->total_items == 0) return 0;
        return round(($this->completed_items / $this->total_items) * 100);
    }

    /**
     * Check if inspection is completed
     */
    public function getIsCompletedAttribute(): bool
    {
        return $this->status === 'completed' || $this->status === 'submitted';
    }

    /**
     * Get inspection statistics
     */
    public function getStatistics(): array
    {
        $items = $this->items()->with('reports')->get();
        
        $stats = [
            'total_items' => $items->count(),
            'completed_items' => $items->where('report_generated', true)->count(),
            'total_defects' => 0,
            'critical_defects' => 0,
            'medium_defects' => 0,
            'acceptable_defects' => 0,
            'total_estimated_cost' => 0,
            'categories' => []
        ];

        foreach ($items as $item) {
            if ($item->ai_analysis && isset($item->ai_analysis['detected_defects'])) {
                $defects = $item->ai_analysis['detected_defects'];
                $stats['total_defects'] += count($defects);
                
                foreach ($defects as $defect) {
                    switch ($defect['severity'] ?? 'medium') {
                        case 'critical':
                            $stats['critical_defects']++;
                            break;
                        case 'medium':
                            $stats['medium_defects']++;
                            break;
                        case 'acceptable':
                            $stats['acceptable_defects']++;
                            break;
                    }
                    
                    $stats['total_estimated_cost'] += $defect['estimated_cost'] ?? 0;
                }
            }
            
            // Category statistics
            if (!isset($stats['categories'][$item->category])) {
                $stats['categories'][$item->category] = [
                    'name' => $item->category,
                    'items' => 0,
                    'completed' => 0,
                    'defects' => 0,
                    'cost' => 0
                ];
            }
            
            $stats['categories'][$item->category]['items']++;
            if ($item->report_generated) {
                $stats['categories'][$item->category]['completed']++;
            }
        }

        return $stats;
    }

    /**
     * Scope for filtering by status
     */
    public function scopeByStatus($query, $status)
    {
        return $query->where('status', $status);
    }

    /**
     * Scope for filtering by engineer
     */
    public function scopeByEngineer($query, $engineerId)
    {
        return $query->where('engineer_id', $engineerId);
    }

    /**
     * Scope for filtering by date range
     */
    public function scopeByDateRange($query, $startDate, $endDate)
    {
        return $query->whereBetween('inspection_date', [$startDate, $endDate]);
    }
}

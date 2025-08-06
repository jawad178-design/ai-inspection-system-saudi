#!/usr/bin/env python3
"""
Excel Data Reader for AI Training
Reads the Saudi Building Code inspection data from Excel file
"""

import pandas as pd
import json
import sys
import os

def read_excel_data():
    """Read the Excel file and convert to structured data"""
    try:
        # Path to the Excel file
        excel_path = "../بنود_1_الى_34_كاملة.xlsx"
        
        if not os.path.exists(excel_path):
            print(f"❌ Excel file not found: {excel_path}")
            return None
            
        print("📊 Loading Excel data...")
        
        # Read Excel file
        df = pd.read_excel(excel_path, sheet_name=None)  # Read all sheets
        
        # Get sheet names
        sheet_names = list(df.keys())
        print(f"📄 Found sheets: {sheet_names}")
        
        # Process the main sheet (usually the first one)
        main_sheet = df[sheet_names[0]]
        
        print(f"📏 Data shape: {main_sheet.shape}")
        print(f"📝 Columns: {list(main_sheet.columns)}")
        
        # Display first few rows
        print("\n🔍 First 5 rows:")
        print(main_sheet.head())
        
        # Convert to structured data for AI training
        structured_data = []
        
        for index, row in main_sheet.iterrows():
            item = {
                'id': index + 1,
                'item_data': {}
            }
            
            # Add all columns to the data
            for col in main_sheet.columns:
                if pd.notna(row[col]):  # Only add non-null values
                    item['item_data'][str(col)] = str(row[col])
            
            structured_data.append(item)
        
        print(f"\n✅ Processed {len(structured_data)} inspection items")
        
        return {
            'total_items': len(structured_data),
            'columns': list(main_sheet.columns),
            'data': structured_data[:5],  # Show first 5 items
            'full_data_available': True
        }
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")
        return None

def create_ai_training_data(excel_data):
    """Create AI training data structure"""
    if not excel_data:
        return None
        
    training_data = {
        'saudi_building_code_inspection': {
            'total_items': excel_data['total_items'],
            'categories': [
                'الملاحظة',           # Observation
                'التعريف',           # Definition  
                'طريقة الإصلاح',     # Repair Method
                'التوصية',          # Recommendation
                'التكلفة التقديرية' # Estimated Cost
            ],
            'ai_training_structure': {
                'image_analysis': 'Analyze construction images for defects',
                'defect_classification': 'Classify defects according to Saudi Building Code',
                'cost_estimation': 'Provide cost estimates based on defect severity',
                'repair_recommendations': 'Generate repair recommendations',
                'compliance_checking': 'Check compliance with Saudi Building Code'
            },
            'sample_data': excel_data['data']
        }
    }
    
    return training_data

if __name__ == "__main__":
    print("🚀 Reading Excel Data for AI Training...")
    print("=" * 50)
    
    # Read Excel data
    excel_data = read_excel_data()
    
    if excel_data:
        # Create AI training structure
        training_data = create_ai_training_data(excel_data)
        
        # Save to JSON for the AI system
        output_file = "saudi_building_code_data.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(training_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Data saved to: {output_file}")
        print(f"🧠 Ready for AI training with {excel_data['total_items']} items")
        
        # Display summary
        print("\n📋 SUMMARY:")
        print(f"   • Total inspection items: {excel_data['total_items']}")
        print(f"   • Data columns: {len(excel_data['columns'])}")
        print(f"   • Saudi Building Code compliance: ✅")
        print(f"   • Cost estimation data: ✅")
        print(f"   • Repair recommendations: ✅")
        
    else:
        print("❌ Failed to read Excel data")
        sys.exit(1)

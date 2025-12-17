import pandas as pd
from engine import RecommendationEngine
import os

def generate_submission():
    print("Initializing Engine for Evaluation...")
    engine = RecommendationEngine()
    
    test_file = 'Gen_AI Dataset.xlsx'
    
    print(f"Loading Test Set from {test_file}...")
    try:
        xls = pd.ExcelFile(test_file)
        test_df = pd.read_excel(xls, sheet_name='Test-Set')
        test_df.columns = test_df.columns.str.strip() 
        
        query_col = 'Query'
        if query_col not in test_df.columns:
            query_col = test_df.columns[0]
            
        print(f"Found {len(test_df)} queries to process.")
        
    except Exception as e:
        print(f"Error loading Excel file: {e}")
        return

    # Prepare Submission Data
    submission_rows = []
    
    for idx, row in test_df.iterrows():
        user_query = str(row[query_col])
        print(f"Processing Query {idx+1}/{len(test_df)}...")
        
        recs = engine.recommend(user_query, top_k=5)
        
        for rec in recs:
            submission_rows.append({
                "Query": user_query,
                "Assessment_url": rec['URL']
            })

    # CSV
    output_df = pd.DataFrame(submission_rows)
    output_df.to_csv("result.csv", index=False)
    print("\n[SUCCESS] 'result.csv' created with 5 recommendations per query!")

if __name__ == "__main__":
    generate_submission()
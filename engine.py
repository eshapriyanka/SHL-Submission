import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class RecommendationEngine:
    def __init__(self, data_path="scraped_shl_products.csv"):
        print("Loading Embedding Model (all-MiniLM-L6-v2)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        print(f"Loading Knowledge Base from {data_path}...")
        try:
            self.db = pd.read_csv(data_path)
            
            self.db.drop_duplicates(subset=['URL'], inplace=True)
            self.db['full_text'] = self.db['full_text'].fillna('')
            self.db = self.db.reset_index(drop=True)
            
            print(f"Generating Vector Embeddings for {len(self.db)} unique items...")
            self.embeddings = self.model.encode(self.db['full_text'].tolist(), show_progress_bar=True)
            print("Engine Ready.")
            
        except FileNotFoundError:
            print("ERROR: scraped_shl_products.csv not found. Run scraper.py first!")
            self.db = pd.DataFrame()

    def recommend(self, query, top_k=5):
        """
        Returns top_k recommendations, balancing Technical (K) and Personality (P).
        """
        if self.db.empty:
            return []
            
        query_vec = self.model.encode([query])
        similarities = cosine_similarity(query_vec, self.embeddings)
        top_indices = np.argsort(similarities[0])[::-1][:50]        
        candidates = self.db.iloc[top_indices].copy()
        candidates['Score'] = similarities[0][top_indices]
        final_results = []
        seen_urls = set()
        k_candidates = candidates[candidates['Test Type'] == 'K']
        p_candidates = candidates[candidates['Test Type'] == 'P']
        
        # Attempt to take Top 3 K and Top 2 P (to mix skills/personality)
        best_k = k_candidates.head(3).to_dict('records')
        best_p = p_candidates.head(2).to_dict('records')
        
        # Add them to list if unique
        for item in best_k + best_p:
            if item['URL'] not in seen_urls:
                final_results.append(item)
                seen_urls.add(item['URL'])
        
        # Fill the remaining slots with the absolute highest scorers available
        remaining_slots = top_k - len(final_results)
        
        if remaining_slots > 0:
            for _, row in candidates.iterrows():
                if remaining_slots <= 0:
                    break
                if row['URL'] not in seen_urls:
                    final_results.append(row.to_dict())
                    seen_urls.add(row['URL'])
                    remaining_slots -= 1
        
        # Sort final list by score
        final_results.sort(key=lambda x: x['Score'], reverse=True)
        
        return final_results
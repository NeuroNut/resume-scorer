from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class ResumeScorer:
    def __init__(self):
        # Load the model once when the server starts
        print("Loading Sentence Transformer Model...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Model Loaded.")

    def rank_resumes(self, job_description_text, resumes):
        """
        job_description_text: str
        resumes: list of dicts [{'id':..., 'text':...}]
        """
        if not resumes:
            return []

        # 1. Encode Job Description
        jd_embedding = self.model.encode([job_description_text])

        # 2. Encode Resumes
        resume_texts = [r['text'] for r in resumes]
        resume_embeddings = self.model.encode(resume_texts)

        # 3. Calculate Cosine Similarity
        # similarity_matrix shape: (1, num_resumes)
        similarities = cosine_similarity(jd_embedding, resume_embeddings)[0]

        # 4. Rank and Format Results
        ranked_results = []
        for idx, score in enumerate(similarities):
            ranked_results.append({
                'rank': 0, # placeholder
                'id': resumes[idx]['id'],
                'score': round(float(score), 4),
                'raw_data': resumes[idx].get('raw_data', {})
            })

        # Sort by score descending
        ranked_results.sort(key=lambda x: x['score'], reverse=True)
        
        # Assign rank numbers
        for i, res in enumerate(ranked_results):
            res['rank'] = i + 1

        return ranked_results

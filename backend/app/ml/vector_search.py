import json
import os
from typing import List, Dict, Any, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .preprocessor import preprocess_text

DATASET_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "datasets")
KB_PATH = os.path.join(DATASET_DIR, "knowledge_base.json")
if not os.path.exists(KB_PATH):
    KB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "knowledge_base.json")

class TFIDFVectorSearch:
    def __init__(self, kb_path: str = KB_PATH):
        self.kb_path = kb_path
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True
        )
        self.documents: List[Dict[str, Any]] = []
        self.doc_vectors = None
        self.is_indexed = False
        self.load_and_index_kb()

    def load_and_index_kb(self):
        """Load default knowledge base and fit TF-IDF vectorizer."""
        if not os.path.exists(self.kb_path):
            return

        with open(self.kb_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        if self.documents:
            corpus = [
                preprocess_text(f"{doc.get('topic', '')} {' '.join(doc.get('keywords', []))} {doc.get('content', '')}")
                for doc in self.documents
            ]
            self.doc_vectors = self.vectorizer.fit_transform(corpus)
            self.is_indexed = True

    def add_document(self, topic: str, content: str, keywords: Optional[List[str]] = None):
        """Dynamically add and re-index a document chunk in TF-IDF index."""
        if not content or not content.strip():
            return
        self.documents.append({
            "topic": topic,
            "keywords": keywords or [],
            "content": content.strip()
        })
        corpus = [
            preprocess_text(f"{doc.get('topic', '')} {' '.join(doc.get('keywords', []))} {doc.get('content', '')}")
            for doc in self.documents
        ]
        self.doc_vectors = self.vectorizer.fit_transform(corpus)
        self.is_indexed = True

    def search(self, query: str, top_k: int = 2, threshold: float = 0.15) -> List[Dict[str, Any]]:
        """
        Compute Cosine Similarity between user query vector and knowledge base document vectors.
        Formula: Cosine_Sim(q, d) = (q · d) / (||q|| * ||d||)
        """
        if not self.is_indexed or not query.strip():
            return []

        clean_query = preprocess_text(query)
        if not clean_query:
            return []

        query_vec = self.vectorizer.transform([clean_query])
        similarities = cosine_similarity(query_vec, self.doc_vectors)[0]

        top_indices = similarities.argsort()[::-1][:top_k]
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score >= threshold:
                doc = self.documents[idx]
                results.append({
                    "topic": doc.get("topic", "General"),
                    "content": doc.get("content", ""),
                    "score": round(score, 4)
                })

        return results

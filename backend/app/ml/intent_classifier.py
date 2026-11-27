import os
import joblib
import numpy as np
from typing import Dict, Any, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from .preprocessor import preprocess_text

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(MODEL_DIR, "intent_model.joblib")

class IntentClassifier:
    def __init__(self, model_path: str = MODEL_FILE):
        self.model_path = model_path
        self.pipeline: Pipeline = None
        self.classes: List[str] = []
        self.is_trained = False
        self.load_if_exists()

    def build_pipeline(self) -> Pipeline:
        """Construct TF-IDF + Logistic Regression Machine Learning Pipeline."""
        return Pipeline([
            ('tfidf', TfidfVectorizer(
                ngram_range=(1, 2),
                sublinear_tf=True,
                token_pattern=r'(?u)\b\w+\b'
            )),
            ('clf', LogisticRegression(
                C=2.0,
                max_iter=1000,
                random_state=42
            ))
        ])

    def train(self, texts: List[str], labels: List[str]) -> Dict[str, Any]:
        """Train pipeline on labeled dataset patterns."""
        clean_texts = [preprocess_text(t) for t in texts]
        self.pipeline = self.build_pipeline()
        self.pipeline.fit(clean_texts, labels)
        self.classes = list(self.pipeline.named_steps['clf'].classes_)
        self.is_trained = True

        # Save model artifact
        self.save()

        # Training score
        train_acc = float(self.pipeline.score(clean_texts, labels))
        return {
            "status": "success",
            "samples": len(texts),
            "num_classes": len(self.classes),
            "training_accuracy": round(train_acc, 4),
            "classes": self.classes
        }

    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict intent tag and return confidence score + ranking.
        Falls back to 'clarification_needed' if confidence is under threshold.
        """
        if not self.is_trained or not self.pipeline:
            self.load_if_exists()

        if not self.is_trained or not self.pipeline:
            return {
                "tag": "clarification_needed",
                "confidence": 0.0,
                "top_matches": []
            }

        cleaned = preprocess_text(text)
        if not cleaned:
            return {
                "tag": "clarification_needed",
                "confidence": 0.0,
                "top_matches": []
            }

        # Predict probabilities
        probabilities = self.pipeline.predict_proba([cleaned])[0]
        max_idx = int(np.argmax(probabilities))
        confidence = float(probabilities[max_idx])
        predicted_tag = str(self.classes[max_idx])

        # Top 3 intents for explainability
        top_indices = np.argsort(probabilities)[::-1][:3]
        top_matches = [
            {"tag": str(self.classes[idx]), "confidence": round(float(probabilities[idx]), 4)}
            for idx in top_indices
        ]

        # Low confidence fallback threshold
        if confidence < 0.22:
            return {
                "tag": "clarification_needed",
                "confidence": round(confidence, 4),
                "original_prediction": predicted_tag,
                "top_matches": top_matches
            }

        return {
            "tag": predicted_tag,
            "confidence": round(confidence, 4),
            "top_matches": top_matches
        }

    def save(self):
        """Persist the trained ML pipeline to disk."""
        data = {
            "pipeline": self.pipeline,
            "classes": self.classes
        }
        joblib.dump(data, self.model_path)

    def load_if_exists(self) -> bool:
        """Load trained pipeline from disk if available."""
        if os.path.exists(self.model_path):
            try:
                data = joblib.load(self.model_path)
                self.pipeline = data["pipeline"]
                self.classes = data["classes"]
                self.is_trained = True
                return True
            except Exception as e:
                print(f"[IntentClassifier] Failed to load cached model: {e}")
                self.is_trained = False
        return False

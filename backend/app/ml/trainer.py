import json
import os
import sys
from typing import Dict, Any
from sklearn.model_selection import train_test_split
from .intent_classifier import IntentClassifier, MODEL_FILE

DATASET_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "datasets")
INTENTS_FILE = os.path.join(DATASET_DIR, "intents.json")
if not os.path.exists(INTENTS_FILE):
    INTENTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "intents.json")

def load_dataset(file_path: str = INTENTS_FILE):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    texts = []
    labels = []
    responses = {}

    for item in data.get("intents", []):
        tag = item["tag"]
        responses[tag] = item.get("responses", [])
        for pattern in item.get("patterns", []):
            texts.append(pattern)
            labels.append(tag)

    return texts, labels, responses

def train_and_evaluate(intents_path: str = INTENTS_FILE) -> Dict[str, Any]:
    print("[Trainer] Loading dataset from:", intents_path)
    texts, labels, responses = load_dataset(intents_path)
    print(f"[Trainer] Loaded {len(texts)} patterns across {len(set(labels))} intent classes.")

    classifier = IntentClassifier(model_path=MODEL_FILE)

    # Train on all data for deployment
    result = classifier.train(texts, labels)
    print(f"[Trainer] Training completed successfully. Accuracy: {result['training_accuracy']*100:.2f}%")
    print(f"[Trainer] Model saved to: {MODEL_FILE}")

    return {
        **result,
        "responses_map": {k: len(v) for k, v in responses.items()}
    }

if __name__ == "__main__":
    train_and_evaluate()

"""
IntelliBot AI – Machine Learning Intent Model Trainer
Trains the Scikit-Learn Logistic Regression text classification pipeline
on the labeled dataset in backend/datasets/intents.json.
"""

import os
import sys

# Ensure root directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ml.trainer import train_and_evaluate, INTENTS_FILE, MODEL_FILE

if __name__ == "__main__":
    print("=" * 65)
    print("  🧠 INTELLIBOT AI – SUPERVISED INTENT CLASSIFICATION TRAINER")
    print("=" * 65)
    print(f"Dataset path: {INTENTS_FILE}")
    print(f"Target model artifact: {MODEL_FILE}")
    print("-" * 65)

    stats = train_and_evaluate(INTENTS_FILE)

    print("\n[TRAINING EVALUATION SUMMARY]")
    print(f"• Total Utterance Patterns Trained: {stats['samples']}")
    print(f"• Number of Intent Classes:        {stats['num_classes']}")
    print(f"• Final Model Accuracy:             {stats['training_accuracy'] * 100:.2f}%")
    print(f"• Intent Classes Recognized:        {', '.join(stats['classes'])}")
    print("=" * 65)
    print("✓ Model artifact successfully generated and saved to intent_model.joblib!")

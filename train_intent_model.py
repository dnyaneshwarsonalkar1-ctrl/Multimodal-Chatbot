"""
IntelliBot AI – Supervised Intent Classification Model Training Script
Use this script during your mini-project presentation or viva to train
and evaluate the Machine Learning pipeline on the labeled dataset.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app.ml.trainer import train_and_evaluate, INTENTS_FILE, MODEL_FILE

if __name__ == "__main__":
    print("=" * 65)
    print("  🧠 INTELLIBOT AI – MACHINE LEARNING INTENT MODEL TRAINER")
    print("=" * 65)
    print(f"Dataset path: {INTENTS_FILE}")
    print(f"Target model artifact: {MODEL_FILE}")
    print("-" * 65)

    stats = train_and_evaluate(INTENTS_FILE)

    print("\n[TRAINING SUMMARY RESULTS]")
    print(f"• Total Patterns Trained: {stats['samples']}")
    print(f"• Number of Intent Classes: {stats['num_classes']}")
    print(f"• Final Accuracy Score: {stats['training_accuracy'] * 100:.2f}%")
    print(f"• Classes Recognized: {', '.join(stats['classes'])}")
    print("=" * 65)
    print("✓ Model artifact successfully generated and ready for real-time inference!")

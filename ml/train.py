import sys
import os

# Add parent directory to path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ml.classifier import IntentClassifier
from config import logger

if __name__ == "__main__":
    classifier = IntentClassifier()
    try:
        results = classifier.train()
        logger.info("=== Training Complete ===")
        logger.info(f"Accuracy:  {results['accuracy']:.2f}")
        logger.info(f"Train set: {results['train_size']}")
        logger.info(f"Test set:  {results['test_size']}")
    except Exception as e:
        logger.error(f"Training failed: {e}")
        sys.exit(1)

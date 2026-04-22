import os
import json
import joblib
from typing import Tuple, Dict, Any, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

from config import INTENT_MODEL_PATH, TRAINING_DATA_PATH, logger
from ml.preprocessor import preprocess_text

class IntentClassifier:
    def __init__(self):
        self.model = None
        
    def load(self) -> bool:
        """Loads a trained model if it exists."""
        if os.path.exists(INTENT_MODEL_PATH):
            try:
                self.model = joblib.load(INTENT_MODEL_PATH)
                logger.debug("Successfully loaded intent classifier model.")
                return True
            except Exception as e:
                logger.error(f"Failed to load intent model: {e}")
        return False

    def train(self, data_path: str = str(TRAINING_DATA_PATH)) -> Dict[str, Any]:
        """Trains the ML pipeline and saves the model."""
        logger.info(f"Training IntentClassifier using data at {data_path}...")
        
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Training data not found at {data_path}")
            
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        texts = [item["text"] for item in data]
        labels = [item["intent"] for item in data]
        
        # Preprocess texts
        texts = [preprocess_text(t) for t in texts]
        
        X_train, X_test, y_train, y_test = train_test_split(
            texts, labels, test_size=0.2, random_state=42, stratify=labels if len(data) > 20 else None
        )
        
        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
            ("clf", LogisticRegression(random_state=42, class_weight='balanced'))
        ])
        
        pipeline.fit(X_train, y_train)
        
        # Evaluate
        accuracy = pipeline.score(X_test, y_test)
        report = classification_report(y_test, pipeline.predict(X_test), output_dict=True, zero_division=0)
        
        self.model = pipeline
        self.save()
        
        return {
            "accuracy": accuracy,
            "train_size": len(X_train),
            "test_size": len(X_test),
            "report": report
        }
        
    def save(self):
        """Saves the trained model to disk."""
        if self.model:
            os.makedirs(os.path.dirname(INTENT_MODEL_PATH), exist_ok=True)
            joblib.dump(self.model, INTENT_MODEL_PATH)
            logger.info(f"Model saved to {INTENT_MODEL_PATH}")

    def predict(self, text: str) -> Tuple[str, float]:
        """
        Predicts the intent of the input text.
        Returns: Tuple[intent: str, confidence: float]
        """
        if not self.model:
            # Fallback if model not loaded/trained
            logger.warning("Predict called but model not loaded. Attempting load...")
            if not self.load():
                logger.error("No model available. Returning fallback.")
                return "fallback", 0.0
                
        clean_text = preprocess_text(text)
        if not clean_text:
            return "fallback", 1.0
            
        # Get probabilities for all classes
        probs = self.model.predict_proba([clean_text])[0]
        max_prob_idx = probs.argmax()
        
        intent = self.model.classes_[max_prob_idx]
        confidence = float(probs[max_prob_idx])
        
        return intent, confidence

# Singleton pattern for the app
classifier_instance = IntentClassifier()

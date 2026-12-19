"""
Centralized ML model loading with caching for performance.
"""

import os
import pickle
import joblib
from typing import Optional, Tuple
from config.settings import config


class ModelLoader:
    """Singleton-like model loader with caching."""

    _classifier = None
    _vectorizer = None
    _claim_model = None
    _claim_vectorizer = None

    @classmethod
    def load_classifier(cls):
        """Load the main news classifier."""
        if cls._classifier is None:
            try:
                path = config.CLASSIFIER_MODEL
                if os.path.exists(path):
                    with open(path, 'rb') as f:
                        cls._classifier = pickle.load(f)
            except Exception as e:
                print(f"Failed to load classifier: {e}")
        return cls._classifier

    @classmethod
    def load_vectorizer(cls):
        """Load the TF-IDF vectorizer."""
        if cls._vectorizer is None:
            try:
                path = config.TFIDF_VECTORIZER
                if os.path.exists(path):
                    cls._vectorizer = joblib.load(path)
            except Exception as e:
                print(f"Failed to load vectorizer: {e}")
        return cls._vectorizer

    @classmethod
    def load_claim_model(cls):
        """Load the claim type classifier."""
        if cls._claim_model is None:
            try:
                path = config.CLAIM_TYPE_MODEL
                if os.path.exists(path):
                    cls._claim_model = joblib.load(path)
            except Exception as e:
                print(f"Failed to load claim model: {e}")
        return cls._claim_model

    @classmethod
    def load_claim_vectorizer(cls):
        """Load the claim type vectorizer."""
        if cls._claim_vectorizer is None:
            try:
                path = config.CLAIM_TYPE_VECTORIZER
                if os.path.exists(path):
                    cls._claim_vectorizer = joblib.load(path)
            except Exception as e:
                print(f"Failed to load claim vectorizer: {e}")
        return cls._claim_vectorizer

    @classmethod
    def get_all_models(cls):
        """Get all loaded models."""
        return {
            'classifier': cls.load_classifier(),
            'vectorizer': cls.load_vectorizer(),
            'claim_model': cls.load_claim_model(),
            'claim_vectorizer': cls.load_claim_vectorizer()
        }

    @classmethod
    def is_ready(cls) -> bool:
        """Check if all required models are loaded."""
        return (
            cls.load_classifier() is not None and
            cls.load_vectorizer() is not None
        )

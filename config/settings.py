"""
Configuration management — cleaned of dead paid API references.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = FLASK_ENV == "development"
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///app_data.sqlite")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Model paths
    MODEL_PATH = os.getenv("MODEL_PATH", "backend/model")
    CLASSIFIER_MODEL = os.path.join(MODEL_PATH, "classifier.pkl")
    TFIDF_VECTORIZER = os.path.join(MODEL_PATH, "tfidf_vectorizer.pkl")
    CLAIM_TYPE_MODEL = os.path.join(MODEL_PATH, "claim_type_model.pkl")
    CLAIM_TYPE_VECTORIZER = os.path.join(MODEL_PATH, "claim_type_vectorizer.pkl")

    # Cache
    CACHE_TYPE = os.getenv("CACHE_TYPE", "simple")
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "300"))

    # Prediction
    MIN_CONFIDENCE_THRESHOLD = float(os.getenv("MIN_CONFIDENCE_THRESHOLD", "40"))
    MAX_CONFIDENCE = float(os.getenv("MAX_CONFIDENCE", "99"))

    # Request
    MAX_REQUEST_SIZE = int(os.getenv("MAX_REQUEST_SIZE", "5000"))
    MIN_REQUEST_SIZE = int(os.getenv("MIN_REQUEST_SIZE", "10"))

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "app.log")


class DevelopmentConfig(Config):
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    DEBUG = False
    LOG_LEVEL = "WARNING"


class TestingConfig(Config):
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    DEBUG = True


def get_config():
    env = os.getenv("FLASK_ENV", "development")
    if env == "production":
        return ProductionConfig()
    elif env == "testing":
        return TestingConfig()
    return DevelopmentConfig()


config = get_config()

"""Application configuration from environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "CrowdFlow AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENV: str = "development"

    # Database
    DATABASE_URL: str = "postgresql://crowdflow:crowdflow@localhost:5432/crowdflow_db"
    DATABASE_ECHO: bool = False

    # API
    API_V1_PREFIX: str = "/api"
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173", "http://localhost"]
    CORS_CREDENTIALS: bool = True
    CORS_METHODS: list = ["*"]
    CORS_HEADERS: list = ["*"]

    # Simulation
    SIMULATION_TIMESTEP: float = 0.5  # seconds
    SIMULATION_UPDATE_RATE: int = 20  # updates per second
    SIMULATION_SPEED_MULTIPLIER: float = 1.0
    SIMULATION_SEED: Optional[int] = None
    
    # Event Configuration
    DEFAULT_EVENT_ID: Optional[str] = None
    DEFAULT_VENUE_ID: Optional[str] = None
    
    # Crowd Parameters
    DEFAULT_CROWD_SIZE: int = 52000
    SIMULATED_AGENTS: int = 5000  # Representative agents (scaled from actual)
    DEFAULT_ARRIVAL_RATE: float = 184.0  # people per minute
    DEFAULT_WALKING_SPEED: float = 1.3  # m/s

    # Density Thresholds (people per square meter)
    DENSITY_LOW_THRESHOLD: float = 1.5
    DENSITY_MODERATE_THRESHOLD: float = 2.5
    DENSITY_HIGH_THRESHOLD: float = 4.0
    DENSITY_CRITICAL_THRESHOLD: float = 5.0

    # Prediction
    PREDICTION_HORIZON_MINUTES: list = [5, 10, 15]
    PREDICTION_CONFIDENCE_THRESHOLD: float = 0.7

    # Hugging Face
    HF_MODEL_ID: str = "facebook/detr-resnet50"  # DETR for object detection
    HF_TOKEN: Optional[str] = None
    HF_DEVICE: str = "cpu"  # "cuda" if GPU available
    
    # Use mock perception if HF fails
    USE_MOCK_PERCEPTION: bool = True

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" or "text"

    # WebSocket
    WEBSOCKET_HEARTBEAT_INTERVAL: int = 5  # seconds
    WEBSOCKET_UPDATE_INTERVAL: float = 0.1  # seconds (10 Hz)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()

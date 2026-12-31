"""Project paths and settings for daily stock ingestion and preparation."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

TRAINING_LEN = 60
OHLCV = ["Open", "High", "Low", "Close", "Volume"]
PREDICT_LEN = 5
FEATURES = [*OHLCV, "MACD", "RSI_14"]

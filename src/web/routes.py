"""HTTP routes for dataset inspection, preparation, and stock ingestion."""

from pathlib import Path

from flask import Blueprint, jsonify, request
import pandas as pd
from sklearn.preprocessing import StandardScaler

from src import config
from src.data import PipelineError, StockDataset, csv_output_path, ingest_stock

api_bp = Blueprint("api", __name__)


def _load_dataset_csv(symbol: str) -> tuple[str, Path, pd.DataFrame]:
    """Validate a ticker symbol and load its CSV from data/."""
    normalized = symbol.strip().upper()
    if not normalized or not normalized.replace(".", "").replace("-", "").isalnum():
        raise ValueError("Invalid ticker symbol")

    csv_path = csv_output_path(f"{normalized}.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"No dataset found for {normalized} at {csv_path}")

    df = pd.read_csv(csv_path)
    return normalized, csv_path, df


@api_bp.get("/")
def index():
    """Return service metadata and available endpoints."""
    datasets = sorted(path.stem for path in config.DATA_DIR.glob("*.csv")) if config.DATA_DIR.exists() else []
    return jsonify(
        {
            "app": "stock-prediction-ai",
            "status": "running",
            "datasets": datasets,
            "endpoints": {
                "health": "GET /health",
                "datasets": "GET /api/datasets",
                "dataset_detail": "GET /api/datasets/<symbol>?limit=10",
                "prepare_windows": "GET /api/datasets/<symbol>/prepare?context_len=60&pred_len=5",
                "ingest": "POST /api/ingest",
            },
        }
    )


@api_bp.get("/health")
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})


@api_bp.get("/api/datasets")
def list_datasets():
    """List available stock CSV files in data/."""
    if not config.DATA_DIR.exists():
        return jsonify({"datasets": []})

    items = []
    for path in sorted(config.DATA_DIR.glob("*.csv")):
        df = pd.read_csv(path)
        items.append(
            {
                "symbol": path.stem,
                "file": path.name,
                "rows": len(df),
                "start_date": str(df["Date"].iloc[0]) if "Date" in df and not df.empty else None,
                "end_date": str(df["Date"].iloc[-1]) if "Date" in df and not df.empty else None,
            }
        )
    return jsonify({"datasets": items})


@api_bp.get("/api/datasets/<symbol>")
def get_dataset(symbol: str):
    """Return metadata and recent rows for a single stock CSV."""
    try:
        normalized, csv_path, df = _load_dataset_csv(symbol)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 404

    limit = request.args.get("limit", default=10, type=int)
    limit = max(1, min(limit or 10, 200))
    return jsonify(
        {
            "symbol": normalized,
            "file": csv_path.name,
            "total_rows": len(df),
            "columns": list(df.columns),
            "recent_rows": df.tail(limit).to_dict(orient="records"),
        }
    )


@api_bp.get("/api/datasets/<symbol>/prepare")
def prepare_dataset(symbol: str):
    """Run StockDataset sliding-window preparation on a saved CSV."""
    try:
        normalized, _, df = _load_dataset_csv(symbol)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 404

    context_len = request.args.get("context_len", default=config.TRAINING_LEN, type=int)
    pred_len = request.args.get("pred_len", default=config.PREDICT_LEN, type=int)

    try:
        scaler = StandardScaler()
        scaler.fit(df.loc[:, config.FEATURES])
        dataset = StockDataset(
            df,
            scaler,
            context_len=context_len,
            pred_len=pred_len,
        )
    except (PipelineError, KeyError, ValueError) as error:
        return jsonify({"error": str(error), "available_rows": len(df)}), 400

    past0, future0 = dataset[0]
    return jsonify(
        {
            "symbol": normalized,
            "total_rows": len(df),
            "context_len": dataset.context_len,
            "pred_len": dataset.pred_len,
            "num_features": len(config.FEATURES),
            "features": config.FEATURES,
            "past_shape": list(past0.shape),
            "future_shape": list(future0.shape),
            "sample_count": len(dataset),
        }
    )


@api_bp.post("/api/ingest")
def ingest():
    """Download, clean, and save daily OHLCV + indicators for a company or ticker."""
    payload = request.get_json(silent=True) or {}
    company = (payload.get("company") or "").strip()
    if not company:
        return jsonify({"error": "Provide a non-empty 'company' field in JSON body."}), 400

    try:
        ticker, output_csv, row_count = ingest_stock(company)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except RuntimeError as error:
        return jsonify({"error": str(error)}), 422

    return jsonify(
        {
            "symbol": ticker,
            "file": output_csv.name,
            "rows": row_count,
        }
    ), 201

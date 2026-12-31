"""Prepare sliding windows for stock price forecasting."""

import sys

import numpy as np
import pandas as pd
import torch
from sklearn.preprocessing import StandardScaler
from torch.utils.data import Dataset

from .. import config


class PipelineError(RuntimeError):
    """Raised when stock data cannot provide a complete training sample."""


class StockDataset(Dataset):
    """Pair historical and future rows from a chronologically ordered DataFrame."""

    def __init__(
        self,
        df: pd.DataFrame,
        scaler: StandardScaler,
        context_len: int = config.TRAINING_LEN,
        pred_len: int = config.PREDICT_LEN,
        verbose: bool = False,
    ) -> None:
        self.context_len = context_len
        self.pred_len = pred_len
        self.samples = []

        try:
            if self.context_len <= 0 or self.pred_len <= 0:
                raise PipelineError("Context and prediction lengths must both be positive.")

            required_rows = self.context_len + self.pred_len
            if len(df) < required_rows:
                raise PipelineError(
                    f"No valid stock samples. Need at least {required_rows} rows, got {len(df)}."
                )

            features = df.loc[:, config.FEATURES]
            vals = np.asarray(scaler.transform(features), dtype=np.float32)
            num_features = len(config.FEATURES)
            past_shape = (self.context_len, num_features)
            future_shape = (self.pred_len, num_features)

            for t in range(self.context_len, len(df) - self.pred_len + 1):
                past = vals[t - self.context_len:t]
                future = vals[t:t + self.pred_len]

                if past.shape != past_shape or future.shape != future_shape:
                    print(
                        f"Skipping sample at index {t}: past shape {past.shape}, "
                        f"future shape {future.shape}; expected {past_shape} and {future_shape}.",
                        file=sys.stderr,
                    )
                    continue
                self.samples.append((past, future))

            if not self.samples:
                raise PipelineError("No valid stock samples were generated.")
        except Exception as error:
            print(f"Stock data preparation failed: {error}", file=sys.stderr)
            raise

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        past, future = self.samples[idx]
        return torch.from_numpy(past), torch.from_numpy(future)

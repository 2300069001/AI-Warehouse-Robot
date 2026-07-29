"""Train an LSTM or small Transformer to forecast next-bucket task demand
from a window of past buckets, and report real MAE/RMSE against a naive
persistence baseline (predict = last observed value) — the minimum bar any
learned model must clear to be worth using.

Usage:
    python forecasting/train_forecaster.py --model lstm --epochs 30
    python forecasting/train_forecaster.py --model transformer --epochs 30
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch
import torch.nn as nn


def load_series(path: str) -> np.ndarray:
    with open(path) as f:
        reader = csv.DictReader(f)
        return np.array([float(row["task_count"]) for row in reader], dtype=np.float32)


def make_windows(series: np.ndarray, window: int):
    X, y = [], []
    for i in range(len(series) - window):
        X.append(series[i : i + window])
        y.append(series[i + window])
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)


class LSTMForecaster(nn.Module):
    def __init__(self, hidden_size: int = 32) -> None:
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=hidden_size, batch_first=True)
        self.head = nn.Linear(hidden_size, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x.unsqueeze(-1)  # (batch, window, 1)
        _, (h_n, _) = self.lstm(x)
        return self.head(h_n[-1]).squeeze(-1)


class TransformerForecaster(nn.Module):
    def __init__(self, window: int, d_model: int = 32, nhead: int = 4, num_layers: int = 2) -> None:
        super().__init__()
        self.input_proj = nn.Linear(1, d_model)
        self.pos_embedding = nn.Parameter(torch.randn(1, window, d_model) * 0.02)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=nhead, dim_feedforward=64, batch_first=True
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.head = nn.Linear(d_model, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.input_proj(x.unsqueeze(-1)) + self.pos_embedding
        encoded = self.encoder(x)
        return self.head(encoded[:, -1, :]).squeeze(-1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, default="forecasting/demand_series.csv")
    parser.add_argument("--model", type=str, choices=["lstm", "transformer"], default="lstm")
    parser.add_argument("--window", type=int, default=12)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--out", type=str, default="research/results/forecasting.json")
    args = parser.parse_args()

    series = load_series(args.data)
    mean, std = series.mean(), series.std() + 1e-6
    norm_series = (series - mean) / std

    X, y = make_windows(norm_series, args.window)
    split = int(len(X) * 0.8)
    X_train, y_train = X[:split], y[:split]
    X_val, y_val = X[split:], y[split:]

    X_train_t = torch.from_numpy(X_train)
    y_train_t = torch.from_numpy(y_train)
    X_val_t = torch.from_numpy(X_val)
    y_val_t = torch.from_numpy(y_val)

    model = LSTMForecaster() if args.model == "lstm" else TransformerForecaster(window=args.window)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.MSELoss()

    for epoch in range(args.epochs):
        model.train()
        optimizer.zero_grad()
        pred = model(X_train_t)
        loss = loss_fn(pred, y_train_t)
        loss.backward()
        optimizer.step()
        if epoch % 10 == 0 or epoch == args.epochs - 1:
            print(f"epoch {epoch:3d}  train_mse={loss.item():.4f}")

    model.eval()
    with torch.no_grad():
        val_pred_norm = model(X_val_t).numpy()
    val_pred = val_pred_norm * std + mean
    val_true = y_val * std + mean

    naive_pred = X_val[:, -1] * std + mean  # persistence: predict last observed bucket

    def mae(a, b):
        return float(np.mean(np.abs(a - b)))

    def rmse(a, b):
        return float(np.sqrt(np.mean((a - b) ** 2)))

    results = {
        "model": args.model,
        "window": args.window,
        "epochs": args.epochs,
        "val_samples": len(val_true),
        "model_mae": mae(val_pred, val_true),
        "model_rmse": rmse(val_pred, val_true),
        "naive_persistence_mae": mae(naive_pred, val_true),
        "naive_persistence_rmse": rmse(naive_pred, val_true),
    }
    results["beats_naive_baseline"] = results["model_mae"] < results["naive_persistence_mae"]

    print(json.dumps(results, indent=2))
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    out_path = args.out
    if os.path.exists(out_path):
        with open(out_path) as f:
            existing = json.load(f)
        if not isinstance(existing, list):
            existing = [existing]
    else:
        existing = []
    existing.append(results)
    with open(out_path, "w") as f:
        json.dump(existing, f, indent=2)
    print(f"Appended to {out_path}")


if __name__ == "__main__":
    main()

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pytest
import torch

from forecasting.train_forecaster import LSTMForecaster, TransformerForecaster, make_windows


def test_make_windows_shapes():
    series = np.arange(20, dtype=np.float32)
    X, y = make_windows(series, window=5)
    assert X.shape == (15, 5)
    assert y.shape == (15,)
    assert (X[0] == series[:5]).all()
    assert y[0] == series[5]


def test_lstm_forward_pass_shapes():
    model = LSTMForecaster(hidden_size=8)
    x = torch.randn(4, 12)
    out = model(x)
    assert out.shape == (4,)
    assert torch.isfinite(out).all()


def test_transformer_forward_pass_shapes():
    model = TransformerForecaster(window=12, d_model=8, nhead=2, num_layers=1)
    x = torch.randn(4, 12)
    out = model(x)
    assert out.shape == (4,)
    assert torch.isfinite(out).all()


def test_lstm_trains_without_nan_loss():
    torch.manual_seed(0)
    series = np.sin(np.linspace(0, 40, 200)).astype(np.float32)
    X, y = make_windows(series, window=8)
    X_t, y_t = torch.from_numpy(X), torch.from_numpy(y)

    model = LSTMForecaster(hidden_size=8)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-2)
    loss_fn = torch.nn.MSELoss()

    losses = []
    for _ in range(20):
        optimizer.zero_grad()
        pred = model(X_t)
        loss = loss_fn(pred, y_t)
        loss.backward()
        optimizer.step()
        losses.append(loss.item())

    assert all(np.isfinite(losses))
    assert losses[-1] < losses[0]  # loss should decrease on this easy synthetic task


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))

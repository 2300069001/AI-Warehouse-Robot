# Demand Forecasting (Transformer/LSTM)

Both models are real, trained, and tested — see
`research/results/forecasting.json` for actual MAE/RMSE numbers against a
naive persistence baseline (predict = last observed value), and
`tests/test_forecaster.py` for automated tests.

## Data

`generate_demand_data.py` produces a **synthetic** task-arrival series with
daily seasonality + noise (no real warehouse demand dataset was available
for this project). For a real pass, consider:

- **M5 Forecasting (Walmart)** — large public retail demand dataset,
  widely used as an LSTM/Transformer forecasting benchmark.
- **UCI Online Retail Dataset** — real e-commerce order data, adaptable to
  a per-SKU or per-hour task-arrival framing.
- **This project's own FastAPI backend** (`backend/app/models_db.py`
  `TaskRecord` table) — once run for long enough in a real deployment, its
  `completed_at` timestamps are a real task-arrival series specific to this
  system.

## Running it

```bash
python forecasting/generate_demand_data.py --steps 20000
python forecasting/train_forecaster.py --model lstm --epochs 200
python forecasting/train_forecaster.py --model transformer --epochs 200
```

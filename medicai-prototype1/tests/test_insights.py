import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src"))
from medicai.simulator import make_sample, make_sensor_replay
from medicai.preprocessing import prepare
from medicai.model import train
from medicai.insights import add_predictions, period_summary


def test_predictions_and_summary():
    df = prepare(make_sample(5, 60))
    model, m = train(df)
    full = add_predictions(df, model, m["residual_std"], 2.0)
    assert {"predicted", "gap", "low", "high", "unusual"} <= set(full.columns)
    assert (full["low"] < full["high"]).all()
    s = period_summary(full.tail(14))
    assert s["days"] == 14 and 0 <= s["unusual"] <= 14


def test_sensor_replay_in_range():
    r = make_sensor_replay()
    assert len(r) == 120 and r["bpm"].between(20, 250).all()

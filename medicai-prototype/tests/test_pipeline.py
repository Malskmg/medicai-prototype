import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src"))
from medicai.simulator import make_sample
from medicai.preprocessing import prepare, FEATURES
from medicai.model import train
from medicai.anomaly import explain
from medicai.data_loader import check_columns
from medicai.serial_reader import parse_line


def test_columns_ok():
    assert check_columns(make_sample(2, 20)) == []


def test_missing_column_detected():
    assert check_columns(make_sample(2, 20).drop(columns=["steps"])) == ["steps"]


def test_prepare_no_missing_values():
    df = prepare(make_sample(3, 40))
    assert not df[FEATURES + ["target"]].isna().any().any()


def test_model_metrics():
    model, m = train(prepare(make_sample(10, 90)))
    assert m["n_train"] > 0 and m["n_test"] > 0 and m["residual_std"] > 0
    assert m["mae_model"] < 10


def test_explain_unusual_and_normal():
    assert explain(80, 65, 2.0)["unusual"] is True
    assert explain(65.5, 65, 2.0)["unusual"] is False
    assert "pas un diagnostic" in explain(80, 65, 2.0)["message"]


def test_parse_line():
    assert parse_line("72.5,60000") == (72.5, 60000.0)
    assert parse_line("MAX30102 not found") is None
    assert parse_line("500,100") is None

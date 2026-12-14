import json
import joblib
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from config import settings as S
from .preprocessing import FEATURES, chronological_split


def train(df):
    train_df, test_df = chronological_split(df)
    model = Ridge(alpha=1.0).fit(train_df[FEATURES], train_df["target"])
    train_res = train_df["target"] - model.predict(train_df[FEATURES])
    pred = model.predict(test_df[FEATURES])
    metrics = {
        "mae_model": float(mean_absolute_error(test_df["target"], pred)),
        "mae_baseline_moyenne_glissante": float(mean_absolute_error(test_df["target"], test_df["rolling_target"])),
        "residual_std": float(np.std(train_res)),
        "n_train": int(len(train_df)),
        "n_test": int(len(test_df)),
    }
    return model, metrics


def save(model, metrics):
    S.MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, S.MODEL_PATH)
    S.METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")


def load():
    return joblib.load(S.MODEL_PATH), json.loads(S.METRICS_PATH.read_text(encoding="utf-8"))

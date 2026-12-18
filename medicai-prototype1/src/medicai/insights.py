"""Calculs d'affichage : predictions sur tout l'historique et resume de periode."""
from .preprocessing import FEATURES


def add_predictions(udf, model, residual_std, k):
    out = udf.copy()
    out["predicted"] = model.predict(out[FEATURES])
    out["gap"] = out["target"] - out["predicted"]
    out["low"] = out["predicted"] - k * residual_std
    out["high"] = out["predicted"] + k * residual_std
    out["unusual"] = out["gap"].abs() > k * residual_std
    return out


def period_summary(df):
    if df.empty:
        return {"days": 0, "hr": 0.0, "sleep": 0.0, "steps": 0.0, "stress": 0.0, "unusual": 0}
    return {
        "days": int(len(df)),
        "hr": float(df["target"].mean()),
        "sleep": float(df["sleep"].mean()),
        "steps": float(df["steps"].mean()),
        "stress": float(df["stress"].mean()),
        "unusual": int(df["unusual"].sum()) if "unusual" in df.columns else 0,
    }
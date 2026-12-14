import pandas as pd
from config import settings as S

FEATURES = ["sleep", "steps", "stress", "prev_target", "rolling_target"]


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    c = S.COLUMNS
    out = df[[c["user"], c["date"], c["target"], c["sleep"], c["steps"], c["stress"]]].copy()
    out.columns = ["user", "date", "target", "sleep", "steps", "stress"]
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    for col in ["target", "sleep", "steps", "stress"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out = out.dropna().sort_values(["user", "date"]).reset_index(drop=True)
    g = out.groupby("user")["target"]
    out["prev_target"] = g.shift(1)
    out["rolling_target"] = g.transform(lambda s: s.shift(1).rolling(S.LAG_WINDOW, min_periods=3).mean())
    return out.dropna().reset_index(drop=True)


def chronological_split(df: pd.DataFrame, ratio: float = None):
    ratio = ratio or S.TRAIN_RATIO
    cut = df["date"].sort_values().iloc[int(len(df) * ratio) - 1]
    return df[df["date"] <= cut], df[df["date"] > cut]

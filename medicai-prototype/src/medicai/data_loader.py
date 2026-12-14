import pandas as pd
from config import settings as S


def load_csv(path=None) -> pd.DataFrame:
    path = path or (S.RAW_PATH if S.RAW_PATH.exists() else S.SAMPLE_PATH)
    return pd.read_csv(path)


def check_columns(df: pd.DataFrame) -> list:
    """Retourne la liste des colonnes attendues absentes du fichier."""
    return [c for c in S.COLUMNS.values() if c not in df.columns]

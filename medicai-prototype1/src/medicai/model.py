import json
import joblib
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

from config import settings as S
from .preprocessing import FEATURES, chronological_split

# Les trois candidats compares sur le meme decoupage chronologique.
CANDIDATS = {
    "Ridge": lambda: Ridge(alpha=1.0),
    "Foret aleatoire": lambda: RandomForestRegressor(
        n_estimators=200, random_state=42, n_jobs=-1
    ),
    "Gradient boosting": lambda: HistGradientBoostingRegressor(random_state=42),
}


def comparer(df):
    """Entraine les trois modeles et renvoie le tableau de comparaison."""
    train_df, test_df = chronological_split(df)
    resultats = {}

    for nom, fabrique in CANDIDATS.items():
        modele = fabrique().fit(train_df[FEATURES], train_df["target"])
        pred = modele.predict(test_df[FEATURES])
        resultats[nom] = float(mean_absolute_error(test_df["target"], pred))

    baseline = float(mean_absolute_error(test_df["target"], test_df["rolling_target"]))
    return resultats, baseline, train_df, test_df


def train(df):
    """Entraine les trois modeles, retient le plus performant et calcule les metriques."""
    resultats, baseline, train_df, test_df = comparer(df)
    meilleur = min(resultats, key=resultats.get)

    modele = CANDIDATS[meilleur]().fit(train_df[FEATURES], train_df["target"])
    residus = train_df["target"] - modele.predict(train_df[FEATURES])

    metriques = {
        "modele_retenu": meilleur,
        "mae_model": resultats[meilleur],
        "mae_baseline_moyenne_glissante": baseline,
        "gain_pct": (1 - resultats[meilleur] / baseline) * 100 if baseline else 0.0,
        "residual_std": float(np.std(residus)),
        "n_train": int(len(train_df)),
        "n_test": int(len(test_df)),
        "comparaison": resultats,
    }
    return modele, metriques


def save(modele, metriques):
    S.MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(modele, S.MODEL_PATH)
    S.METRICS_PATH.write_text(json.dumps(metriques, indent=2), encoding="utf-8")


def load():
    modele = joblib.load(S.MODEL_PATH)
    metriques = json.loads(S.METRICS_PATH.read_text(encoding="utf-8"))
    return modele, metriques
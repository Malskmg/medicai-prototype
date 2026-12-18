"""Paramètres centraux. Adapter COLUMNS au jeu de données réellement utilisé."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SAMPLE_PATH = DATA_DIR / "samples" / "sample_synthetic.csv"
RAW_PATH = DATA_DIR / "raw" / "dataset.csv"      # fichier Kaggle renommé
MODEL_PATH = ROOT / "models" / "model.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"

# Correspondance noms internes -> noms de colonnes du fichier.
# Pour un jeu Kaggle, remplacer les valeurs de droite après avoir ouvert le CSV.
COLUMNS = {
    "user": "user_id",
    "date": "date",
    "target": "resting_heart_rate",
    "sleep": "sleep_hours",
    "steps": "steps",
    "stress": "stress_level",
}

LAG_WINDOW = 7          # jours utilisés pour la moyenne glissante
TRAIN_RATIO = 0.8       # part chronologique de l'entraînement
ALERT_K = 2.0           # seuil pédagogique = K x écart-type des résidus
DATA_LABEL = "Données simulées — prototype pédagogique, pas de diagnostic"
SERIAL_PORT = "COM3"    # adapter : /dev/ttyUSB0 ou /dev/ttyACM0 sous Linux
SERIAL_BAUD = 115200

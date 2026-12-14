"""Vérifie qu'un CSV contient les colonnes attendues par config/settings.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from medicai.data_loader import load_csv, check_columns

df = load_csv(sys.argv[1] if len(sys.argv) > 1 else None)
missing = check_columns(df)
print("Colonnes du fichier :", list(df.columns))
print("Colonnes manquantes :", missing or "aucune")

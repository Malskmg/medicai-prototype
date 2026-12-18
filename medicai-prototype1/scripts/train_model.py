import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from medicai.data_loader import load_csv, check_columns
from medicai.preprocessing import prepare
from medicai.model import train, save

df = load_csv()
manquantes = check_columns(df)
if manquantes:
    raise SystemExit(f"Colonnes manquantes : {manquantes}.")

modele, metriques = train(prepare(df))
save(modele, metriques)

print(f"Modele retenu : {metriques['modele_retenu']}")
for nom, mae in metriques["comparaison"].items():
    print(f"{nom:22s} {mae:>8.3f} bpm")
print(f"{'Moyenne glissante':22s} {metriques['mae_baseline_moyenne_glissante']:>8.3f} bpm")
print(f"\nGain : {metriques['gain_pct']:.1f} %")
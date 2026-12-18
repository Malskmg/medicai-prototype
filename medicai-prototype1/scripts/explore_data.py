"""Analyse exploratoire du jeu de donnees (Sprint 1).

Usage : python scripts/explore_data.py [chemin.csv]
Ecrit un rapport dans docs/rapport_exploration.md
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
from config import settings as S
from medicai.data_loader import load_csv, check_columns
from medicai.preprocessing import prepare

chemin = Path(sys.argv[1]) if len(sys.argv) > 1 else None
df = load_csv(chemin)

manquantes = check_columns(df)
if manquantes:
    raise SystemExit(f"Colonnes manquantes : {manquantes}. Adaptez config/settings.py.")

lignes = []


def ecrire(texte=""):
    print(texte)
    lignes.append(texte)


ecrire(f"# Rapport d'exploration")
ecrire()
ecrire(f"Dimensions : {df.shape[0]} lignes x {df.shape[1]} colonnes")
ecrire()

ecrire("## Colonnes et types")
ecrire()
ecrire(df.dtypes.to_string())
ecrire()

ecrire("## Valeurs manquantes")
ecrire()
ecrire(df.isna().sum().to_string())
ecrire()

ecrire(f"## Doublons de lignes : {int(df.duplicated().sum())}")
ecrire()

c = S.COLUMNS
if c["date"] in df.columns and c["user"] in df.columns:
    dates = pd.to_datetime(df[c["date"]], errors="coerce")
    ecrire("## Couverture")
    ecrire()
    ecrire(f"Utilisateurs distincts : {df[c['user']].nunique()}")
    ecrire(f"Periode : du {dates.min().date()} au {dates.max().date()}")
    ecrire()
    doublons = df.duplicated(subset=[c["user"], c["date"]]).sum()
    ecrire(f"Doublons (utilisateur, date) : {int(doublons)}")
    ecrire()

ecrire("## Statistiques descriptives")
ecrire()
ecrire(df.describe().round(2).to_string())
ecrire()

prepared = prepare(df)
ecrire("## Apres preparation")
ecrire()
ecrire(f"{len(prepared)} lignes conservees sur {len(df)} "
       f"({len(df) - len(prepared)} retirees : valeurs manquantes ou "
       "premiers jours sans historique).")
ecrire()
ecrire("Repartition de la variable cible :")
ecrire()
ecrire(prepared["target"].describe().round(2).to_string())
ecrire()
ecrire("Correlations avec la cible :")
ecrire()
corr = prepared[["sleep", "steps", "stress", "prev_target", "rolling_target", "target"]].corr()
ecrire(corr["target"].round(3).to_string())

sortie = ROOT / "docs" / "rapport_exploration.md"
sortie.parent.mkdir(exist_ok=True)
sortie.write_text("\n".join(lignes), encoding="utf-8")
print(f"\nRapport ecrit dans {sortie}")
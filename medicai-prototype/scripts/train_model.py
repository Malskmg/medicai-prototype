import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from medicai.data_loader import load_csv, check_columns
from medicai.preprocessing import prepare
from medicai.model import train, save

df = load_csv()
missing = check_columns(df)
if missing:
    raise SystemExit(f"Colonnes manquantes : {missing}. Adapter config/settings.py.")
model, metrics = train(prepare(df))
save(model, metrics)
print(json.dumps(metrics, indent=2))

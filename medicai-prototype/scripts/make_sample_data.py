import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from config import settings as S
from medicai.simulator import make_sample

S.SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
df = make_sample()
df.to_csv(S.SAMPLE_PATH, index=False)
print(f"{len(df)} lignes écrites dans {S.SAMPLE_PATH}")

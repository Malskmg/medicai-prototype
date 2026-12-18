"""Generateurs de donnees synthetiques de secours."""
import numpy as np
import pandas as pd


def make_sample(n_users: int = 20, n_days: int = 120, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2026-01-01", periods=n_days, freq="D")
    rows = []
    for u in range(1, n_users + 1):
        base = rng.normal(64, 4)
        for d in dates:
            sleep = float(np.clip(rng.normal(7, 1), 4, 10))
            steps = int(np.clip(rng.normal(8000, 2500), 500, 20000))
            stress = float(np.clip(rng.normal(4, 1.5), 0, 10))
            hr = base - 1.5 * (sleep - 7) - steps / 8000 + 0.8 * stress + rng.normal(0, 1)
            if rng.random() < 0.02:
                hr += rng.choice([-1, 1]) * rng.uniform(8, 14)
            rows.append((f"U{u:03d}", d.date().isoformat(), round(hr, 1), round(sleep, 1), steps, round(stress, 1)))
    return pd.DataFrame(rows, columns=["user_id", "date", "resting_heart_rate", "sleep_hours", "steps", "stress_level"])


def make_sensor_replay(n: int = 120, seed: int = 7) -> pd.DataFrame:
    """Signal simule de type capteur (colonnes bpm, ir), utilise quand aucun materiel n'est branche."""
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    bpm = 72 + 4 * np.sin(t / 14) + rng.normal(0, 1.2, n)
    ir = 60000 + 1800 * np.sin(t / 5) + rng.normal(0, 400, n)
    return pd.DataFrame({"bpm": np.round(bpm, 1), "ir": np.round(ir, 0)})
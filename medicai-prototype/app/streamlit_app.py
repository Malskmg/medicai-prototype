import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st
from config import settings as S
from medicai.data_loader import load_csv, check_columns
from medicai.preprocessing import prepare, FEATURES
from medicai import model as M
from medicai.anomaly import explain
from medicai.serial_reader import read_serial

st.set_page_config(page_title="MedicAI", layout="wide")
st.warning(S.DATA_LABEL)

page = st.sidebar.radio("Navigation", ["Consentement", "Historique", "Prédiction", "Synthèse", "Mode capteur"])
consent = st.sidebar.checkbox("J'accepte le traitement de ces données simulées",
                              value=st.session_state.get("consent", False))
st.session_state["consent"] = consent

if not consent:
    st.info("Acceptez le consentement dans la barre latérale pour accéder aux données.")
    st.stop()

raw = load_csv()
missing = check_columns(raw)
if missing:
    st.error(f"Colonnes manquantes : {missing}. Adaptez config/settings.py.")
    st.stop()
df = prepare(raw)
user = st.sidebar.selectbox("Utilisateur simulé", sorted(df["user"].unique()))
udf = df[df["user"] == user]

if page == "Consentement":
    st.header("Consentement et profil")
    st.write("Les données affichées sont simulées. Vous pouvez retirer votre accord à tout moment.")
elif page == "Historique":
    st.header("Historique")
    dmin, dmax = udf["date"].min().date(), udf["date"].max().date()
    start, end = st.slider("Période", dmin, dmax, (dmin, dmax))
    view = udf[(udf["date"].dt.date >= start) & (udf["date"].dt.date <= end)].set_index("date")
    st.line_chart(view[["target"]])
    st.line_chart(view[["sleep", "stress"]])
elif page == "Prédiction":
    st.header("Valeur observée et valeur prévue")
    if not S.MODEL_PATH.exists():
        st.error("Modèle absent : lancez `python scripts/train_model.py`.")
        st.stop()
    model, metrics = M.load()
    row = udf.iloc[[st.slider("Jour", 0, len(udf) - 1, len(udf) - 1)]]
    predicted = float(model.predict(row[FEATURES])[0])
    result = explain(float(row["target"].iloc[0]), predicted, metrics["residual_std"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Observée", f"{row['target'].iloc[0]:.1f}")
    c2.metric("Prévue", f"{predicted:.1f}")
    c3.metric("Écart", f"{result['gap']:+.1f}")
    (st.warning if result["unusual"] else st.success)(result["message"])
    st.caption(f"Erreur moyenne du modèle : {metrics['mae_model']:.2f} ; moyenne glissante : "
               f"{metrics['mae_baseline_moyenne_glissante']:.2f}.")
elif page == "Synthèse":
    st.header("Synthèse partageable")
    summary = udf[["date", "target", "sleep", "steps", "stress"]].tail(14)
    st.dataframe(summary)
    st.download_button("Télécharger la synthèse (CSV)", summary.to_csv(index=False),
                       file_name=f"synthese_{user}.csv")
    st.caption(S.DATA_LABEL)
else:
    st.header("Mode capteur Arduino")
    if st.button("Lire 30 mesures sur le port série"):
        try:
            values = read_serial(S.SERIAL_PORT, S.SERIAL_BAUD, n=30)
            st.line_chart(pd.DataFrame(values, columns=["bpm", "ir"])[["bpm"]])
            st.caption("Mesures approximatives non calibrées : démonstration de la chaîne de données.")
        except Exception as exc:
            st.error(f"Capteur indisponible ({exc}). Utilisez le mode de secours (rejeu).")

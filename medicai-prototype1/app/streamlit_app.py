import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import altair as alt
import pandas as pd
import streamlit as st

from config import settings as S
from medicai import model as M
from medicai.anomaly import explain
from medicai.data_loader import check_columns, load_csv
from medicai.insights import add_predictions, period_summary
from medicai.preprocessing import prepare
from medicai.serial_reader import read_serial
from medicai.simulator import make_sensor_replay

TEAL, NAVY, CORAL, ORANGE, GREY = "#0FB5AE", "#14283F", "#E5534B", "#F2994A", "#8DA2B3"
REPLAY_PATH = S.DATA_DIR / "samples" / "mesures_capteur.csv"

st.set_page_config(page_title="MedicAI", page_icon="💚", layout="wide")


def inject_css():
    css = (Path(__file__).parent / "assets" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def card(label, value, unit="", hint="", tone=""):
    return (f'<div class="mc-card mc-{tone}"><div class="mc-card-label">{label}</div>'
            f'<div class="mc-card-value">{value}<span class="mc-unit">{unit}</span></div>'
            f'<div class="mc-card-hint">{hint}</div></div>')


def message(text, tone="info"):
    st.markdown(f'<div class="mc-msg mc-msg-{tone}">{text}</div>', unsafe_allow_html=True)


def page_title(title, subtitle):
    st.markdown(f'<div class="mc-title">{title}</div><div class="mc-subtitle">{subtitle}</div>',
                unsafe_allow_html=True)


@st.cache_data(show_spinner="Chargement des données...")
def get_data():
    raw = load_csv()
    missing = check_columns(raw)
    return missing, (prepare(raw) if not missing else None)


@st.cache_resource
def get_model():
    return M.load()


def base_chart(df, y, color=TEAL, title="", height=240):
    return (alt.Chart(df).mark_area(line={"color": color, "strokeWidth": 2.5}, color=color, opacity=0.18)
            .encode(x=alt.X("date:T", title=None), y=alt.Y(f"{y}:Q", title=title, scale=alt.Scale(zero=False)),
                    tooltip=[alt.Tooltip("date:T", title="Date"), alt.Tooltip(f"{y}:Q", title=title, format=".1f")])
            .properties(width="container", height=height))


def pulse_chart(df):
    return (alt.Chart(df).mark_line(color=TEAL, strokeWidth=3, interpolate="monotone")
            .encode(x=alt.X("mesure:Q", title="Mesure"),
                    y=alt.Y("bpm:Q", title="Signal (bpm)", scale=alt.Scale(zero=False)))
            .properties(width="container", height=280))


def sidebar():
    st.sidebar.markdown(
        '<div class="mc-brand"><div class="mc-logo">❤</div><div><div class="mc-brand-name">MedicAI</div>'
        '<div class="mc-brand-sub">Comprendre ses données de suivi</div></div></div>', unsafe_allow_html=True)
    page = st.sidebar.radio("Navigation", ["Accueil", "Historique", "Prédiction", "Synthèse", "Capteur"],
                            label_visibility="collapsed")
    st.sidebar.markdown("---")
    consent = st.sidebar.checkbox("J'accepte l'usage de ces données simulées", key="consent")
    return page, consent


def hero():
    st.markdown(
        '<div class="mc-hero"><span class="mc-pill">Prototype pédagogique</span><h1>MedicAI</h1>'
        '<p>Comparez vos données du jour à vos habitudes récentes et comprenez les variations, en toute simplicité.</p>'
        '<svg class="mc-pulse" viewBox="0 0 300 60"><polyline points="0,30 60,30 75,30 85,8 95,52 105,30 140,30 '
        '160,30 170,18 180,40 190,30 300,30"/></svg></div>', unsafe_allow_html=True)


def page_home(consent):
    hero()
    st.markdown('<div class="mc-title">Comment ça marche</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="mc-steps"><div class="mc-step">1. Consentement<small>vous gardez le contrôle</small></div>'
        '<span class="mc-arrow">➜</span><div class="mc-step">2. Historique<small>vos courbes</small></div>'
        '<span class="mc-arrow">➜</span><div class="mc-step">3. Prédiction<small>observé contre attendu</small></div>'
        '<span class="mc-arrow">➜</span><div class="mc-step">4. Synthèse<small>partage volontaire</small></div></div>',
        unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown(card("Données", "Simulées", "", "Aucune personne réelle", "navy"), unsafe_allow_html=True)
    c2.markdown(card("Objectif", "Comprendre", "", "Pas de diagnostic", "ok"), unsafe_allow_html=True)
    c3.markdown(card("Votre accord", "Accepté" if consent else "En attente", "",
                     "Modifiable à tout moment", "ok" if consent else "warn"), unsafe_allow_html=True)
    if not consent:
        message("Cochez la case de consentement dans la barre latérale pour accéder à vos données.", "info")
    else:
        message("Consentement enregistré. Utilisez le menu à gauche pour explorer l'historique et la prédiction.", "ok")
    st.markdown("**Ce que MedicAI ne fait pas :** poser un diagnostic, prescrire un traitement ou garantir la détection d'une urgence.")


def page_history(udf):
    page_title("Mon historique", "Vos mesures quotidiennes sur la période choisie.")
    dmin, dmax = udf["date"].min().date(), udf["date"].max().date()
    start, end = st.slider("Période", min_value=dmin, max_value=dmax, value=(dmin, dmax))
    view = udf[(udf["date"].dt.date >= start) & (udf["date"].dt.date <= end)]
    s = period_summary(view)
    c = st.columns(4)
    c[0].markdown(card("Fréquence au repos", f"{s['hr']:.1f}", "bpm", "moyenne"), unsafe_allow_html=True)
    c[1].markdown(card("Sommeil", f"{s['sleep']:.1f}", "h", "moyenne", "navy"), unsafe_allow_html=True)
    c[2].markdown(card("Pas", f"{s['steps']:,.0f}".replace(",", " "), "", "moyenne par jour", "ok"), unsafe_allow_html=True)
    c[3].markdown(card("Stress", f"{s['stress']:.1f}", "/10", "moyenne", "warn"), unsafe_allow_html=True)
    st.write("")
    st.altair_chart(base_chart(view, "target", TEAL, "Fréquence au repos (bpm)", 280))
    a, b = st.columns(2)
    a.altair_chart(base_chart(view, "sleep", NAVY, "Sommeil (h)", 220))
    b.altair_chart(base_chart(view, "steps", "#2A9D8F", "Pas", 220))


def page_prediction(udf):
    page_title("Ma prédiction", "Valeur observée, valeur attendue d'après vos habitudes, et écart.")
    if not S.MODEL_PATH.exists() or not S.METRICS_PATH.exists():
        message("Modèle absent. Lancez : python scripts/train_model.py", "warn")
        st.stop()
    model, metrics = get_model()
    if "residual_std" not in metrics:
        message("Fichier de métriques incompatible. Relancez : python scripts/train_model.py", "warn")
        st.stop()

    full = add_predictions(udf, model, metrics["residual_std"], S.ALERT_K)
    dates = list(full["date"].dt.date)
    day = st.select_slider("Jour à examiner", options=dates, value=dates[-1])
    row = full[full["date"].dt.date == day].iloc[0]
    res = explain(float(row["target"]), float(row["predicted"]), metrics["residual_std"])

    c = st.columns(3)
    c[0].markdown(card("Observée", f"{row['target']:.1f}", "bpm", "mesure du jour", "navy"), unsafe_allow_html=True)
    c[1].markdown(card("Attendue", f"{row['predicted']:.1f}", "bpm", "selon vos habitudes"), unsafe_allow_html=True)
    c[2].markdown(card("Écart", f"{res['gap']:+.1f}", "bpm", "observée moins attendue",
                       "warn" if res["unusual"] else "ok"), unsafe_allow_html=True)
    message(res["message"], "warn" if res["unusual"] else "ok")

    win = full[full["date"] <= row["date"]].tail(45).copy()
    base = alt.Chart(win).encode(x=alt.X("date:T", title=None))
    band = base.mark_area(opacity=0.15, color=TEAL).encode(
        y=alt.Y("low:Q", title="bpm", scale=alt.Scale(zero=False)), y2="high:Q")
    pred = base.mark_line(color=TEAL, strokeDash=[6, 4], strokeWidth=2).encode(y="predicted:Q")
    obs = base.mark_line(color=NAVY, strokeWidth=2.5).encode(
        y="target:Q", tooltip=[alt.Tooltip("date:T"), alt.Tooltip("target:Q", format=".1f"),
                               alt.Tooltip("predicted:Q", format=".1f")])
    odd = base.mark_circle(size=90, color=CORAL).encode(y="target:Q").transform_filter(alt.datum.unusual)
    st.altair_chart((band + pred + obs + odd).properties(width="container", height=320))
    st.caption("Ligne pleine : observé. Pointillés : attendu. Zone claire : variation habituelle. Points rouges : jours hors zone.")

    gain = metrics.get("gain_pct")
    detail = f"Modèle : {metrics.get('modele_retenu', 'n/a')} | erreur moyenne {metrics.get('mae_model', float('nan')):.2f} bpm"
    if gain is not None:
        detail += f" | {gain:.1f} % de mieux qu'une moyenne glissante"
    message(detail + ". Repère pédagogique, sans valeur médicale.", "info")


def page_summary(udf):
    page_title("Ma synthèse", "Un résumé des 14 derniers jours, que vous choisissez de partager ou non.")
    if S.MODEL_PATH.exists() and S.METRICS_PATH.exists():
        model, metrics = get_model()
        full = add_predictions(udf, model, metrics.get("residual_std", 1.0), S.ALERT_K)
    else:
        full = udf.assign(unusual=False)
    last = full.tail(14)
    s = period_summary(last)
    c = st.columns(4)
    c[0].markdown(card("Fréquence au repos", f"{s['hr']:.1f}", "bpm", "14 jours"), unsafe_allow_html=True)
    c[1].markdown(card("Sommeil", f"{s['sleep']:.1f}", "h", "par nuit", "navy"), unsafe_allow_html=True)
    c[2].markdown(card("Pas", f"{s['steps']:,.0f}".replace(",", " "), "", "par jour", "ok"), unsafe_allow_html=True)
    c[3].markdown(card("Jours hors habitude", f"{s['unusual']}", f"/ {s['days']}", "repère pédagogique",
                       "warn" if s["unusual"] else "ok"), unsafe_allow_html=True)
    st.write("")
    table = last[["date", "target", "sleep", "steps", "stress"]].copy()
    table["date"] = table["date"].dt.strftime("%Y-%m-%d")
    table.columns = ["Date", "Fréquence au repos (bpm)", "Sommeil (h)", "Pas", "Stress"]
    st.dataframe(table, hide_index=True)
    share = st.checkbox("Je choisis de partager cette synthèse")
    if share:
        st.download_button("Télécharger la synthèse (CSV)", table.to_csv(index=False),
                           file_name="synthese_medicai.csv", mime="text/csv")
        message("Fichier préparé à votre demande. Données simulées, aucune valeur médicale.", "ok")
    else:
        message("Rien n'est partagé tant que vous ne cochez pas la case.", "info")


def load_replay():
    if REPLAY_PATH.exists():
        df = pd.read_csv(REPLAY_PATH)
    else:
        df = make_sensor_replay()
    df = df.reset_index(drop=True)
    df["mesure"] = df.index
    return df


def page_sensor():
    page_title("Capteur", "Démonstration de la chaîne de mesure, du capteur jusqu'au tableau de bord.")
    st.markdown(
        '<div class="mc-steps"><div class="mc-step">Capteur<small>bouton ou module</small></div><span class="mc-arrow">➜</span>'
        '<div class="mc-step">Port série<small>USB</small></div><span class="mc-arrow">➜</span>'
        '<div class="mc-step">Python<small>lecture et filtre</small></div><span class="mc-arrow">➜</span>'
        '<div class="mc-step">Tableau de bord<small>courbe en direct</small></div></div>', unsafe_allow_html=True)
    source = st.radio("Source du signal", ["Démonstration (sans matériel)", "Capteur branché (port série)"], horizontal=True)
    message("Signal simulé : démonstration technique, valeurs non médicales et non calibrées.", "warn")

    holder = st.empty()
    metric = st.empty()
    if st.button("Lancer la mesure"):
        if source.startswith("Démonstration"):
            df = load_replay()
            for i in range(8, len(df) + 1, 2):
                part = df.iloc[:i]
                holder.altair_chart(pulse_chart(part))
                metric.markdown(card("Signal actuel", f"{part['bpm'].iloc[-1]:.0f}", "bpm", "rejeu simulé", "navy"),
                                unsafe_allow_html=True)
                time.sleep(0.06)
        else:
            try:
                values = read_serial(S.SERIAL_PORT, S.SERIAL_BAUD, n=30)
                if not values:
                    raise RuntimeError("aucune mesure valide reçue")
                df = pd.DataFrame(values, columns=["bpm", "ir"]).reset_index(names="mesure")
                holder.altair_chart(pulse_chart(df))
                metric.markdown(card("Dernier signal", f"{df['bpm'].iloc[-1]:.0f}", "bpm", "capteur réel", "ok"),
                                unsafe_allow_html=True)
            except Exception as exc:
                message(f"Capteur indisponible ({exc}). Basculez sur la démonstration sans matériel.", "warn")


def main():
    inject_css()
    page, consent = sidebar()
    st.markdown(f'<div class="mc-banner">⚠ {S.DATA_LABEL}</div>', unsafe_allow_html=True)

    if page == "Accueil":
        page_home(consent)
    elif not consent:
        message("Cochez le consentement dans la barre latérale pour accéder à cette page.", "info")
    else:
        missing, df = get_data()
        if missing:
            message(f"Colonnes manquantes : {missing}. Adaptez config/settings.py.", "warn")
        else:
            user = st.sidebar.selectbox("Utilisateur simulé", sorted(df["user"].unique()))
            udf = df[df["user"] == user].reset_index(drop=True)
            if page == "Historique":
                page_history(udf)
            elif page == "Prédiction":
                page_prediction(udf)
            elif page == "Synthèse":
                page_summary(udf)
            else:
                page_sensor()
    st.markdown('<div class="mc-footer">MedicAI • Prototype pédagogique • Données simulées</div>', unsafe_allow_html=True)


main()
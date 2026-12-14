# MedicAI — Prototype pédagogique

Tableau de bord Streamlit qui compare une valeur observée à une valeur prédite à partir des habitudes d'une personne (données simulées).

**Limites :** aucun diagnostic, aucune prescription, aucune garantie de détection d'urgence. Prototype pédagogique, non validé cliniquement.

## Démarrage rapide (Sprint 0)
```bash
python -m venv .venv
# Windows : .venv\Scripts\activate     Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
python scripts/make_sample_data.py      # crée data/samples/sample_synthetic.csv
python scripts/train_model.py           # entraîne et affiche les métriques
pytest                                  # lance les tests
streamlit run app/streamlit_app.py      # lance le tableau de bord
```

## Organisation
- `config/settings.py` : noms des colonnes et paramètres (à adapter au jeu de données choisi).
- `src/medicai/` : chargement, préparation, modèle, règle d'écart, lecture capteur.
- `app/` : tableau de bord Streamlit.
- `arduino/` : sketch du capteur MAX30102.
- `docs/` : guide de conception, fiches de sprint, plan de tests, manuel d'utilisation.

Voir `docs/sprints/` pour le déroulé du Sprint 0 au Sprint 5.

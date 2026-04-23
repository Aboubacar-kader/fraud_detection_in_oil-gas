# PétroSentinel — Détection de fraude sur le transport de carburant

Application de surveillance et d'analyse des pertes de carburant lors du transport en pipeline, développée avec Streamlit et Plotly.

---

## Aperçu

PétroSentinel permet de détecter, quantifier et visualiser les pertes anormales de carburant entre les points de chargement et de livraison. Le système analyse les données de capteurs embarqués et classe chaque trajet selon un niveau d'alerte, permettant d'identifier rapidement les cas suspects de vol ou de manipulation.

**Période couverte :** 1er janvier – 31 mars 2024  
**Pipeline de référence :** P-07

---

## Fonctionnalités

| Page | Contenu |
|---|---|
| **Vue d'ensemble** | KPIs globaux, évolution mensuelle des pertes, répartition des alertes, top 10 trajets problématiques |
| **Trajets & Alertes** | Distribution des écarts, types d'anomalies, tableau filtrable avec export CSV |
| **Véhicules** | Performance de la flotte, top véhicules par valeur perdue, fiche technique |
| **Chauffeurs** | Heatmap alertes par chauffeur, ranking des pertes, tableau de performance |
| **Produits & Marché** | Prix de marché, impact financier par produit, pertes vs pertes techniques admises |
| **Mesures Capteur** | Timeline volume capteur en temps réel, carte GPS du trajet, mesures brutes |

### Filtres globaux
- **Niveau d'alerte** : CRITIQUE / ROUGE / ORANGE / JAUNE / NORMAL
- **Produit** : Pétrole brut, Diesel, Essence super, GPL, Kérosène

### Niveaux d'alerte

| Niveau | Couleur | Signification |
|---|---|---|
| NORMAL | 🟢 Vert | Aucune anomalie détectée |
| JAUNE | 🟡 Jaune | Écart léger, à surveiller |
| ORANGE | 🟠 Orange | Anomalie modérée |
| ROUGE | 🔴 Rouge | Perte significative |
| CRITIQUE | 🟣 Violet | Vol ou manipulation avérée — investigation requise |

---

## Structure du projet

```
fuel_fraud/
├── app.py                  # Point d'entrée Streamlit
├── requirements.txt        # Dépendances Python
├── data/
│   └── dataset_transport.xlsx   # Dataset (6 feuilles Excel)
└── modules/
    ├── __init__.py
    ├── loader.py           # Chargement et calcul des KPIs
    ├── charts.py           # Tous les graphiques Plotly
    └── style.py            # CSS, badges, helpers d'affichage
```

### Dataset — feuilles Excel

| Feuille | Description |
|---|---|
| `BILAN_LIVRAISON` | Bilan par trajet : volumes, pertes, niveau d'alerte |
| `TRAJETS` | Détail des trajets : dates, chauffeur, véhicule, itinéraire |
| `MESURES_CAPTEUR` | Relevés horodatés du capteur embarqué (volume, T°, pression, GPS) |
| `VÉHICULES` | Fiche technique de la flotte |
| `PRODUITS` | Référentiel produits avec prix de marché |
| `CHAUFFEURS` | Profil des chauffeurs avec score de fiabilité |

---

## Installation

**Prérequis :** Python 3.9+

```bash
# 1. Cloner le dépôt
git clone https://github.com/Aboubacar-kader/fraud_detection_in_oil-gas.git
cd fraud_detection_in_oil-gas

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
streamlit run app.py
```

L'application est accessible sur `http://localhost:8501`.

---

## Dépendances

| Package | Version minimale | Rôle |
|---|---|---|
| `streamlit` | 1.32.0 | Framework UI web |
| `pandas` | 2.0.0 | Manipulation des données |
| `numpy` | 1.24.0 | Calculs numériques |
| `plotly` | 5.18.0 | Graphiques interactifs |
| `openpyxl` | 3.1.0 | Lecture des fichiers Excel |

---

## Architecture technique

- **Chargement** : `st.cache_data` sur la fonction `charger()` — le dataset est lu une seule fois depuis `data/dataset_transport.xlsx` et mis en cache.
- **Filtrage** : les filtres globaux (niveau d'alerte, produit) s'appliquent sur `BILAN_LIVRAISON` et propagent sur tous les onglets via `bilan_f`.
- **Graphiques** : tous les charts sont isolés dans `modules/charts.py` avec une palette cohérente (`AMBER`, `ALERT_C`, `PRODUIT_C`).
- **Style** : le CSS est injecté via `modules/style.py` — fond crème `#FAF5ED`, accents ambre `#C77B22`, titres en Playfair Display.

---

## Auteur

**Aboubacar Kader BAMBA**  
[GitHub](https://github.com/Aboubacar-kader)

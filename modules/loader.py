"""modules/loader.py — Chargement et enrichissement du dataset."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import streamlit as st

XLSX = Path(__file__).parent.parent / "data" / "dataset_transport.xlsx"

COULEURS_ALERTE = {
    "NORMAL":   "#2A9D5C",
    "JAUNE":    "#E6A817",
    "ORANGE":   "#E07030",
    "ROUGE":    "#E63946",
    "CRITIQUE": "#7C3AED",
}
ORDRE_ALERTE = ["CRITIQUE", "ROUGE", "ORANGE", "JAUNE", "NORMAL"]


@st.cache_data(show_spinner=False)
def charger() -> dict[str, pd.DataFrame]:
    xl = pd.ExcelFile(XLSX)
    dfs = {sh: xl.parse(sh) for sh in xl.sheet_names}

    # Parse dates
    for df_key, col in [
        ("BILAN_LIVRAISON", "Date_trajet"),
        ("TRAJETS",         "Date_depart"),
        ("TRAJETS",         "Date_arrivee"),
    ]:
        dfs[df_key][col] = pd.to_datetime(dfs[df_key][col], format="%d/%m/%Y", errors="coerce")

    dfs["MESURES_CAPTEUR"]["Horodatage"] = pd.to_datetime(
        dfs["MESURES_CAPTEUR"]["Horodatage"], format="%d/%m/%Y %H:%M", errors="coerce"
    )
    return dfs


def kpis(bilan: pd.DataFrame) -> dict:
    tot_c   = bilan["Volume_charge_m3"].sum()
    tot_l   = bilan["Volume_livre_m3"].sum()
    perte_a = bilan["Perte_anormale_m3"].sum()
    val_p   = bilan["Valeur_perdue_USD"].sum()
    nb_inv  = (bilan["Flag_investigation"] == "OUI").sum()
    nb_crit = (bilan["Niveau_alerte"] == "CRITIQUE").sum()
    taux    = perte_a / tot_c * 100 if tot_c else 0
    return {
        "vol_charge":    tot_c,
        "vol_livre":     tot_l,
        "perte_anorm":   perte_a,
        "valeur_perdue": val_p,
        "taux_perte":    taux,
        "nb_invest":     nb_inv,
        "nb_critique":   nb_crit,
        "nb_trajets":    len(bilan),
    }

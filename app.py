"""
PétroSentinel — Détection de pertes sur transport de carburant
==============================================================
Interface chaude, professionnelle et élégante.

Lancer :
    cd petro_sentinel
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="PétroSentinel",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded",
)

from modules.loader import charger, kpis, COULEURS_ALERTE, ORDRE_ALERTE
from modules.style  import inject, badge, section, info
from modules import charts

inject()

# ──────────────────────────────────────────────────────────────────
# CHARGEMENT
# ──────────────────────────────────────────────────────────────────
with st.spinner("Chargement du dataset…"):
    DATA = charger()

bilan     = DATA["BILAN_LIVRAISON"]
trajets   = DATA["TRAJETS"]
mesures   = DATA["MESURES_CAPTEUR"]
vehicules = DATA["VÉHICULES"]
produits  = DATA["PRODUITS"]
chauffeurs= DATA["CHAUFFEURS"]
KPI       = kpis(bilan)


# ──────────────────────────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:16px 0 8px">
        <div style="font-family:'Georgia',serif;font-size:22px;font-weight:700;
                    color:#F5C97A;letter-spacing:-.3px;">🛢️ PétroSentinel</div>
        <div style="font-size:10px;color:#4A3A2A;font-weight:600;
                    text-transform:uppercase;letter-spacing:1.2px;margin-top:2px;">
            Détection · Transport · Analyse</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown('<p style="font-size:10px;color:#6A5A4A;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px">Navigation</p>', unsafe_allow_html=True)
    page = st.radio("Navigation", [
        "🏠  Vue d'ensemble",
        "🚨  Trajets & Alertes",
        "🚛  Véhicules",
        "👤  Chauffeurs",
        "🛢️  Produits & Marché",
        "📡  Mesures Capteur",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown('<p style="font-size:10px;color:#6A5A4A;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">Filtres globaux</p>', unsafe_allow_html=True)

    niveaux_choix = st.selectbox(
        "Niveau d'alerte",
        options=["Tous"] + ORDRE_ALERTE,
        key="filtre_alerte",
    )
    produits_choix = st.selectbox(
        "Produit",
        options=["Tous"] + sorted(bilan["Nom_produit"].unique()),
        key="filtre_produit",
    )

    st.markdown("---")
    # Mini KPIs sidebar
    st.markdown(f"""
    <div style="background:#252535;border-radius:10px;padding:14px;margin-top:4px">
      <div style="font-size:10px;color:#6A5A4A;font-weight:700;text-transform:uppercase;
                  letter-spacing:1px;margin-bottom:10px">Résumé global</div>
      <div style="display:flex;justify-content:space-between;margin-bottom:6px">
        <span style="font-size:12px;color:#8A7A6A">Trajets</span>
        <span style="font-size:13px;font-weight:600;color:#F5C97A">{KPI['nb_trajets']}</span>
      </div>
      <div style="display:flex;justify-content:space-between;margin-bottom:6px">
        <span style="font-size:12px;color:#8A7A6A">Pertes (m³)</span>
        <span style="font-size:13px;font-weight:600;color:#F5C97A">{KPI['perte_anorm']:,.1f}</span>
      </div>
      <div style="display:flex;justify-content:space-between;margin-bottom:6px">
        <span style="font-size:12px;color:#8A7A6A">Valeur perdue</span>
        <span style="font-size:13px;font-weight:600;color:#E07030">${KPI['valeur_perdue']:,.0f}</span>
      </div>
      <div style="display:flex;justify-content:space-between">
        <span style="font-size:12px;color:#8A7A6A">Critiques</span>
        <span style="font-size:13px;font-weight:600;color:#E63946">{KPI['nb_critique']}</span>
      </div>
    </div>
    """, unsafe_allow_html=True)


# Filtrage global appliqué
bilan_f = bilan.copy()
if niveaux_choix != "Tous":
    bilan_f = bilan_f[bilan_f["Niveau_alerte"] == niveaux_choix]
if produits_choix != "Tous":
    bilan_f = bilan_f[bilan_f["Nom_produit"] == produits_choix]


# ──────────────────────────────────────────────────────────────────
# PAGE 1 — VUE D'ENSEMBLE
# ──────────────────────────────────────────────────────────────────
if page == "🏠  Vue d'ensemble":
    st.markdown("# Vue d'ensemble")
    st.markdown(f"*{len(bilan_f)} trajets analysés · Données: 1 Jan – 31 Mar 2024 · Pipeline P-07*")
    st.markdown("---")

    # ── KPIs ─────────────────────────────────────────────────────
    k = kpis(bilan_f)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Volume chargé",   f"{k['vol_charge']:,.0f} m³")
    c2.metric("Volume livré",    f"{k['vol_livre']:,.0f} m³",
              delta=f"−{k['vol_charge']-k['vol_livre']:,.1f} m³", delta_color="inverse")
    c3.metric("Pertes anormales", f"{k['perte_anorm']:,.1f} m³",
              delta=f"{k['taux_perte']:.2f}% du volume", delta_color="inverse")
    c4.metric("Valeur perdue",   f"${k['valeur_perdue']:,.0f}",
              delta="USD total", delta_color="inverse")
    c5.metric("Alertes critiques", f"{k['nb_critique']}",
              delta=f"{k['nb_invest']} à investiguer", delta_color="inverse")

    st.markdown("---")

    # ── Ligne 1 : évolution + donut ──────────────────────────────
    col_l, col_r = st.columns([2.8, 1.2])
    with col_l:
        section("Évolution des pertes financières", "📈")
        st.plotly_chart(charts.line_evolution(bilan_f),
                        width='stretch', config={"displayModeBar": False})
    with col_r:
        section("Répartition des alertes", "🚦")
        st.plotly_chart(charts.donut_alertes(bilan_f),
                        width='stretch', config={"displayModeBar": False})
        # Décompte
        for niv in ORDRE_ALERTE:
            n = int((bilan_f["Niveau_alerte"] == niv).sum())
            if n:
                st.markdown(
                    f'{badge(niv)}&nbsp;&nbsp;<span style="font-size:13px;font-weight:500">'
                    f'{n} trajet{"s" if n>1 else ""}</span>',
                    unsafe_allow_html=True,
                )

    st.markdown("---")

    # ── Ligne 2 : pertes produit + scatter ───────────────────────
    col_a, col_b = st.columns(2)
    with col_a:
        section("Valeur perdue par produit (USD)", "🛢️")
        st.plotly_chart(charts.bar_pertes_produit(bilan_f),
                        width='stretch', config={"displayModeBar": False})
    with col_b:
        section("Volume chargé vs livré (par trajet)", "⚖️")
        st.plotly_chart(charts.scatter_charge_livre(bilan_f),
                        width='stretch', config={"displayModeBar": False})

    st.markdown("---")

    # ── Top 5 trajets problématiques ─────────────────────────────
    section("Top 10 — trajets avec pertes les plus élevées", "⛔")
    top10 = (bilan_f.nlargest(10, "Valeur_perdue_USD")
             [["ID_trajet","Nom_produit","Date_trajet","Point_chargement",
               "Point_livraison","Volume_charge_m3","Volume_livre_m3",
               "Perte_anormale_m3","Pct_ecart_anormal","Valeur_perdue_USD","Niveau_alerte"]]
             .copy())
    top10["Date_trajet"]    = top10["Date_trajet"].dt.strftime("%d/%m/%Y")
    top10["Pct_ecart_anormal"] = top10["Pct_ecart_anormal"].map("{:.2f}%".format)
    top10["Valeur_perdue_USD"] = top10["Valeur_perdue_USD"].map("${:,.2f}".format)
    top10["Alerte"] = top10["Niveau_alerte"].apply(lambda v: badge(v))
    top10 = top10.drop(columns=["Niveau_alerte"])
    top10 = top10.rename(columns={
        "ID_trajet":"Trajet","Nom_produit":"Produit","Date_trajet":"Date",
        "Point_chargement":"Chargement","Point_livraison":"Livraison",
        "Volume_charge_m3":"Chargé (m³)","Volume_livre_m3":"Livré (m³)",
        "Perte_anormale_m3":"Perte (m³)","Pct_ecart_anormal":"Écart",
        "Valeur_perdue_USD":"Valeur perdue",
    })
    st.write(top10.to_html(escape=False, index=False,
        classes="dataframe", border=0,
        table_id="top10"),
        unsafe_allow_html=True)
    st.markdown("""<style>
    #top10{width:100%;border-collapse:collapse;font-family:'DM Sans',sans-serif;font-size:12px}
    #top10 th{background:#1A1A2E;color:white;padding:10px 12px;text-align:left;
              font-weight:600;letter-spacing:.3px}
    #top10 td{padding:9px 12px;border-bottom:1px solid #EDE3D0;color:#1A1A2E}
    #top10 tr:hover td{background:#FAF0E0}
    </style>""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────
# PAGE 2 — TRAJETS & ALERTES
# ──────────────────────────────────────────────────────────────────
elif page == "🚨  Trajets & Alertes":
    st.markdown("# Trajets & Alertes")
    st.markdown("---")

    col1, col2 = st.columns([1.6, 1])
    with col1:
        section("Distribution des écarts anormaux", "📊")
        st.plotly_chart(charts.hist_ecarts(bilan_f),
                        width='stretch', config={"displayModeBar": False})
    with col2:
        section("Répartition par type d'anomalie", "🔍")
        anom_c = bilan_f["Type_anomalie_reelle"].value_counts()
        labels_fr = {
            "normal": "Normal", "vol_simple": "Vol simple",
            "manipulation": "Manipulation capteur", "vol_tendanciel": "Vol tendanciel"
        }
        colors_anom = {
            "normal": "#2A9D5C", "vol_simple": "#E6A817",
            "manipulation": "#7C3AED", "vol_tendanciel": "#E63946"
        }
        import plotly.graph_objects as go
        fig_anom = go.Figure(go.Bar(
            x=[labels_fr.get(k,k) for k in anom_c.index],
            y=anom_c.values,
            marker=dict(color=[colors_anom.get(k,"#C77B22") for k in anom_c.index],
                        line=dict(color="white",width=1)),
            text=anom_c.values, textposition="outside",
        ))
        fig_anom.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0,r=0,t=10,b=0), height=256,
            font=dict(family="DM Sans, sans-serif", size=12),
            xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#EDE3D0"),
        )
        st.plotly_chart(fig_anom, width='stretch', config={"displayModeBar": False})

    st.markdown("---")
    section("Tableau complet des trajets", "📋")

    # Filtres rapides
    f1, f2, f3 = st.columns(3)
    with f1:
        filt_niv = st.selectbox("Niveau d'alerte", ["Tous"] + ORDRE_ALERTE, key="t_niv")
    with f2:
        filt_flag = st.selectbox("Investigation requise", ["Tous", "OUI", "NON"], key="t_flag")
    with f3:
        filt_anom = st.selectbox(
            "Type anomalie",
            options=["Tous"] + list(bilan_f["Type_anomalie_reelle"].unique()),
            key="t_anom",
        )

    df_show = bilan_f.copy()
    if filt_niv != "Tous":
        df_show = df_show[df_show["Niveau_alerte"] == filt_niv]
    if filt_flag != "Tous":
        df_show = df_show[df_show["Flag_investigation"] == filt_flag]
    if filt_anom != "Tous":
        df_show = df_show[df_show["Type_anomalie_reelle"] == filt_anom]

    display = df_show[[
        "ID_trajet","Nom_produit","Date_trajet","Point_chargement","Point_livraison",
        "Volume_charge_m3","Volume_livre_m3","Perte_anormale_m3",
        "Pct_ecart_anormal","Valeur_perdue_USD","Niveau_alerte","Flag_investigation"
    ]].copy()
    display["Date_trajet"] = display["Date_trajet"].dt.strftime("%d/%m/%Y")
    display["Pct_ecart_anormal"] = display["Pct_ecart_anormal"].map("{:.3f}".format)
    display["Valeur_perdue_USD"] = display["Valeur_perdue_USD"].map("${:,.2f}".format)
    display = display.rename(columns={
        "ID_trajet":"Trajet","Nom_produit":"Produit","Date_trajet":"Date",
        "Point_chargement":"Chargement","Point_livraison":"Livraison",
        "Volume_charge_m3":"Chargé","Volume_livre_m3":"Livré",
        "Perte_anormale_m3":"Perte m³","Pct_ecart_anormal":"Écart %",
        "Valeur_perdue_USD":"Valeur","Niveau_alerte":"Alerte","Flag_investigation":"Invest.",
    })

    ALERTE_CSS = {
        "NORMAL": "background:#E8F8F0", "JAUNE": "background:#FFFAED",
        "ORANGE": "background:#FFF4EC", "ROUGE": "background:#FFF0EF",
        "CRITIQUE": "background:#F0ECFF",
    }

    def color_alerte(val):
        return ALERTE_CSS.get(val, "")

    styled = display.style.map(color_alerte, subset=["Alerte"])
    st.dataframe(styled, width='stretch', height=460, hide_index=True)

    csv = df_show.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Exporter CSV", csv, "trajets_alertes.csv", "text/csv")


# ──────────────────────────────────────────────────────────────────
# PAGE 3 — VÉHICULES
# ──────────────────────────────────────────────────────────────────
elif page == "🚛  Véhicules":
    st.markdown("# Véhicules")
    st.markdown("---")

    # Merge bilan + véhicules
    veh_perf = (bilan_f.groupby("ID_vehicule")
                .agg(trajets=("ID_trajet","count"),
                     val_perdue=("Valeur_perdue_USD","sum"),
                     perte_m3=("Perte_anormale_m3","sum"),
                     nb_crit=("Niveau_alerte",lambda x:(x=="CRITIQUE").sum()))
                .reset_index())
    veh_full = vehicules.merge(veh_perf, on="ID_vehicule", how="left").fillna(0)
    veh_full["val_perdue"] = veh_full["val_perdue"].astype(float)

    # KPIs rapides
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Flotte totale",         f"{len(vehicules)} véhicules")
    k2.metric("Capacité totale",       f"{vehicules['Capacite_m3'].sum():,} m³")
    k3.metric("Véhicules GPS",         f"{(vehicules['Equipement_GPS']=='Oui').sum()}")
    k4.metric("Véhicule plus risqué",
              veh_full.nlargest(1,"val_perdue")["ID_vehicule"].values[0])

    st.markdown("---")

    col_l, col_r = st.columns([1.3, 1])
    with col_l:
        section("Top véhicules — valeur perdue (USD)", "📊")
        st.plotly_chart(charts.bar_vehicules(bilan_f),
                        width='stretch', config={"displayModeBar": False})
    with col_r:
        section("Fiche flotte", "🚛")
        df_veh_display = veh_full[[
            "ID_vehicule","Marque","Modele","Capacite_m3",
            "Annee_fab","Equipement_GPS","Type_capteur","Etat",
            "trajets","val_perdue","nb_crit"
        ]].copy()
        df_veh_display["val_perdue"] = df_veh_display["val_perdue"].map("${:,.0f}".format)
        df_veh_display["trajets"] = df_veh_display["trajets"].astype(int)
        df_veh_display["nb_crit"] = df_veh_display["nb_crit"].astype(int)
        df_veh_display = df_veh_display.rename(columns={
            "ID_vehicule":"ID","Capacite_m3":"Cap. m³","Annee_fab":"Année",
            "Equipement_GPS":"GPS","Type_capteur":"Capteur",
            "trajets":"Trajets","val_perdue":"Perdu USD","nb_crit":"Critiques"
        })
        st.dataframe(df_veh_display, width='stretch', height=380, hide_index=True)


# ──────────────────────────────────────────────────────────────────
# PAGE 4 — CHAUFFEURS
# ──────────────────────────────────────────────────────────────────
elif page == "👤  Chauffeurs":
    st.markdown("# Chauffeurs")
    st.markdown("---")

    # Merge: bilan → trajets → chauffeur
    bilan_ch = bilan_f.merge(
        trajets[["ID_trajet","ID_chauffeur"]], on="ID_trajet", how="left"
    ).merge(
        chauffeurs[["ID_chauffeur","Prenom","Nom","Score_fiabilite_/100",
                    "Nb_incidents_declares","Annees_experience"]],
        on="ID_chauffeur", how="left"
    )
    bilan_ch["Chauffeur"] = bilan_ch["Prenom"].fillna("") + " " + bilan_ch["Nom"].fillna("")

    perf_ch = (bilan_ch.groupby(["ID_chauffeur","Chauffeur","Score_fiabilite_/100",
                                   "Nb_incidents_declares","Annees_experience"])
               .agg(trajets=("ID_trajet","count"),
                    val_perdue=("Valeur_perdue_USD","sum"),
                    perte_m3=("Perte_anormale_m3","sum"),
                    nb_crit=("Niveau_alerte",lambda x:(x=="CRITIQUE").sum()))
               .reset_index().sort_values("val_perdue", ascending=False))

    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Chauffeurs actifs",      f"{(chauffeurs['Statut']=='Actif').sum()}")
    k2.metric("Score moyen fiabilité",  f"{chauffeurs['Score_fiabilite_/100'].mean():.0f}/100")
    k3.metric("Plus à risque",          perf_ch["Chauffeur"].values[0] if len(perf_ch) else "—")
    k4.metric("Incidents déclarés",     f"{chauffeurs['Nb_incidents_declares'].sum()}")

    st.markdown("---")

    col_l, col_r = st.columns([1.4, 1])
    with col_l:
        section("Heatmap alertes par chauffeur", "🌡️")
        st.plotly_chart(charts.heatmap_chauffeurs(bilan_f, chauffeurs),
                        width='stretch', config={"displayModeBar": False})
    with col_r:
        section("Ranking — valeur perdue / chauffeur", "📊")
        import plotly.graph_objects as go
        top_ch = perf_ch.head(10).sort_values("val_perdue")
        fig_ch = go.Figure(go.Bar(
            y=top_ch["Chauffeur"], x=top_ch["val_perdue"], orientation="h",
            marker=dict(color="#C77B22", line=dict(color="white",width=1)),
            text=[f"${v:,.0f}" for v in top_ch["val_perdue"]],
            textposition="outside", textfont=dict(size=10),
        ))
        fig_ch.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0,r=60,t=10,b=0), height=320,
            font=dict(family="DM Sans",size=11),
            xaxis=dict(showgrid=True, gridcolor="#EDE3D0",
                       tickprefix="$", tickformat=",.0f"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig_ch, width='stretch', config={"displayModeBar": False})

    st.markdown("---")
    section("Tableau de performance des chauffeurs", "📋")
    display_ch = perf_ch[[
        "Chauffeur","Score_fiabilite_/100","Annees_experience",
        "Nb_incidents_declares","trajets","val_perdue","perte_m3","nb_crit"
    ]].copy()
    display_ch["val_perdue"] = display_ch["val_perdue"].map("${:,.2f}".format)
    display_ch["perte_m3"]   = display_ch["perte_m3"].map("{:.2f}".format)
    display_ch = display_ch.rename(columns={
        "Score_fiabilite_/100":"Score /100","Annees_experience":"Expérience (ans)",
        "Nb_incidents_declares":"Incidents","trajets":"Trajets",
        "val_perdue":"Valeur perdue","perte_m3":"Perte (m³)","nb_crit":"Critiques",
    })
    st.dataframe(display_ch, width='stretch', height=380, hide_index=True)


# ──────────────────────────────────────────────────────────────────
# PAGE 5 — PRODUITS & MARCHÉ
# ──────────────────────────────────────────────────────────────────
elif page == "🛢️  Produits & Marché":
    st.markdown("# Produits & Marché")
    st.markdown("---")

    col_a, col_b, col_c, col_d, col_e = st.columns(5)
    for col, (_, row) in zip([col_a,col_b,col_c,col_d,col_e], produits.iterrows()):
        col.metric(
            row["Nom_produit"],
            f"${row['Prix_marche_USD_m3']}/m³",
            delta=f"{row['Perte_technique_pct']}% perte tech.",
            delta_color="inverse",
        )

    st.markdown("---")

    col_l, col_r = st.columns(2)
    with col_l:
        section("Impact financier par produit (USD perdus)", "💰")
        st.plotly_chart(charts.bar_produits_finance(produits, bilan_f),
                        width='stretch', config={"displayModeBar": False})
    with col_r:
        section("Pertes par produit vs perte technique admise", "📉")
        agg_pr = bilan_f.groupby("Nom_produit").agg(
            perte_anom=("Perte_anormale_m3","sum"),
            perte_tech=("Perte_technique_admise_m3","sum"),
            vol_c=("Volume_charge_m3","sum"),
        ).reset_index()
        import plotly.graph_objects as go
        fig_pr = go.Figure()
        fig_pr.add_trace(go.Bar(name="Perte technique admise",
            x=agg_pr["Nom_produit"], y=agg_pr["perte_tech"],
            marker=dict(color="#A8C5B5")))
        fig_pr.add_trace(go.Bar(name="Perte anormale",
            x=agg_pr["Nom_produit"], y=agg_pr["perte_anom"],
            marker=dict(color="#E63946")))
        fig_pr.update_layout(
            barmode="stack", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0,r=0,t=10,b=0), height=300,
            font=dict(family="DM Sans",size=11),
            xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#EDE3D0",
                                                    title="Volume (m³)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_pr, width='stretch', config={"displayModeBar": False})

    st.markdown("---")
    section("Fiche produits — référentiel marché", "📋")
    pr_display = produits[[
        "ID_produit","Nom_produit","Categorie","Prix_marche_USD_m3",
        "Prix_marche_USD_L","Perte_technique_pct","Densite_kg_m3"
    ]].copy()
    pr_display["Prix_marche_USD_m3"] = pr_display["Prix_marche_USD_m3"].map("${:,.2f}".format)
    pr_display["Prix_marche_USD_L"]  = pr_display["Prix_marche_USD_L"].map("${:.4f}".format)
    pr_display["Perte_technique_pct"] = pr_display["Perte_technique_pct"].map("{:.2f}%".format)
    pr_display = pr_display.rename(columns={
        "ID_produit":"ID","Nom_produit":"Produit","Prix_marche_USD_m3":"Prix/m³",
        "Prix_marche_USD_L":"Prix/L","Perte_technique_pct":"Perte tech.",
        "Densite_kg_m3":"Densité (kg/m³)",
    })
    st.dataframe(pr_display, width='stretch', height=220, hide_index=True)


# ──────────────────────────────────────────────────────────────────
# PAGE 6 — MESURES CAPTEUR
# ──────────────────────────────────────────────────────────────────
elif page == "📡  Mesures Capteur":
    st.markdown("# Mesures Capteur en Temps Réel")
    st.markdown("---")

    # Filtre: anomalies ou tous
    col_sel1, col_sel2 = st.columns([1.5, 1])
    with col_sel1:
        liste_trajets = bilan_f["ID_trajet"].tolist()
        id_sel = st.selectbox("Sélectionner un trajet", liste_trajets, key="sel_trajet")
    with col_sel2:
        only_anom = st.toggle("Afficher seulement les trajets avec anomalie", value=True)
        if only_anom:
            liste_trajets = bilan_f[bilan_f["Flag_investigation"]=="OUI"]["ID_trajet"].tolist()
            id_sel = st.selectbox("Trajet avec anomalie", liste_trajets, key="sel_anom")

    # Info trajet sélectionné
    row_b = bilan_f[bilan_f["ID_trajet"] == id_sel]
    row_t = trajets[trajets["ID_trajet"] == id_sel]

    if not row_b.empty:
        rb = row_b.iloc[0]
        rt = row_t.iloc[0] if not row_t.empty else None

        c1,c2,c3,c4,c5 = st.columns(5)
        c1.metric("Produit",         rb["Nom_produit"])
        c2.metric("Volume chargé",   f"{rb['Volume_charge_m3']:.2f} m³")
        c3.metric("Volume livré",    f"{rb['Volume_livre_m3']:.2f} m³")
        c4.metric("Perte anormale",  f"{rb['Perte_anormale_m3']:.3f} m³")
        c5.metric("Valeur perdue",   f"${rb['Valeur_perdue_USD']:,.2f}")

        info(f"<strong>Trajet {id_sel}</strong> · {rb['Point_chargement']} → {rb['Point_livraison']}"
             f" · {rb['Date_trajet'].strftime('%d/%m/%Y') if hasattr(rb['Date_trajet'],'strftime') else rb['Date_trajet']}"
             f" · Niveau : {rb['Niveau_alerte']} · Anomalie : {rb['Type_anomalie_reelle']}")

        st.markdown("---")

        # Timeline + carte
        col_tl, col_mp = st.columns([1.5, 1])
        with col_tl:
            section("Timeline volume capteur", "📡")
            st.plotly_chart(
                charts.timeline_capteur(mesures, id_sel,
                                        rb["Volume_charge_m3"], rb["Volume_livre_m3"]),
                width='stretch', config={"displayModeBar": False}
            )
        with col_mp:
            section("Trajet GPS", "🗺️")
            fig_map = charts.map_trajet(mesures, id_sel)
            if fig_map:
                st.plotly_chart(fig_map, width='stretch', config={"displayModeBar": False})
            else:
                st.info("Données GPS non disponibles pour ce trajet.")

        st.markdown("---")

        # Tableau mesures brutes
        section("Mesures brutes du capteur", "🔢")
        df_mes = mesures[mesures["ID_trajet"] == id_sel].sort_values("Horodatage")[[
            "Horodatage","Progression_trajet_%","Volume_capteur_m3",
            "Pct_remplissage","Temperature_C","Pression_bar",
            "Vitesse_kmh","Statut_capteur","Alerte_locale"
        ]].copy()
        df_mes["Horodatage"] = df_mes["Horodatage"].dt.strftime("%d/%m/%Y %H:%M")
        df_mes["Volume_capteur_m3"] = df_mes["Volume_capteur_m3"].map("{:.3f}".format)
        df_mes["Pct_remplissage"]   = df_mes["Pct_remplissage"].map("{:.2f}%".format)

        def color_statut(val):
            if val == "SUSPECT": return "background:#FFF4EC;color:#7A3000"
            if val == "OK": return "background:#E8F8F0;color:#1A5C3A"
            return ""
        def color_alerte_locale(val):
            if val != "Aucune": return "background:#FFF0EF;color:#7A0010;font-weight:600"
            return ""

        styled_mes = df_mes.style.map(color_statut, subset=["Statut_capteur"]) \
                                  .map(color_alerte_locale, subset=["Alerte_locale"])
        st.dataframe(styled_mes, width='stretch', height=360, hide_index=True)

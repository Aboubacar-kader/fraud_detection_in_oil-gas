"""modules/charts.py — Tous les graphiques Plotly avec palette chaude."""
from __future__ import annotations
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# ── Palette ───────────────────────────────────────────────────────
BG      = "rgba(0,0,0,0)"
GRID    = "#EDE3D0"
TEXT    = "#1A1A2E"
AMBER   = ["#C77B22", "#D4920A", "#E8B04A", "#F5D08A", "#FEF3C7"]
ALERT_C = {"NORMAL":"#2A9D5C","JAUNE":"#E6A817","ORANGE":"#E07030","ROUGE":"#E63946","CRITIQUE":"#7C3AED"}
PRODUIT_C = {"Pétrole brut":"#8B4513","Diesel (Gas-oil)":"#C77B22","Essence super":"#D4920A",
              "GPL (Gaz liquéfié)":"#6B8E5A","Kérosène (Jet A-1)":"#5B6FA8"}

LAYOUT = dict(
    paper_bgcolor=BG, plot_bgcolor=BG,
    font=dict(family="DM Sans, sans-serif", color=TEXT, size=12),
    margin=dict(l=0, r=0, t=36, b=0),
    legend=dict(font=dict(size=11), bgcolor="rgba(255,255,255,0.8)",
                bordercolor="#E0D4C0", borderwidth=1),
)


def _fig(**kw) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(**LAYOUT, **kw)
    return fig


# ──────────────────────────────────────────────────────────────────
# 1. Donut alertes
# ──────────────────────────────────────────────────────────────────
def donut_alertes(bilan: pd.DataFrame) -> go.Figure:
    ordre = ["CRITIQUE", "ROUGE", "ORANGE", "JAUNE", "NORMAL"]
    dist  = bilan["Niveau_alerte"].value_counts().reindex(ordre).dropna()
    fig = go.Figure(go.Pie(
        labels=dist.index, values=dist.values, hole=.58,
        marker=dict(colors=[ALERT_C[n] for n in dist.index],
                    line=dict(color="white", width=2)),
        textfont=dict(size=11, family="DM Sans"),
        hovertemplate="<b>%{label}</b><br>%{value} trajets (%{percent})<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, height=260,
                      annotations=[dict(text="<b>Alertes</b>", x=.5, y=.5,
                                        font=dict(size=14, color=TEXT), showarrow=False)])
    return fig


# ──────────────────────────────────────────────────────────────────
# 2. Pertes par produit
# ──────────────────────────────────────────────────────────────────
def bar_pertes_produit(bilan: pd.DataFrame) -> go.Figure:
    agg = (bilan.groupby("Nom_produit")
           .agg(perte_m3=("Perte_anormale_m3","sum"),
                valeur=("Valeur_perdue_USD","sum"),
                trajets=("ID_trajet","count"))
           .sort_values("valeur", ascending=True).reset_index())

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=agg["Nom_produit"], x=agg["valeur"],
        orientation="h",
        marker=dict(color=[PRODUIT_C.get(p, AMBER[0]) for p in agg["Nom_produit"]],
                    line=dict(color="white", width=1)),
        text=[f"${v:,.0f}" for v in agg["valeur"]],
        textposition="outside", textfont=dict(size=11),
        hovertemplate="<b>%{y}</b><br>Valeur perdue : $%{x:,.2f}<br><extra></extra>",
        customdata=agg[["perte_m3","trajets"]].values,
    ))
    fig.update_layout(**LAYOUT, height=280,
                      xaxis=dict(showgrid=True, gridcolor=GRID, tickprefix="$", tickformat=",.0f"),
                      yaxis=dict(showgrid=False))
    return fig


# ──────────────────────────────────────────────────────────────────
# 3. Évolution temporelle des pertes
# ──────────────────────────────────────────────────────────────────
def line_evolution(bilan: pd.DataFrame) -> go.Figure:
    df = bilan.dropna(subset=["Date_trajet"]).copy()
    df["mois"] = df["Date_trajet"].dt.to_period("M").astype(str)
    agg = (df.groupby("mois")
             .agg(val_perdue=("Valeur_perdue_USD","sum"),
                  n_crit=("Niveau_alerte", lambda x:(x=="CRITIQUE").sum()))
             .reset_index())

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=agg["mois"], y=agg["val_perdue"],
        mode="lines+markers",
        line=dict(color="#C77B22", width=2.5, shape="spline"),
        marker=dict(color="#C77B22", size=8, line=dict(color="white",width=2)),
        fill="tozeroy", fillcolor="rgba(199,123,34,0.10)",
        name="Valeur perdue (USD)",
        hovertemplate="<b>%{x}</b><br>$%{y:,.2f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=agg["mois"], y=agg["n_crit"],
        yaxis="y2", name="Alertes critiques",
        marker=dict(color="rgba(124,58,237,0.25)", line=dict(color="#7C3AED",width=1)),
        hovertemplate="%{y} alertes critiques<extra></extra>",
    ))
    layout = {k: v for k, v in LAYOUT.items() if k != "legend"}
    fig.update_layout(**layout, height=300,
        yaxis=dict(showgrid=True, gridcolor=GRID, tickprefix="$", tickformat=",.0f",
                   title="Valeur perdue (USD)"),
        yaxis2=dict(overlaying="y", side="right", showgrid=False,
                    title="Nb alertes critiques"),
        xaxis=dict(showgrid=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 4. Scatter volume chargé vs livré
# ──────────────────────────────────────────────────────────────────
def scatter_charge_livre(bilan: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for niv in ["NORMAL","JAUNE","ORANGE","ROUGE","CRITIQUE"]:
        sub = bilan[bilan["Niveau_alerte"] == niv]
        if sub.empty: continue
        fig.add_trace(go.Scatter(
            x=sub["Volume_charge_m3"], y=sub["Volume_livre_m3"],
            mode="markers",
            name=niv,
            marker=dict(color=ALERT_C[niv], size=8, opacity=.75,
                        line=dict(color="white",width=1)),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Chargé : %{x:.2f} m³ · Livré : %{y:.2f} m³<br>"
                "Perte : $%{customdata[1]:,.2f}<extra></extra>"
            ),
            customdata=sub[["ID_trajet","Valeur_perdue_USD"]].values,
        ))
    # Ligne parfaite
    mx = bilan["Volume_charge_m3"].max() * 1.05
    fig.add_trace(go.Scatter(x=[0,mx], y=[0,mx], mode="lines",
        line=dict(color="#C8B89A", dash="dash", width=1.5),
        name="Aucune perte", showlegend=True))
    fig.update_layout(**LAYOUT, height=340,
        xaxis=dict(title="Volume chargé (m³)", showgrid=True, gridcolor=GRID),
        yaxis=dict(title="Volume livré (m³)", showgrid=True, gridcolor=GRID),
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 5. Top véhicules par pertes
# ──────────────────────────────────────────────────────────────────
def bar_vehicules(bilan: pd.DataFrame, n: int = 10) -> go.Figure:
    agg = (bilan.groupby("ID_vehicule")
           .agg(val=("Valeur_perdue_USD","sum"), n=("ID_trajet","count"))
           .nlargest(n, "val").sort_values("val").reset_index())

    colors = [AMBER[min(i, len(AMBER)-1)] for i in range(len(agg))]
    fig = go.Figure(go.Bar(
        y=agg["ID_vehicule"], x=agg["val"], orientation="h",
        marker=dict(color=colors, line=dict(color="white",width=1)),
        text=[f"${v:,.0f}" for v in agg["val"]],
        textposition="outside", textfont=dict(size=11),
        hovertemplate="<b>%{y}</b><br>$%{x:,.2f} perdus<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, height=320,
        xaxis=dict(showgrid=True, gridcolor=GRID, tickprefix="$", tickformat=",.0f"),
        yaxis=dict(showgrid=False),
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 6. Heatmap chauffeur × anomalie
# ──────────────────────────────────────────────────────────────────
def heatmap_chauffeurs(bilan: pd.DataFrame, chauffeurs: pd.DataFrame) -> go.Figure:
    merged = bilan.merge(
        chauffeurs[["ID_chauffeur","Prenom","Nom"]],
        left_on="ID_vehicule", right_on="ID_chauffeur", how="left"
    )
    merged["Chauffeur"] = merged["Prenom"].fillna("") + " " + merged["Nom"].fillna("")
    merged["Chauffeur"] = merged["Chauffeur"].str.strip()

    pivot = (merged.groupby(["Chauffeur","Niveau_alerte"])
             .size().unstack(fill_value=0)
             .reindex(columns=["CRITIQUE","ROUGE","ORANGE","JAUNE","NORMAL"], fill_value=0))

    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns, y=pivot.index,
        colorscale=[[0,"#FAF5ED"],[0.3,"#F5D08A"],[0.6,"#E07030"],[1,"#7C3AED"]],
        hovertemplate="<b>%{y}</b> — %{x}<br>%{z} trajets<extra></extra>",
        showscale=True, colorbar=dict(thickness=12, len=.8),
    ))
    fig.update_layout(**LAYOUT, height=340,
        xaxis=dict(side="top"),
        yaxis=dict(autorange="reversed"),
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 7. Timeline capteur (1 trajet)
# ──────────────────────────────────────────────────────────────────
def timeline_capteur(mesures: pd.DataFrame, id_trajet: str,
                     vol_charge: float, vol_livre: float) -> go.Figure:
    df = mesures[mesures["ID_trajet"] == id_trajet].sort_values("Horodatage")
    if df.empty:
        fig = _fig(height=260)
        fig.add_annotation(text="Aucune mesure disponible", showarrow=False,
                           font=dict(size=14, color="#8A7A66"))
        return fig

    fig = go.Figure()
    # Zone anomalie (baisse)
    alerts = df[df["Alerte_locale"] != "Aucune"]
    for _, row in alerts.iterrows():
        fig.add_vline(x=row["Horodatage"], line=dict(color="#E63946", dash="dot", width=1.5))

    fig.add_trace(go.Scatter(
        x=df["Horodatage"], y=df["Volume_capteur_m3"],
        mode="lines+markers",
        line=dict(color="#C77B22", width=2.5, shape="spline"),
        marker=dict(
            color=[ALERT_C["ROUGE"] if a != "Aucune" else "#C77B22" for a in df["Alerte_locale"]],
            size=[10 if a != "Aucune" else 6 for a in df["Alerte_locale"]],
            line=dict(color="white", width=1.5),
        ),
        fill="tozeroy", fillcolor="rgba(199,123,34,0.08)",
        hovertemplate="<b>%{x|%d/%m %H:%M}</b><br>Volume : %{y:.3f} m³<extra></extra>",
        name="Volume capteur",
    ))
    # Ligne volume livré
    fig.add_hline(y=vol_livre, line=dict(color="#E63946", dash="dash", width=1.5),
                  annotation_text=f"Livré : {vol_livre:.2f} m³",
                  annotation_position="right")
    fig.add_hline(y=vol_charge, line=dict(color="#2A9D5C", dash="dot", width=1.5),
                  annotation_text=f"Chargé : {vol_charge:.2f} m³",
                  annotation_position="right")

    fig.update_layout(**LAYOUT, height=300,
        xaxis=dict(showgrid=False, title="Horodatage"),
        yaxis=dict(showgrid=True, gridcolor=GRID, title="Volume (m³)"),
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 8. Distribution écarts (histogramme)
# ──────────────────────────────────────────────────────────────────
def hist_ecarts(bilan: pd.DataFrame) -> go.Figure:
    fig = go.Figure(go.Histogram(
        x=bilan["Pct_ecart_anormal"],
        nbinsx=30,
        marker=dict(
            color=bilan["Pct_ecart_anormal"].apply(
                lambda v: "#E63946" if v > 10 else "#E07030" if v > 5
                          else "#E6A817" if v > 2 else "#2A9D5C"),
            line=dict(color="white", width=.5),
        ),
        hovertemplate="Écart : %{x:.1f}%<br>Trajets : %{y}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, height=260,
        xaxis=dict(title="Écart anormal (%)", showgrid=False),
        yaxis=dict(title="Nombre de trajets", showgrid=True, gridcolor=GRID),
        bargap=.08,
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 9. Carte GPS (mesures)
# ──────────────────────────────────────────────────────────────────
def map_trajet(mesures: pd.DataFrame, id_trajet: str) -> go.Figure:
    df = mesures[mesures["ID_trajet"] == id_trajet].sort_values("Horodatage")
    if df.empty or df["Latitude"].isna().all():
        return None

    fig = go.Figure()
    fig.add_trace(go.Scattermapbox(
        lat=df["Latitude"], lon=df["Longitude"],
        mode="lines+markers",
        line=dict(color="#C77B22", width=3),
        marker=dict(
            size=[12 if a != "Aucune" else 7 for a in df["Alerte_locale"]],
            color=[ALERT_C["ROUGE"] if a != "Aucune" else "#C77B22" for a in df["Alerte_locale"]],
        ),
        text=df["Horodatage"].dt.strftime("%H:%M"),
        hovertemplate="%{text} — Vol: %{customdata[0]:.2f} m³<extra></extra>",
        customdata=df[["Volume_capteur_m3"]].values,
    ))
    fig.update_layout(
        mapbox=dict(style="carto-positron",
                    center=dict(lat=df["Latitude"].mean(), lon=df["Longitude"].mean()),
                    zoom=6),
        margin=dict(l=0, r=0, t=0, b=0), height=300,
        paper_bgcolor=BG,
    )
    return fig


# ──────────────────────────────────────────────────────────────────
# 10. Bar produits — impact financier
# ──────────────────────────────────────────────────────────────────
def bar_produits_finance(produits: pd.DataFrame, bilan: pd.DataFrame) -> go.Figure:
    agg = bilan.groupby("Nom_produit").agg(
        pertes_usd=("Valeur_perdue_USD","sum"),
        pertes_m3=("Perte_anormale_m3","sum"),
    ).reset_index()
    agg = agg.merge(produits[["Nom_produit","Prix_marche_USD_m3"]], on="Nom_produit", how="left")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Pertes (USD)",
        x=agg["Nom_produit"], y=agg["pertes_usd"],
        marker=dict(color=[PRODUIT_C.get(p, AMBER[0]) for p in agg["Nom_produit"]],
                    line=dict(color="white", width=1)),
        text=[f"${v:,.0f}" for v in agg["pertes_usd"]], textposition="outside",
        hovertemplate="<b>%{x}</b><br>$%{y:,.2f}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, height=300,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=GRID, tickprefix="$", tickformat=",.0f"),
        showlegend=False,
    )
    return fig

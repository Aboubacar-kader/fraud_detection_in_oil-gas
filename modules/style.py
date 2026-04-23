"""modules/style.py — Injection CSS pour le thème chaud et professionnel."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&display=swap');

/* ── Fond général ─────────────── */
.stApp { background: #FAF5ED; font-family: 'DM Sans', sans-serif; }
.block-container { padding-top: 2rem !important; }

/* ── Sidebar ──────────────────── */
[data-testid="stSidebar"] { background: #1A1A2E !important; }
[data-testid="stSidebar"] section { background: #1A1A2E !important; }
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown span,
[data-testid="stSidebar"] label { color: #C8C0B0 !important; }
[data-testid="stSidebar"] hr { border-color: #2D2D42 !important; }
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
    color: #C8C0B0 !important; font-size: 14px; padding: 6px 0;
    border-radius: 6px; cursor: pointer; transition: color .2s;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover { color: #F5C97A !important; }
[data-testid="stSidebar"] .stSelectbox label { color: #9A8A78 !important; font-size: 11px !important; }
[data-testid="stSidebar"] .stMultiSelect label { color: #9A8A78 !important; font-size: 11px !important; }

/* ── Typographie ──────────────── */
h1, h2, h3 { font-family: 'Playfair Display', Georgia, serif !important; color: #1A1A2E; }
h1 { font-size: 2rem !important; }
h2 { font-size: 1.4rem !important; }
h3 { font-size: 1.15rem !important; }

/* ── Métriques ────────────────── */
[data-testid="metric-container"] {
    background: white;
    border-radius: 14px;
    padding: 18px 22px !important;
    box-shadow: 0 2px 16px rgba(180,120,20,0.09);
    border-top: 3px solid #C77B22;
    transition: box-shadow .2s;
}
[data-testid="metric-container"]:hover { box-shadow: 0 4px 24px rgba(180,120,20,0.16); }
[data-testid="stMetricLabel"] {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 11px !important; color: #8A7A66 !important;
    font-weight: 600 !important; text-transform: uppercase; letter-spacing: .8px;
}
[data-testid="stMetricValue"] {
    font-family: 'Playfair Display', serif !important;
    font-size: 26px !important; color: #1A1A2E !important; font-weight: 700 !important;
}
[data-testid="stMetricDelta"] { font-size: 12px !important; font-weight: 500 !important; }

/* ── Onglets ──────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent; border-bottom: 2px solid #E0D4C0; gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif; font-size: 13px; font-weight: 500;
    color: #8A7A66; padding: 8px 22px; border-radius: 8px 8px 0 0;
    background: transparent; border: none; transition: color .2s;
}
.stTabs [data-baseweb="tab"]:hover { color: #C77B22; }
.stTabs [aria-selected="true"] {
    background: white !important; color: #C77B22 !important;
    border-bottom: 3px solid #C77B22 !important; font-weight: 600 !important;
}

/* ── Tableau ──────────────────── */
.stDataFrame { border-radius: 12px !important; overflow: hidden !important;
               box-shadow: 0 2px 10px rgba(0,0,0,0.06) !important; }

/* ── Inputs ───────────────────── */
.stSelectbox > div > div, .stMultiSelect > div > div {
    background: white; border: 1px solid #D4C5B0; border-radius: 8px;
}
.stSlider > div { padding: 0 4px; }

/* ── Boutons ──────────────────── */
.stButton > button {
    background: #C77B22; color: white; border: none;
    border-radius: 8px; font-family: 'DM Sans', sans-serif;
    font-weight: 500; padding: 8px 20px; transition: background .2s;
}
.stButton > button:hover { background: #A06018; }

/* ── Divider ──────────────────── */
hr { border-color: #E0D4C0 !important; }

/* ── Badges HTML personnalisés ── */
.badge {
    display: inline-block; padding: 3px 10px; border-radius: 20px;
    font-size: 11px; font-weight: 600; letter-spacing: .3px;
    font-family: 'DM Sans', sans-serif;
}
.badge-normal   { background:#E8F8F0; color:#1A5C3A; }
.badge-jaune    { background:#FFFAED; color:#7A5200; border: 1px solid #E6A817; }
.badge-orange   { background:#FFF4EC; color:#7A3000; border: 1px solid #E07030; }
.badge-rouge    { background:#FFF0EF; color:#7A0010; border: 1px solid #E63946; }
.badge-critique { background:#F0ECFF; color:#3A006F; border: 1px solid #7C3AED; }

/* ── Section header ───────────── */
.section-hdr {
    font-family: 'Playfair Display', serif; font-size: 18px; font-weight: 600;
    color: #1A1A2E; margin-bottom: 14px; padding-bottom: 10px;
    border-bottom: 2px solid #E0D4C0; display: flex; align-items: center; gap: 8px;
}

/* ── Info box ─────────────────── */
.info-box {
    background: white; border-radius: 12px; padding: 18px 22px;
    box-shadow: 0 2px 10px rgba(180,120,20,0.07);
    font-family: 'DM Sans', sans-serif; font-size: 13px;
    color: #3A3020; line-height: 1.7; margin-bottom: 12px;
    border-left: 4px solid #C77B22;
}
.info-box strong { color: #C77B22; }

/* ── Sidebar logo ─────────────── */
.sidebar-logo {
    font-family: 'Playfair Display', serif; font-size: 22px;
    font-weight: 700; color: #F5C97A; letter-spacing: -.3px;
    padding: 8px 0 4px;
}
.sidebar-sub {
    font-size: 11px; color: #6A5A4A; font-weight: 500;
    text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px;
}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def badge(niveau: str) -> str:
    cls = f"badge-{niveau.lower()}"
    icons = {"NORMAL":"✓","JAUNE":"⚠","ORANGE":"⚠","ROUGE":"⛔","CRITIQUE":"🚨"}
    return f'<span class="badge {cls}">{icons.get(niveau,"")}&nbsp;{niveau}</span>'


def section(titre: str, icone: str = "") -> None:
    prefix = f"{icone}&nbsp;" if icone else ""
    st.markdown(f'<div class="section-hdr">{prefix}{titre}</div>', unsafe_allow_html=True)


def info(texte: str) -> None:
    st.markdown(f'<div class="info-box">{texte}</div>', unsafe_allow_html=True)

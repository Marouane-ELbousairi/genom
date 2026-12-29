"""Application de visualisation des gènes — sexe, hormones, chromosomes, interaction, réseau, IA.

Bilingue : English (par défaut) / français, au choix via le bouton en haut de page
(ou directement par l'URL : ?lang=fr).

Lancement : streamlit run app/app.py     (s'ouvre sur http://localhost:8501)
Chaque onglet lit les fichiers de results/ ; un onglet s'affiche vide si l'étape correspondante n'a pas tourné.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RES, PROC = ROOT / "results", ROOT / "data" / "processed"

st.set_page_config(page_title="Sexe · Hormones · Chromosomes", layout="wide")

# Fond « bioinformatique » (dégradé froid, trame de points, double hélice d'ADN discrète) et cartes lisibles.
st.markdown("""<style>
/* ---- Fond « bioinformatique » : dégradé froid, trame de points, double hélice d'ADN discrète ---- */
[data-testid="stApp"] {
  background: linear-gradient(135deg, #f3f8fb 0%, #e9f1f7 55%, #eef6f4 100%) fixed;
}
[data-testid="stApp"]::before {
  content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22160%22 height=%22320%22 viewBox=%220 0 160 320%22%3E%3Cg fill=%22none%22 stroke=%22%231b6f8a%22 stroke-width=%222.2%22 stroke-linecap=%22round%22%3E%3Cpolyline points=%2280.0,0.0 83.8,4.0 87.5,8.0 91.2,12.0 94.8,16.0 98.4,20.0 101.8,24.0 105.1,28.0 108.2,32.0 111.2,36.0 113.9,40.0 116.5,44.0 118.8,48.0 120.9,52.0 122.8,56.0 124.3,60.0 125.7,64.0 126.7,68.0 127.4,72.0 127.9,76.0 128.0,80.0 127.9,84.0 127.4,88.0 126.7,92.0 125.7,96.0 124.3,100.0 122.8,104.0 120.9,108.0 118.8,112.0 116.5,116.0 113.9,120.0 111.2,124.0 108.2,128.0 105.1,132.0 101.8,136.0 98.4,140.0 94.8,144.0 91.2,148.0 87.5,152.0 83.8,156.0 80.0,160.0 76.2,164.0 72.5,168.0 68.8,172.0 65.2,176.0 61.6,180.0 58.2,184.0 54.9,188.0 51.8,192.0 48.8,196.0 46.1,200.0 43.5,204.0 41.2,208.0 39.1,212.0 37.2,216.0 35.7,220.0 34.3,224.0 33.3,228.0 32.6,232.0 32.1,236.0 32.0,240.0 32.1,244.0 32.6,248.0 33.3,252.0 34.3,256.0 35.7,260.0 37.2,264.0 39.1,268.0 41.2,272.0 43.5,276.0 46.1,280.0 48.8,284.0 51.8,288.0 54.9,292.0 58.2,296.0 61.6,300.0 65.2,304.0 68.8,308.0 72.5,312.0 76.2,316.0 80.0,320.0%22/%3E%3Cpolyline points=%2280.0,0.0 76.2,4.0 72.5,8.0 68.8,12.0 65.2,16.0 61.6,20.0 58.2,24.0 54.9,28.0 51.8,32.0 48.8,36.0 46.1,40.0 43.5,44.0 41.2,48.0 39.1,52.0 37.2,56.0 35.7,60.0 34.3,64.0 33.3,68.0 32.6,72.0 32.1,76.0 32.0,80.0 32.1,84.0 32.6,88.0 33.3,92.0 34.3,96.0 35.7,100.0 37.2,104.0 39.1,108.0 41.2,112.0 43.5,116.0 46.1,120.0 48.8,124.0 51.8,128.0 54.9,132.0 58.2,136.0 61.6,140.0 65.2,144.0 68.8,148.0 72.5,152.0 76.2,156.0 80.0,160.0 83.8,164.0 87.5,168.0 91.2,172.0 94.8,176.0 98.4,180.0 101.8,184.0 105.1,188.0 108.2,192.0 111.2,196.0 113.9,200.0 116.5,204.0 118.8,208.0 120.9,212.0 122.8,216.0 124.3,220.0 125.7,224.0 126.7,228.0 127.4,232.0 127.9,236.0 128.0,240.0 127.9,244.0 127.4,248.0 126.7,252.0 125.7,256.0 124.3,260.0 122.8,264.0 120.9,268.0 118.8,272.0 116.5,276.0 113.9,280.0 111.2,284.0 108.2,288.0 105.1,292.0 101.8,296.0 98.4,300.0 94.8,304.0 91.2,308.0 87.5,312.0 83.8,316.0 80.0,320.0%22 stroke=%22%232c9a8a%22/%3E%3Cg stroke-width=%221.4%22 stroke=%22%235b7fa6%22%3E%3Cline x1=%2280.0%22 y1=%220.0%22 x2=%2280.0%22 y2=%220.0%22/%3E%3Cline x1=%2294.8%22 y1=%2216.0%22 x2=%2265.2%22 y2=%2216.0%22/%3E%3Cline x1=%22108.2%22 y1=%2232.0%22 x2=%2251.8%22 y2=%2232.0%22/%3E%3Cline x1=%22118.8%22 y1=%2248.0%22 x2=%2241.2%22 y2=%2248.0%22/%3E%3Cline x1=%22125.7%22 y1=%2264.0%22 x2=%2234.3%22 y2=%2264.0%22/%3E%3Cline x1=%22128.0%22 y1=%2280.0%22 x2=%2232.0%22 y2=%2280.0%22/%3E%3Cline x1=%22125.7%22 y1=%2296.0%22 x2=%2234.3%22 y2=%2296.0%22/%3E%3Cline x1=%22118.8%22 y1=%22112.0%22 x2=%2241.2%22 y2=%22112.0%22/%3E%3Cline x1=%22108.2%22 y1=%22128.0%22 x2=%2251.8%22 y2=%22128.0%22/%3E%3Cline x1=%2294.8%22 y1=%22144.0%22 x2=%2265.2%22 y2=%22144.0%22/%3E%3Cline x1=%2280.0%22 y1=%22160.0%22 x2=%2280.0%22 y2=%22160.0%22/%3E%3Cline x1=%2265.2%22 y1=%22176.0%22 x2=%2294.8%22 y2=%22176.0%22/%3E%3Cline x1=%2251.8%22 y1=%22192.0%22 x2=%22108.2%22 y2=%22192.0%22/%3E%3Cline x1=%2241.2%22 y1=%22208.0%22 x2=%22118.8%22 y2=%22208.0%22/%3E%3Cline x1=%2234.3%22 y1=%22224.0%22 x2=%22125.7%22 y2=%22224.0%22/%3E%3Cline x1=%2232.0%22 y1=%22240.0%22 x2=%22128.0%22 y2=%22240.0%22/%3E%3Cline x1=%2234.3%22 y1=%22256.0%22 x2=%22125.7%22 y2=%22256.0%22/%3E%3Cline x1=%2241.2%22 y1=%22272.0%22 x2=%22118.8%22 y2=%22272.0%22/%3E%3Cline x1=%2251.8%22 y1=%22288.0%22 x2=%22108.2%22 y2=%22288.0%22/%3E%3Cline x1=%2265.2%22 y1=%22304.0%22 x2=%2294.8%22 y2=%22304.0%22/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"), url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22160%22 height=%22320%22 viewBox=%220 0 160 320%22%3E%3Cg fill=%22none%22 stroke=%22%231b6f8a%22 stroke-width=%222.2%22 stroke-linecap=%22round%22%3E%3Cpolyline points=%2280.0,0.0 83.8,4.0 87.5,8.0 91.2,12.0 94.8,16.0 98.4,20.0 101.8,24.0 105.1,28.0 108.2,32.0 111.2,36.0 113.9,40.0 116.5,44.0 118.8,48.0 120.9,52.0 122.8,56.0 124.3,60.0 125.7,64.0 126.7,68.0 127.4,72.0 127.9,76.0 128.0,80.0 127.9,84.0 127.4,88.0 126.7,92.0 125.7,96.0 124.3,100.0 122.8,104.0 120.9,108.0 118.8,112.0 116.5,116.0 113.9,120.0 111.2,124.0 108.2,128.0 105.1,132.0 101.8,136.0 98.4,140.0 94.8,144.0 91.2,148.0 87.5,152.0 83.8,156.0 80.0,160.0 76.2,164.0 72.5,168.0 68.8,172.0 65.2,176.0 61.6,180.0 58.2,184.0 54.9,188.0 51.8,192.0 48.8,196.0 46.1,200.0 43.5,204.0 41.2,208.0 39.1,212.0 37.2,216.0 35.7,220.0 34.3,224.0 33.3,228.0 32.6,232.0 32.1,236.0 32.0,240.0 32.1,244.0 32.6,248.0 33.3,252.0 34.3,256.0 35.7,260.0 37.2,264.0 39.1,268.0 41.2,272.0 43.5,276.0 46.1,280.0 48.8,284.0 51.8,288.0 54.9,292.0 58.2,296.0 61.6,300.0 65.2,304.0 68.8,308.0 72.5,312.0 76.2,316.0 80.0,320.0%22/%3E%3Cpolyline points=%2280.0,0.0 76.2,4.0 72.5,8.0 68.8,12.0 65.2,16.0 61.6,20.0 58.2,24.0 54.9,28.0 51.8,32.0 48.8,36.0 46.1,40.0 43.5,44.0 41.2,48.0 39.1,52.0 37.2,56.0 35.7,60.0 34.3,64.0 33.3,68.0 32.6,72.0 32.1,76.0 32.0,80.0 32.1,84.0 32.6,88.0 33.3,92.0 34.3,96.0 35.7,100.0 37.2,104.0 39.1,108.0 41.2,112.0 43.5,116.0 46.1,120.0 48.8,124.0 51.8,128.0 54.9,132.0 58.2,136.0 61.6,140.0 65.2,144.0 68.8,148.0 72.5,152.0 76.2,156.0 80.0,160.0 83.8,164.0 87.5,168.0 91.2,172.0 94.8,176.0 98.4,180.0 101.8,184.0 105.1,188.0 108.2,192.0 111.2,196.0 113.9,200.0 116.5,204.0 118.8,208.0 120.9,212.0 122.8,216.0 124.3,220.0 125.7,224.0 126.7,228.0 127.4,232.0 127.9,236.0 128.0,240.0 127.9,244.0 127.4,248.0 126.7,252.0 125.7,256.0 124.3,260.0 122.8,264.0 120.9,268.0 118.8,272.0 116.5,276.0 113.9,280.0 111.2,284.0 108.2,288.0 105.1,292.0 101.8,296.0 98.4,300.0 94.8,304.0 91.2,308.0 87.5,312.0 83.8,316.0 80.0,320.0%22 stroke=%22%232c9a8a%22/%3E%3Cg stroke-width=%221.4%22 stroke=%22%235b7fa6%22%3E%3Cline x1=%2280.0%22 y1=%220.0%22 x2=%2280.0%22 y2=%220.0%22/%3E%3Cline x1=%2294.8%22 y1=%2216.0%22 x2=%2265.2%22 y2=%2216.0%22/%3E%3Cline x1=%22108.2%22 y1=%2232.0%22 x2=%2251.8%22 y2=%2232.0%22/%3E%3Cline x1=%22118.8%22 y1=%2248.0%22 x2=%2241.2%22 y2=%2248.0%22/%3E%3Cline x1=%22125.7%22 y1=%2264.0%22 x2=%2234.3%22 y2=%2264.0%22/%3E%3Cline x1=%22128.0%22 y1=%2280.0%22 x2=%2232.0%22 y2=%2280.0%22/%3E%3Cline x1=%22125.7%22 y1=%2296.0%22 x2=%2234.3%22 y2=%2296.0%22/%3E%3Cline x1=%22118.8%22 y1=%22112.0%22 x2=%2241.2%22 y2=%22112.0%22/%3E%3Cline x1=%22108.2%22 y1=%22128.0%22 x2=%2251.8%22 y2=%22128.0%22/%3E%3Cline x1=%2294.8%22 y1=%22144.0%22 x2=%2265.2%22 y2=%22144.0%22/%3E%3Cline x1=%2280.0%22 y1=%22160.0%22 x2=%2280.0%22 y2=%22160.0%22/%3E%3Cline x1=%2265.2%22 y1=%22176.0%22 x2=%2294.8%22 y2=%22176.0%22/%3E%3Cline x1=%2251.8%22 y1=%22192.0%22 x2=%22108.2%22 y2=%22192.0%22/%3E%3Cline x1=%2241.2%22 y1=%22208.0%22 x2=%22118.8%22 y2=%22208.0%22/%3E%3Cline x1=%2234.3%22 y1=%22224.0%22 x2=%22125.7%22 y2=%22224.0%22/%3E%3Cline x1=%2232.0%22 y1=%22240.0%22 x2=%22128.0%22 y2=%22240.0%22/%3E%3Cline x1=%2234.3%22 y1=%22256.0%22 x2=%22125.7%22 y2=%22256.0%22/%3E%3Cline x1=%2241.2%22 y1=%22272.0%22 x2=%22118.8%22 y2=%22272.0%22/%3E%3Cline x1=%2251.8%22 y1=%22288.0%22 x2=%22108.2%22 y2=%22288.0%22/%3E%3Cline x1=%2265.2%22 y1=%22304.0%22 x2=%2294.8%22 y2=%22304.0%22/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"), url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2228%22 height=%2228%22%3E%3Ccircle cx=%222%22 cy=%222%22 r=%221.1%22 fill=%22%231b6f8a%22/%3E%3C/svg%3E");
  background-repeat: repeat-y, repeat-y, repeat;
  background-position: right 28px top 0, right 230px top 160px, 0 0;
  background-size: 160px 320px, 120px 240px, 28px 28px;
  opacity: 0.22;
}
[data-testid="stMain"], [data-testid="stSidebar"] { position: relative; z-index: 1; }
[data-testid="stSidebar"] { background: rgba(228, 238, 245, 0.8); border-right: 1px solid #d3e0ea; }
[data-testid="stMainBlockContainer"], .block-container {
  background: rgba(255, 255, 255, 0.78); border: 1px solid #dbe6ee; border-radius: 14px;
  box-shadow: 0 6px 24px rgba(27, 111, 138, 0.08); margin-top: 1rem; margin-bottom: 1.5rem;
  padding: 1.6rem 2rem 2.4rem 2rem !important;
}
h1, h2, h3 { color: #12384a; letter-spacing: -0.01em; }
h2 { border-bottom: 2px solid #2c9a8a33; padding-bottom: .25rem; }
[data-testid="stTabs"] button[aria-selected="true"] { color: #1b6f8a; }
[data-testid="stMetric"] { background: #f4f9fb; border: 1px solid #dbe6ee; border-left: 4px solid #2c9a8a;
  border-radius: 8px; padding: .6rem .8rem; }

[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] style), [data-testid="stElementContainer"]:has(style) {display: none !important;}
/* ---- Mise en page compacte : tout remonté au maximum ; barre de langue et onglets FIXES en haut ---- */
/* l'en-tête Streamlit ne prend plus de place ni ne bloque les clics, mais le bouton « ouvrir/fermer la barre latérale » reste */
[data-testid="stHeader"] {height: 0 !important; min-height: 0 !important; background: transparent !important; pointer-events: none;}
[data-testid="stHeader"] * {pointer-events: auto;}
/* la barre d'outils (GitHub, Fork, menu) est invisible, sauf le bouton qui rouvre la barre latérale */
[data-testid="stToolbar"] {visibility: hidden !important;}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapsedControl"] * {visibility: visible !important;}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {position: fixed !important; top: 0.45rem; left: 0.6rem; z-index: 1004;}
[data-testid="stSidebar"] {z-index: 1003 !important;}
[data-testid="stSidebarHeader"] {padding: 0.5rem 0.8rem 0 0.8rem !important; min-height: 0 !important; height: auto !important;}
[data-testid="stSidebarContent"] {padding-top: 0 !important;}
[data-testid="stSidebarUserContent"] {padding-top: 0.2rem !important;}
[data-testid="stSidebar"] h1 {font-size: 1.35rem !important; padding: 0 0 .3rem 0 !important; margin: 0 !important;}
[data-testid="stMainBlockContainer"], .block-container {padding-top: 0 !important; margin-top: 3rem !important;}
/* bouton de langue : barre fixe tout en haut du site, alignée à droite */
.st-key-lang {position: fixed; top: 0; left: 0; right: 0; width: 100% !important; box-sizing: border-box; height: 2.6rem; z-index: 1002; display: flex; align-items: center;
  justify-content: flex-end; padding: 0 1.6rem; background: rgba(247, 251, 253, 0.97); border-bottom: 1px solid #d3e0ea;}
.st-key-lang > div {width: auto !important;}
.st-key-lang [role="radiogroup"] {gap: 1rem;}
[data-testid="stTabs"] [role="tab"] {padding-left: 0.6rem !important; padding-right: 0.6rem !important;}
[data-testid="stTabs"] [role="tab"] p {font-size: 0.88rem !important;}
/* barre des 10 onglets : collée sous la barre de langue, toujours visible au défilement */
[data-testid="stTabs"] [role="tablist"] {position: sticky !important; top: 2.6rem; z-index: 1001; gap: 0.1rem;
  background: rgba(247, 251, 253, 0.97); border-bottom: 1px solid #d3e0ea; margin-top: 0;}
</style>""", unsafe_allow_html=True)

# Masque la barre d'outils (icône GitHub / Fork / menu) et le badge « Hosted with Streamlit » pour les visiteurs.
st.markdown("""<style>
[data-testid="stMainMenu"], [data-testid="stToolbarActions"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], .stAppDeployButton, #MainMenu, footer,
a[href*="github.com"][class*="viewerBadge"], [class*="viewerBadge"], [class*="_profileContainer"] {display: none !important; visibility: hidden !important;}
</style>""", unsafe_allow_html=True)

# ------------------------------------------------------------------ langue (EN par défaut, FR au choix)
LANGS = {"en": "English", "fr": "Français"}
if "lang" not in st.session_state:
    _q = st.query_params.get("lang", "en")
    st.session_state["lang"] = _q if _q in LANGS else "en"
LANG = st.radio("Langue / Language", list(LANGS), format_func=LANGS.get, horizontal=True, key="lang",
                label_visibility="collapsed")
st.query_params["lang"] = LANG


def _(fr: str, en: str) -> str:
    """Renvoie le texte dans la langue choisie."""
    return en if LANG == "en" else fr


def nf(x: float, d: int = 3) -> str:
    """Nombre formaté selon la langue (virgule décimale en français)."""
    s = f"{x:.{d}f}"
    return s if LANG == "en" else s.replace(".", ",")


@st.cache_resource(show_spinner=False)
def load(rel: str):
    p = RES / rel
    if not p.exists():
        return None
    return pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)


@st.cache_resource(show_spinner=False, max_entries=3)  # une matrice peut peser ~100 Mo : on n'en garde que 3
def expr(ds: str):
    p = PROC / ds
    if not (p / "expr.parquet").exists():
        return None, None
    X = pd.read_parquet(p / "expr.parquet")
    m = pd.read_parquet(p / "meta.parquet").set_index("sample_id")
    vt = m.value_type.iloc[0]
    if vt == "counts":
        X = np.log2((X + 0.5).div(X.sum() + 1, axis=1) * 1e6)
    elif vt == "tpm":
        X = np.log2(X + 1)
    return X, m


de_sex, de_h, de_c = load("de_sex.parquet"), load("de_hormone.parquet"), load("de_chromosome.parquet")
fcg, fcg_coef = load("fcg_anova.parquet"), load("fcg_coefficients.parquet")
xdos, enr = load("x_dosage.parquet"), load("enrichment.parquet")
nodes, edges = load("graph/nodes.parquet"), load("graph/edges.parquet")
pred, shap_v, shap_fam = load("gnn/predictions.parquet"), load("gnn/shap_values.parquet"), load("gnn/shap_by_family.csv")
metrics, cvae = load("gnn/metrics.csv"), load("cvae/counterfactual_effects.parquet")

all_genes = sorted(set().union(*[set(d.gene.dropna()) for d in (de_sex, de_h, de_c, fcg)
                                 if d is not None and "gene" in d])) or ["XIST"]

@st.cache_resource(show_spinner=False)
def _dosage_bins(_xd) -> pd.DataFrame:
    """Histogramme pré-calculé (densité par classe de chromosome) : quelques centaines de nombres au lieu de ~15 000 points envoyés au navigateur."""
    sub = _xd[_xd.chrom_class.isin(["X", "autosome"])]
    edges_ = np.linspace(sub.XX_minus_XY.quantile(0.001), sub.XX_minus_XY.quantile(0.999), 121)
    rows = []
    for cls, g in sub.groupby("chrom_class"):
        h, _e = np.histogram(g.XX_minus_XY.clip(edges_[0], edges_[-1]), bins=edges_, density=True)
        rows.append(pd.DataFrame({"x": (edges_[:-1] + edges_[1:]) / 2, "density": h, "chrom_class": cls}))
    return pd.concat(rows)


def dosage_histogram(xd, title: str):
    b = _dosage_bins(xd)
    fig = px.bar(b, x="x", y="density", color="chrom_class", barmode="overlay", opacity=0.6, title=title,
                 labels={"x": "XX_minus_XY", "density": _("densité", "density"), "chrom_class": "chrom_class"})
    fig.update_traces(marker_line_width=0)
    return fig


# ------------------------------------------------------------------ couverture et synthèse par gène
@st.cache_resource(show_spinner=False)
def gene_sets() -> dict:
    """Ensembles de gènes couverts par chaque source (calculé une fois)."""
    g = lambda d: set(d.gene.dropna()) if d is not None else set()
    return {"sex": g(de_sex), "hormone": g(de_h), "chrom": g(de_c), "fcg": g(fcg), "cvae": g(cvae), "shap": g(shap_v),
            "net": (set(edges.src) | set(edges.dst)) if edges is not None else set(),
            "enr": {x for v in enr.Genes.dropna() for x in v.split(";")} if enr is not None else set()}


def coverage_rows(gn: str) -> list[tuple[str, bool, str]]:
    cs = gene_sets()
    return [
        (_("Sexe, données humaines (onglet 3)", "Sex, human data (tab 3)"), gn in cs["sex"],
         _("gène non retenu : trop peu exprimé pour être testé", "gene not retained: expressed too weakly to be tested")),
        (_("Hormones (onglet 4)", "Hormones (tab 4)"), gn in cs["hormone"],
         _("gène non retenu dans les jeux de données hormonaux", "gene not retained in the hormone datasets")),
        (_("Chromosomes, hiPSC (onglet 5)", "Chromosomes, hiPSC (tab 5)"), gn in cs["chrom"],
         _("gène non mesuré dans les hiPSC isogéniques", "gene not measured in the isogenic hiPSCs")),
        (_("Hormone × chromosome, souris FCG (onglet 6)", "Hormone × chromosome, mouse FCG (tab 6)"), gn in cs["fcg"],
         _("pas d'orthologue souris 1:1, ou gène non exprimé dans le foie / le tissu adipeux (seuls 2 tissus murins)",
           "no 1:1 mouse ortholog, or gene not expressed in liver / adipose (only 2 mouse tissues)")),
        (_("Réseau de régulation (onglet 7)", "Regulatory network (tab 7)"), gn in cs["net"],
         _("aucun lien TF→cible, ESR1 ChIP-seq ou co-expression répertorié", "no TF→target, ESR1 ChIP-seq or co-expression link recorded")),
        (_("IA explicable (onglet 8)", "Explainable AI (tab 8)"), gn in cs["shap"],
         _("gène absent du graphe d'apprentissage", "gene absent from the training graph")),
        (_("CVAE contrefactuel (onglet 9)", "Counterfactual CVAE (tab 9)"), gn in cs["cvae"],
         _("le CVAE n'est entraîné que sur les gènes ayant un orthologue souris 1:1 et exprimés", "the CVAE is trained only on 1:1 mouse orthologs that are expressed")),
        (_("Enrichissements (onglet 10)", "Enrichment (tab 10)"), gn in cs["enr"],
         _("appartient à aucune voie significative parmi les listes de gènes analysées (normal pour la plupart des gènes)",
           "in no significant pathway among the analysed gene lists (normal for most genes)")),
    ]


def synthesis(gn: str) -> list[str]:
    """Réponse à la question centrale à partir des données HUMAINES, disponibles pour la plupart des gènes."""
    out = []
    if de_sex is not None:
        g = de_sex[(de_sex.gene == gn) & de_sex.dataset.str.startswith("GTEx")]
        if len(g):
            ns, d = int(g.significant.sum()), g.logFC.mean()
            who = _("plus exprimé chez les femmes", "higher in females") if d > 0 else _("plus exprimé chez les hommes", "higher in males")
            if ns:
                out.append(_(f"**Sexe :** biais significatif dans {ns}/{len(g)} tissus cardiovasculaires GTEx ({who}, log2FC moyen {d:+.2f}).",
                             f"**Sex:** significant bias in {ns}/{len(g)} GTEx cardiovascular tissues ({who}, mean log2FC {d:+.2f})."))
            else:
                out.append(_(f"**Sexe :** aucun biais significatif dans les {len(g)} tissus GTEx testés (log2FC moyen {d:+.2f}).",
                             f"**Sex:** no significant bias in the {len(g)} GTEx tissues tested (mean log2FC {d:+.2f})."))
    if de_h is not None:
        h = de_h[de_h.gene == gn]
        if len(h):
            sg = h[h.significant]
            if len(sg):
                top = sg.loc[sg.logFC.abs().idxmax()]
                out.append(_(f"**Hormones :** répond dans {len(sg)}/{len(h)} contrastes hormonaux (le plus fort : {top.dataset} · {top.contrast}, log2FC {top.logFC:+.2f}).",
                             f"**Hormones:** responds in {len(sg)}/{len(h)} hormone contrasts (strongest: {top.dataset} · {top.contrast}, log2FC {top.logFC:+.2f})."))
            else:
                out.append(_(f"**Hormones :** aucune réponse significative dans les {len(h)} contrastes testés.",
                             f"**Hormones:** no significant response in the {len(h)} contrasts tested."))
    if de_c is not None:
        c = de_c[de_c.gene == gn]
        if len(c):
            ns = int(c.significant.sum())
            out.append(_(f"**Chromosomes (hiPSC isogéniques) :** {ns}/{len(c)} contrastes caryotypiques significatifs.",
                         f"**Chromosomes (isogenic hiPSC):** {ns}/{len(c)} karyotype contrasts significant."))
    if de_sex is not None:
        cc = de_sex[de_sex.gene == gn].chrom_class
        if len(cc) and cc.iloc[0] in ("X", "Y"):
            out.append(_(f"**Localisation :** gène du chromosome {cc.iloc[0]} → une composante chromosomique est plausible.",
                         f"**Location:** chromosome {cc.iloc[0]} gene → a chromosomal component is plausible."))
        elif len(cc):
            out.append(_("**Localisation :** gène autosomique → un biais de sexe passerait plutôt par les hormones ou des régulateurs du X/Y.",
                         "**Location:** autosomal gene → a sex bias would rather go through hormones or X/Y regulators."))
    return out



# ------------------------------------------------------------------ intégration hormones × chromosomes × maladie
AXES = {"sex": ("Sexe (F − H)", "Sex (F − M)"), "hormone": ("Hormones", "Hormones"),
        "chrom": ("Chromosomes (hiPSC)", "Chromosomes (hiPSC)"), "disease": ("Maladie (athérosclérose)", "Disease (atherosclerosis)"),
        "sexdis": ("Sexe × maladie", "Sex × disease"), "oe": ("Gènes de maladie (surexpression)", "Disease genes (overexpression)")}


def ax(k: str) -> str:
    return _(*AXES[k])


@st.cache_resource(show_spinner=False)
def evidence_long() -> pd.DataFrame:
    """Tous les contrastes humains au même format : axe, étiquette, logFC, se, significant."""
    parts = []
    if de_sex is not None:
        d = de_sex.copy()
        d["axis"] = np.select([d.contrast == "plaque_vs_intact", d.contrast == "plaque_effect_female_minus_male"],
                              ["disease", "sexdis"], "sex")
        d["label"] = d.dataset + " · " + d.contrast
        parts.append(d[["gene", "axis", "label", "logFC", "se", "padj", "significant"]])
    if de_h is not None:
        d = de_h.copy()
        d["axis"] = np.where(d.dataset == "GSE287081", "oe", "hormone")
        d["label"] = d.dataset + " · " + d.cell_type + " · " + d.contrast
        parts.append(d[["gene", "axis", "label", "logFC", "se", "padj", "significant"]])
    if de_c is not None:
        d = de_c.copy()
        d["axis"], d["label"] = "chrom", d.dataset + " · " + d.contrast
        parts.append(d[["gene", "axis", "label", "logFC", "se", "padj", "significant"]])
    return pd.concat(parts, ignore_index=True)


@st.cache_resource(show_spinner=False)
def global_flags() -> pd.DataFrame:
    """Un drapeau booléen par gène et par axe (définitions affichées à l'écran)."""
    ev = evidence_long()
    gt = ev[ev.label.str.startswith("GTEx") & (ev.axis == "sex")]
    f = pd.DataFrame({"sex": gt.groupby("gene").significant.sum() >= 2})
    h = ev[ev.axis == "hormone"]
    f["E2"] = h[h.label.str.contains("E2")].groupby("gene").significant.any()
    f["androgen"] = h[h.label.str.contains("DHT|R1881|Testo")].groupby("gene").significant.any()
    f["chrom"] = ev[ev.axis == "chrom"].groupby("gene").significant.any()
    f["disease"] = ev[ev.axis == "disease"].groupby("gene").significant.any()
    f["sexdis"] = ev[ev.axis == "sexdis"].groupby("gene").significant.any()
    f["oe"] = ev[ev.axis == "oe"].groupby("gene").significant.any()
    return f


@st.cache_resource(show_spinner=False)
def overlap_table() -> pd.DataFrame:
    from scipy.stats import fisher_exact
    f = global_flags()
    pairs = [("sex", "E2"), ("sex", "androgen"), ("sex", "chrom"), ("sex", "disease"), ("sex", "sexdis"),
             ("E2", "disease"), ("androgen", "disease"), ("chrom", "disease")]
    rows = []
    for a, b in pairs:
        u = f[[a, b]].dropna().astype(bool)
        x, y = u[a], u[b]
        t = [[(x & y).sum(), (x & ~y).sum()], [(~x & y).sum(), (~x & ~y).sum()]]
        o, p = fisher_exact(t) if min(map(min, t)) >= 0 and x.sum() and y.sum() else (np.nan, np.nan)
        rows.append(dict(a=a, b=b, n=len(u), n_a=int(x.sum()), n_b=int(y.sum()), both=int((x & y).sum()),
                         expected=float(x.sum() * y.sum() / len(u)), OR=o, p=p))
    return pd.DataFrame(rows)


def verdict_axis(gn: str, key: str) -> tuple[str, str]:
    """(badge, phrase) pour un axe donné."""
    ev = evidence_long()
    e = ev[(ev.gene == gn) & (ev.axis == key)]
    if not len(e):
        return "⚪", _("non mesuré", "not measured")
    sg = e[e.significant]
    if not len(sg):
        return "➖", _(f"aucun effet significatif ({len(e)} contraste(s))", f"no significant effect ({len(e)} contrast(s))")
    top = sg.loc[sg.logFC.abs().idxmax()]
    arrow = "↑" if top.logFC > 0 else "↓"
    return "🟢", _(f"{len(sg)}/{len(e)} significatif(s) ; le plus fort {arrow} {top.logFC:+.2f} log2 ({top.label.split(' · ')[-1]})",
                   f"{len(sg)}/{len(e)} significant; strongest {arrow} {top.logFC:+.2f} log2 ({top.label.split(' · ')[-1]})")

# ------------------------------------------------------------------ barre latérale
st.sidebar.title(_("🧬 Explorateur de gènes", "🧬 Gene explorer"))
default = all_genes.index("KDM6A") if "KDM6A" in all_genes else 0
gene = st.sidebar.selectbox(_("Gène", "Gene"), all_genes, index=default)
st.sidebar.caption(_("Exemples : ", "Examples: ") + "XIST, KDM6A, KDM5C, DDX3X, ESR1, AR, PGR, GREB1, PLVAP")
st.sidebar.link_button(_("📖 Guide d'utilisation complet (FR)", "📖 Complete user guide (in French)"),
                       "app/static/guide-utilisateur.html", width="stretch")
if fcg is not None and gene in set(fcg.gene):
    row = fcg[fcg.gene == gene]
    st.sidebar.markdown(_("**Facteur dominant (FCG souris)**", "**Dominant factor (mouse FCG)**"))
    for _i, r in row.iterrows():
        st.sidebar.write(f"{r.tissue} : `{r.dominant_factor}`")

tabs = st.tabs([_("Vue d'ensemble", "Overview"), _("Intégration & maladie", "Integration & disease"),
                _("Sexe (humain)", "Sex (human)"), _("Hormones", "Hormones"),
                _("Chromosomes", "Chromosomes"), _("Hormone × chromosome", "Hormone × chromosome"),
                _("Réseau", "Network"), _("IA explicable", "Explainable AI"),
                _("CVAE contrefactuel", "Counterfactual CVAE"), _("Enrichissements", "Enrichment")],
               key="main_tabs", on_change="rerun")  # on_change : l'onglet ouvert est connu, les autres ne sont pas calculés

# ------------------------------------------------------------------ 1. vue d'ensemble
def _render_tab0():
    st.header(gene)
    c1, c2, c3, c4 = st.columns(4)
    if de_sex is not None:
        g = de_sex[(de_sex.gene == gene) & de_sex.dataset.str.startswith("GTEx")]
        c1.metric(_("Tissus GTEx biaisés par le sexe", "GTEx tissues with sex-biased expression"),
                  f"{int(g.significant.sum())} / {len(g)}")
        if len(g):
            c2.metric(_("Chromosome", "Chromosome"), g.chrom_class.iloc[0])
    if de_h is not None:
        c3.metric(_("Contrastes hormonaux significatifs", "Significant hormone contrasts"),
                  int(de_h[de_h.gene == gene].significant.sum()))
    if pred is not None and gene in set(pred.gene):
        c4.metric(_("P(biais sexuel) — GAT", "P(sex bias) — GAT"), f"{pred.set_index('gene').loc[gene, 'p_gat']:.2f}")
    st.subheader(_("Synthèse pour ce gène (données humaines)", "Summary for this gene (human data)"))
    syn = synthesis(gene)
    for line in syn:
        st.markdown("- " + line)
    if not syn:
        st.warning(_("Ce gène n'a pas été testé dans les jeux de données humains (trop peu exprimé).",
                     "This gene was not tested in the human datasets (expressed too weakly)."))
    cov = coverage_rows(gene)
    with st.expander(_(f"Couverture des données : {sum(c[1] for c in cov)}/{len(cov)} sources pour {gene}",
                       f"Data coverage: {sum(c[1] for c in cov)}/{len(cov)} sources for {gene}"), expanded=False):
        st.dataframe(pd.DataFrame({_("source", "source"): [c[0] for c in cov],
                                   _("données", "data"): ["✅" if c[1] else "—" for c in cov],
                                   _("si absent : pourquoi", "if absent: why"): ["" if c[1] else c[2] for c in cov]}),
                     width="stretch", hide_index=True)
        st.caption(_("Un onglet vide n'est pas une erreur : chaque source ne couvre qu'une partie des gènes "
                     "(la décomposition hormone/chromosome/gonade n'existe que chez la souris FCG, 2 tissus).",
                     "An empty tab is not an error: each source covers only part of the genes "
                     "(the hormone/chromosome/gonad decomposition exists only in the FCG mouse, 2 tissues)."))
    if fcg is not None:
        f = fcg[fcg.gene == gene]
        if len(f):
            mf = f.melt(id_vars="tissue", value_vars=["frac_chrom", "frac_hormone", "frac_gonad",
                                                       "frac_interaction", "frac_residual"])
            names = {"chrom": _("chromosome", "chromosome"), "hormone": _("hormone", "hormone"),
                     "gonad": _("gonade", "gonad"), "interaction": _("interaction", "interaction"),
                     "residual": _("résiduel", "residual")}
            mf["variable"] = mf.variable.str.replace("frac_", "").map(names)
            st.plotly_chart(px.bar(mf, x="tissue", y="value", color="variable", barmode="stack",
                                   title=_("Décomposition de la variance (souris FCG)",
                                           "Variance decomposition (FCG mouse)"),
                                   labels={"value": _("part de variance", "share of variance"),
                                           "tissue": _("tissu", "tissue"), "variable": ""}), width="stretch")
            st.info(_("Réponse à la question centrale : la barre ci-dessus montre, pour ce gène, la part "
                      "attribuable au complément chromosomique, aux hormones, à la gonade et à leur "
                      "interaction (modèle murin). Les onglets suivants confrontent ces résultats aux "
                      "données humaines.",
                      "Answer to the central question: the bar above shows, for this gene, the share of "
                      "variance attributable to the sex-chromosome complement, hormones, gonad and their "
                      "interaction (mouse model). The following tabs compare these results with human data."))
        else:
            st.warning(_(
                f"Pas de décomposition de variance pour **{gene}** : ce gène n'a pas d'orthologue souris "
                f"1:1, et le modèle à quatre génotypes n'existe que chez la souris. "
                f"{fcg.gene.nunique():,} gènes sur les 9 917 mesurés sont couverts.".replace(",", " "),
                f"No variance decomposition for **{gene}**: this gene has no 1:1 mouse ortholog, and the "
                f"four-core-genotypes model exists only in mouse. "
                f"{fcg.gene.nunique():,} of the 9,917 measured genes are covered."))
            st.caption(_("Essayez ESR1, AR ou DDX3X pour voir la décomposition complète.",
                         "Try ESR1, AR or DDX3X to see a full decomposition."))
            st.info(_("Les autres onglets humains restent complets pour ce gène : ils reposent sur les "
                      "données humaines, qui ne dépendent pas de cet appariement.",
                      "The other human-data tabs remain complete for this gene: they rely on human data, which "
                      "do not depend on this ortholog mapping."))
with tabs[0]:
    if tabs[0].open:
        _render_tab0()


# ------------------------------------------------------------------ 1b. intégration & maladie
def _render_tab1():
    st.header(_("Hormones × chromosomes × maladie : que montrent les données ?",
                "Hormones × chromosomes × disease: what do the data show?"))
    st.markdown(_(
        "Cet onglet met **côte à côte, pour le gène choisi puis pour l'ensemble des gènes**, les quatre questions de l'étude : "
        "la différence entre sexes, la réponse aux **hormones**, l'effet du **complément chromosomique** (XX/XY/XXY/X0) et le lien "
        "avec la **maladie** (plaque d'athérosclérose, gènes PLVAP/FAM110D). Ce sont des **associations observées**, pas des causes.",
        "This tab puts side by side, **for the chosen gene and then for all genes**, the four questions of the study: "
        "sex differences, **hormone** response, effect of the **sex-chromosome complement** (XX/XY/XXY/X0) and link with "
        "**disease** (atherosclerotic plaque, PLVAP/FAM110D genes). These are **observed associations**, not causes."))

    st.subheader(_(f"1. {gene} : les axes côte à côte", f"1. {gene}: the axes side by side"))
    cols = st.columns(4)
    for col, k in zip(cols, ("sex", "hormone", "chrom", "disease")):
        b, ph = verdict_axis(gene, k)
        col.markdown(f"**{b} {ax(k)}**  \n{ph}")
    b2, ph2 = verdict_axis(gene, "sexdis")
    b3, ph3 = verdict_axis(gene, "oe")
    st.markdown(f"**{b2} {ax('sexdis')}** : {ph2}  \n**{b3} {ax('oe')}** : {ph3}")
    st.caption(_("🟢 effet significatif · ➖ testé, rien de significatif · ⚪ gène non mesuré. Un « ➖ » est une information : "
                 "le gène a été testé et ne bouge pas.",
                 "🟢 significant effect · ➖ tested, nothing significant · ⚪ gene not measured. A “➖” is information: "
                 "the gene was tested and does not move."))

    ev = evidence_long()
    eg = ev[ev.gene == gene].copy()
    if len(eg):
        eg["axe"] = eg.axis.map(lambda k: ax(k))
        eg["ci"] = 1.96 * eg.se
        eg["label"] = eg.label.str.replace("_vs_", " vs ")
        order = [ax(k) for k in ("sex", "hormone", "chrom", "disease", "sexdis", "oe")]
        eg["axe"] = pd.Categorical(eg.axe, order, ordered=True)
        eg = eg.sort_values(["axe", "label"])
        sig_yes, sig_no = _("significatif", "significant"), _("non significatif", "not significant")
        eg["signif"] = np.where(eg.significant, sig_yes, sig_no)
        fig = px.scatter(eg, x="logFC", y="label", color="axe", symbol="signif", error_x="ci",
                         symbol_map={sig_yes: "diamond", sig_no: "circle-open"},
                         category_orders={"label": list(eg.label)[::-1]}, height=max(420, 22 * len(eg) + 140),
                         labels={"logFC": "log2FC", "label": "", "axe": _("axe", "axis"), "signif": ""},
                         title=_(f"{gene} : tous les effets humains mesurés (log2FC ± IC 95 %)",
                                 f"{gene}: all human effects measured (log2FC ± 95% CI)"))
        fig.add_vline(x=0, line_dash="dot")
        st.plotly_chart(fig, width="stretch")
        st.caption(_("Losange plein = significatif (padj < 0,05). Sexe : positif = plus exprimé chez les femmes. "
                     "Hormone : positif = monte après traitement. Chromosomes : lu par rapport au premier caryotype du nom "
                     "(XY_vs_XX : positif = plus haut en XY). Maladie : positif = plus haut dans la plaque.",
                     "Filled diamond = significant (padj < 0.05). Sex: positive = higher in females. Hormone: positive = "
                     "goes up after treatment. Chromosomes: read against the second karyotype in the name "
                     "(XY_vs_XX: positive = higher in XY). Disease: positive = higher in plaque."))
        # convergence hormone ↔ sexe
        se = eg[(eg.axis == "sex") & eg.label.str.startswith("GTEx")]
        he = eg[(eg.axis == "hormone") & eg.label.str.contains("E2")]
        if len(se) and len(he) and se.significant.any() and he.significant.any():
            same = np.sign(se.logFC.mean()) == np.sign(he[he.significant].logFC.mean())
            st.success(_("Convergence : l'œstradiol pousse ce gène **dans le même sens** que la différence femmes − hommes.",
                         "Convergence: oestradiol moves this gene **in the same direction** as the female − male difference.")
                       if same else
                       _("Divergence : l'œstradiol pousse ce gène **dans le sens opposé** à la différence femmes − hommes.",
                         "Divergence: oestradiol moves this gene **in the opposite direction** to the female − male difference."))

    st.subheader(_("2. L'ensemble des gènes : ces axes se recoupent-ils ?", "2. All genes: do these axes overlap?"))
    fl = global_flags()
    cnt = pd.DataFrame({
        _("axe", "axis"): [_("Biaisé par le sexe (≥ 2 tissus GTEx)", "Sex-biased (≥ 2 GTEx tissues)"),
                           _("Répond à l'œstradiol", "Responds to oestradiol"), _("Répond aux androgènes", "Responds to androgens"),
                           _("Diffère selon le caryotype (hiPSC)", "Differs by karyotype (hiPSC)"),
                           _("Change dans la plaque (vs tissu intact)", "Changes in plaque (vs intact tissue)"),
                           _("Réponse à la plaque différente F/H", "Plaque response differs F/M")],
        _("gènes significatifs", "significant genes"): [int(fl[c].sum()) for c in ("sex", "E2", "androgen", "chrom", "disease", "sexdis")],
        _("gènes testés", "genes tested"): [int(fl[c].notna().sum()) for c in ("sex", "E2", "androgen", "chrom", "disease", "sexdis")]})
    st.dataframe(cnt, width="stretch", hide_index=True)
    nm = {"sex": _("sexe", "sex"), "E2": _("œstradiol", "oestradiol"), "androgen": _("androgènes", "androgens"),
          "chrom": _("caryotype", "karyotype"), "disease": _("plaque", "plaque"), "sexdis": _("réponse F/H à la plaque", "F/M plaque response")}
    ot = overlap_table()
    ot_show = pd.DataFrame({
        _("croisement", "pair"): [f"{nm[a]} × {nm[b]}" for a, b in zip(ot.a, ot.b)],
        _("en commun", "shared"): ot.both,
        _("attendu au hasard", "expected by chance"): ot.expected.round(1),
        _("odds ratio", "odds ratio"): ot.OR.round(2),
        "p (Fisher)": [f"{p:.1e}" if pd.notna(p) else "—" for p in ot.p],
        _("lecture", "reading"): [(_("recoupement net", "clear overlap") if (pd.notna(p) and p < 0.001 and o > 1) else
                                   _("indice faible (non corrigé pour les 8 tests)", "weak hint (not corrected for the 8 tests)")
                                   if (pd.notna(p) and p < 0.05 and o > 1) else
                                   _("pas de lien démontré", "no demonstrated link")) for o, p in zip(ot.OR, ot.p)]})
    st.dataframe(ot_show, width="stretch", hide_index=True)
    st.markdown(_(
        "**Comment lire ce tableau.** « Attendu au hasard » est le nombre de gènes communs si les deux listes étaient indépendantes. "
        "Un recoupement net n'existe que si « en commun » dépasse nettement cette valeur (odds ratio ≫ 1, p faible).\n\n"
        "**Ce que les données disent, honnêtement :**\n"
        "- **Sexe ↔ chromosomes** : fort recoupement, porté par les gènes du X qui échappent à l'inactivation. "
        "C'est la partie chromosomique de la différence entre sexes.\n"
        "- **Sexe ↔ hormones** : peu ou pas de recoupement mesurable ici. Les expériences hormonales sont faites **in vitro** "
        "sur d'autres types cellulaires et peu de gènes y sont significatifs : cela ne prouve pas l'absence d'effet hormonal.\n"
        "- **Maladie** : la plaque modifie des milliers de gènes, mais ceux-ci ne sont pas particulièrement les gènes biaisés par le sexe. "
        "Aucune réponse à la plaque différente entre femmes et hommes n'est significative : le jeu de données ne compte que "
        "**6 femmes pour 26 hommes** (32 patients), donc la puissance est faible (absence de preuve ≠ preuve d'absence).",
        "**How to read this table.** “Expected by chance” is the number of shared genes if the two lists were independent. "
        "A clear overlap exists only if “shared” clearly exceeds it (odds ratio ≫ 1, low p).\n\n"
        "**What the data say, honestly:**\n"
        "- **Sex ↔ chromosomes**: strong overlap, driven by X-linked genes escaping inactivation. This is the chromosomal "
        "part of the sex difference.\n"
        "- **Sex ↔ hormones**: little or no measurable overlap here. Hormone experiments are **in vitro** on other cell "
        "types and few genes are significant: this does not prove the absence of a hormonal effect.\n"
        "- **Disease**: plaque changes thousands of genes, but they are not particularly the sex-biased genes. No plaque "
        "response differing between women and men is significant: the dataset has only **6 women vs 26 men** (32 patients), so power is "
        "low (absence of evidence ≠ evidence of absence)."))

    st.subheader(_("3. Gènes convergents (plusieurs axes à la fois)", "3. Convergent genes (several axes at once)"))
    axes_c = fl[["sex", "E2", "androgen", "chrom", "disease"]].fillna(False).astype(bool)
    axes_c["hormone"] = axes_c.E2 | axes_c.androgen
    sc = axes_c[["sex", "hormone", "chrom", "disease"]].sum(axis=1)
    top = axes_c.loc[sc[sc >= 2].sort_values(ascending=False).index, ["sex", "hormone", "chrom", "disease"]]
    top.insert(0, _("nb d'axes", "n axes"), sc[top.index])
    top.columns = [top.columns[0], ax("sex"), ax("hormone"), ax("chrom"), ax("disease")]
    st.caption(_(f"{len(top)} gènes touchent au moins 2 axes ; {int((sc >= 3).sum())} en touchent 3 ou plus. Pistes à discuter, à vérifier biologiquement.",
                 f"{len(top)} genes hit at least 2 axes; {int((sc >= 3).sum())} hit 3 or more. Leads to discuss, to be verified biologically."))
    st.dataframe(top.replace({True: "✅", False: ""}), width="stretch")

    with st.expander(_("📚 Quelles données renseignent la maladie ?", "📚 Which data inform disease?")):
        st.markdown(_(
            "- **GSE43292** : plaque carotidienne vs tissu intact du même patient (64 échantillons = 32 patients appariés : 6 femmes, 26 hommes). Donne l'effet de la maladie "
            "et, par interaction, sa différence selon le sexe.\n"
            "- **GSE287081** : surexpression de PLVAP ou FAM110D (gènes liés à l'athérosclérose) dans des cellules endothéliales aortiques humaines : "
            "montre quels gènes ces facteurs de maladie dérégulent.\n"
            "- **GSE171709** : œstradiol sur progéniteurs endothéliaux / musculaires lisses (types cellulaires de la plaque).\n"
            "- **GSE193817** : cellules musculaires lisses aortiques de 151 donneurs (différence de sexe).\n"
            "- Dans l'onglet *IA explicable*, les variables d'athérosclérose pèsent le plus dans le modèle (≈ 67 % de l'importance SHAP).",
            "- **GSE43292**: carotid plaque vs intact tissue from the same patient (64 samples = 32 paired patients: 6 women, 26 men). Gives the disease effect "
            "and, by interaction, how it differs by sex.\n"
            "- **GSE287081**: PLVAP or FAM110D overexpression (atherosclerosis-linked genes) in human aortic endothelial cells: "
            "shows which genes these disease factors deregulate.\n"
            "- **GSE171709**: oestradiol on endothelial / smooth-muscle progenitors (plaque cell types).\n"
            "- **GSE193817**: aortic smooth-muscle cells from 151 donors (sex difference).\n"
            "- In the *Explainable AI* tab, atherosclerosis features carry the most weight in the model (≈ 67% of SHAP importance)."))
with tabs[1]:
    if tabs[1].open:
        _render_tab1()


# ------------------------------------------------------------------ 2. sexe
def _render_tab2():
    if de_sex is not None:
        g = de_sex[de_sex.gene == gene].copy()
        g["label"] = g.dataset + " · " + g.contrast
        g["ci"] = 1.96 * g.se
        fig = px.scatter(g, x="logFC", y="label", error_x="ci", color="significant",
                         title=_(f"{gene} : log2FC femmes − hommes (IC 95 %)",
                                 f"{gene}: log2FC females − males (95% CI)"))
        fig.add_vline(x=0, line_dash="dot")
        st.plotly_chart(fig, width="stretch")
        _dsl = sorted(de_sex.dataset.unique())
        ds = st.selectbox(_("Distribution dans", "Distribution in"), _dsl,
                          index=_dsl.index("GTEx_heart_left_ventricle") if "GTEx_heart_left_ventricle" in _dsl else 0)
        X, m = expr(ds)
        if X is not None and gene in X.index:
            d = pd.DataFrame({"expr": X.loc[gene, m.index].values, "sex": m.sex.values,
                              "condition": m.condition.astype(str).values})
            st.plotly_chart(px.box(d, x="sex", y="expr", color="condition", points="all",
                                   labels={"expr": _("log2 expression", "log2 expression"),
                                           "sex": _("sexe", "sex")}), width="stretch")
        st.dataframe(g[["dataset", "contrast", "logFC", "t", "padj", "significant"]], width="stretch")
with tabs[2]:
    if tabs[2].open:
        _render_tab2()


# ------------------------------------------------------------------ 3. hormones
def _render_tab3():
    if de_h is not None:
        h = de_h[de_h.gene == gene].copy()
        h["label"] = h.dataset + " · " + h.cell_type + " · " + h.contrast
        fig = px.bar(h.sort_values("logFC"), x="logFC", y="label", color="significant", orientation="h",
                     title=_(f"{gene} : réponse aux hormones / surexpressions",
                             f"{gene}: response to hormones / overexpression"))
        st.plotly_chart(fig, width="stretch")
    rec = load("receptor_expression.parquet")
    if rec is not None:
        st.subheader(_("Récepteurs hormonaux par dataset", "Hormone receptors by dataset"))
        st.plotly_chart(px.density_heatmap(rec, x="dataset", y="gene", z="mean_log2", histfunc="avg",
                                           color_continuous_scale="Viridis"), width="stretch")
with tabs[3]:
    if tabs[3].open:
        _render_tab3()


# ------------------------------------------------------------------ 4. chromosomes
def _render_tab4():
    X, m = expr("GSE145079")
    if X is not None and gene in X.index:
        d = pd.DataFrame({"expr": X.loc[gene, m.index].values, "karyotype": m.sex_chrom.values})
        order = ["X0", "XX", "XY", "XXY"]
        st.plotly_chart(px.strip(d, x="karyotype", y="expr", category_orders={"karyotype": order},
                                 labels={"karyotype": _("caryotype", "karyotype")},
                                 title=_(f"{gene} dans les hiPSC isogéniques (log2 CPM)",
                                         f"{gene} in isogenic hiPSCs (log2 CPM)")), width="stretch")
    if not (X is not None and gene in X.index):
        st.info(_("Gène non mesuré dans les hiPSC isogéniques (GSE145079) : pas de graphique caryotype pour ce gène.",
                  "Gene not measured in the isogenic hiPSCs (GSE145079): no karyotype plot for this gene."))
    if de_c is not None:
        st.dataframe(de_c[de_c.gene == gene][["contrast", "logFC", "t", "padj", "significant"]])
    if xdos is not None:
        fig = dosage_histogram(xdos, _("Dosage : log2(XX/XY) — gènes du X vs autosomes",
                                       "Dosage: log2(XX/XY) — X-linked genes vs autosomes"))
        if gene in set(xdos.gene):
            fig.add_vline(x=float(xdos.set_index("gene").loc[gene, "XX_minus_XY"]), line_color="red")
        st.plotly_chart(fig, width="stretch")
with tabs[4]:
    if tabs[4].open:
        _render_tab4()


# ------------------------------------------------------------------ 5. interaction FCG
def _render_tab5():
    X, m = expr("GSE176033")
    if X is not None and gene in X.index:
        d = m.assign(expr=X.loc[gene, m.index].values)
        agg = d.groupby(["tissue", "sex_chrom", "gonad", "hormone"]).expr.agg(["mean", "sem"]).reset_index()
        fig = px.line(agg, x="hormone", y="mean", error_y="sem", color="sex_chrom", line_dash="gonad",
                      facet_col="tissue", markers=True, category_orders={"hormone": ["none", "T", "E2"]},
                      title=_(f"{gene} : graphique d'interaction (lignes non parallèles = interaction)",
                              f"{gene}: interaction plot (non-parallel lines = interaction)"))
        st.plotly_chart(fig, width="stretch")
    if not (X is not None and gene in X.index):
        st.info(_("Ce gène n'est pas dans le modèle murin à quatre génotypes (pas d'orthologue souris 1:1, ou non exprimé "
                  "dans le foie / le tissu adipeux). Pour la question hormone vs chromosome, voir l'onglet Chromosomes "
                  "(humain) et la synthèse de la vue d'ensemble ; essayez ESR1, AR ou DDX3X pour un exemple complet.",
                  "This gene is not in the four-core-genotypes mouse model (no 1:1 mouse ortholog, or not expressed in "
                  "liver / adipose). For hormone vs chromosome see the Chromosomes tab (human) and the overview summary; "
                  "try ESR1, AR or DDX3X for a complete example."))
    if fcg is not None:
        st.dataframe(fcg[fcg.gene == gene].filter(regex="tissue|padj_|frac_|dominant"), width="stretch")
    if fcg_coef is not None:
        st.dataframe(fcg_coef[fcg_coef.gene == gene][["tissue", "coef", "logFC", "padj"]])
with tabs[5]:
    if tabs[5].open:
        _render_tab5()


# ------------------------------------------------------------------ 6. réseau
def _render_tab6():
    if edges is not None:
        sub = edges[(edges.src == gene) | (edges.dst == gene)]
        st.write(_(f"{len(sub)} voisins directs ({sub.etype.value_counts().to_dict()})",
                   f"{len(sub)} direct neighbours ({sub.etype.value_counts().to_dict()})"))
        if len(sub):
            sub = sub.head(80)
            nb = pd.Index(pd.concat([sub.src, sub.dst]).unique())
            ang = np.linspace(0, 2 * np.pi, len(nb), endpoint=False)
            pos = {n: (0.0, 0.0) if n == gene else (np.cos(a), np.sin(a)) for n, a in zip(nb, ang)}
            colors = {"TF_target": "#1f77b4", "ESR1_ChIP": "#d62728", "coexpression": "#aaaaaa"}
            fig = go.Figure()
            for _i, e in sub.iterrows():
                fig.add_trace(go.Scatter(x=[pos[e.src][0], pos[e.dst][0]], y=[pos[e.src][1], pos[e.dst][1]],
                                         mode="lines", line=dict(color=colors.get(e.etype, "#999"), width=1),
                                         hoverinfo="text", text=e.etype, showlegend=False))
            lab = nodes.set_index("gene").label.reindex(nb) if nodes is not None else pd.Series(np.nan, nb)
            fig.add_trace(go.Scatter(x=[pos[n][0] for n in nb], y=[pos[n][1] for n in nb], mode="markers+text",
                                     text=list(nb), textposition="top center",
                                     marker=dict(size=12, color=lab.fillna(0.5).values, colorscale="RdBu_r",
                                                 cmin=0, cmax=1, line=dict(width=1)), showlegend=False))
            fig.update_layout(height=650, xaxis_visible=False, yaxis_visible=False,
                              title=_("Bleu foncé = TF→cible · rouge = ESR1 ChIP · gris = co-expression ; "
                                      "couleur du nœud = biais sexuel GTEx (rouge = oui)",
                                      "Dark blue = TF→target · red = ESR1 ChIP · grey = co-expression; "
                                      "node colour = GTEx sex bias (red = yes)"))
            st.plotly_chart(fig, width="stretch")
            st.dataframe(sub)
        else:
            st.info(_("Aucun lien répertorié pour ce gène (ni TF→cible, ni ESR1 ChIP-seq, ni co-expression forte). "
                      "Essayez ESR1 ou un gène très étudié.",
                      "No link recorded for this gene (no TF→target, ESR1 ChIP-seq or strong co-expression). "
                      "Try ESR1 or a well-studied gene."))
with tabs[6]:
    if tabs[6].open:
        _render_tab6()


# ------------------------------------------------------------------ 7. IA explicable
def _render_tab7():
    if metrics is not None:
        n_seeds = metrics.seed.nunique()
        st.subheader(_(f"Comparaison des modèles (ensemble de test, {n_seeds} graines)",
                       f"Model comparison (held-out test set, {n_seeds} seeds)"))
        st.plotly_chart(px.box(metrics.melt(id_vars=["model", "seed"]), x="model", y="value", color="variable",
                               points="all", labels={"value": _("score", "score"), "model": _("modèle", "model"),
                                                     "variable": _("métrique", "metric")}), width="stretch")

        # ---- explication des performances (point soulevé en relecture)
        lab = nodes.label.dropna() if nodes is not None and "label" in nodes else pd.Series(dtype=float)
        prev = float(lab.mean()) if len(lab) else 0.028
        n_pos = int(lab.sum()) if len(lab) else 172
        n_lab = len(lab) if len(lab) else 6050
        summ = metrics.groupby("model")[["AUROC", "AUPRC"]].agg(["mean", "std"])
        tbl = pd.DataFrame({
            _("modèle", "model"): summ.index,
            "AUROC": [f"{nf(a)} ± {nf(s)}" for a, s in zip(summ[("AUROC", "mean")], summ[("AUROC", "std")])],
            "AUPRC": [f"{nf(a)} ± {nf(s)}" for a, s in zip(summ[("AUPRC", "mean")], summ[("AUPRC", "std")])],
            _("AUPRC / hasard", "AUPRC / chance"): [f"× {nf(a / prev, 1)}" for a in summ[("AUPRC", "mean")]]})
        tbl.loc[len(tbl)] = [_("hasard", "chance"), nf(0.5), nf(prev), "× 1,0" if LANG == "fr" else "× 1.0"]
        st.dataframe(tbl.set_index(tbl.columns[0]), width="stretch")

        homo = prev
        if edges is not None and nodes is not None:
            lbl = nodes.set_index("gene").label
            ee = edges.assign(ls=edges.src.map(lbl), ld=edges.dst.map(lbl)).dropna(subset=["ls", "ld"])
            if (ee.ls == 1).any():
                homo = float(ee[ee.ls == 1].ld.mean())  # P(voisin positif | gène positif)

        with st.expander(_("📖 Comment lire ces performances ? (AUPRC faible, GAT/GCN ≤ XGBoost)",
                           "📖 How to read these results (low AUPRC; GAT/GCN not better than XGBoost)"), expanded=True):
            te_pos = max(round(n_pos * 0.15), 1)
            st.markdown(_(f"""
**1. L'AUPRC « faible » est à comparer au hasard, pas à 1.**
Seuls **{n_pos} gènes sur {str(n_lab).replace('.','')[:-3] + ' ' + str(n_lab)[-3:] if n_lab >= 1000 else n_lab}** sont positifs (**{nf(prev * 100, 1)} %**). Pour l'AUPRC, un modèle aléatoire obtient
précisément la **prévalence** ({nf(prev)}), pas 0,5 comme pour l'AUROC. Nos modèles atteignent 0,10–0,13, soit
**environ 4 fois le hasard**. Sur une tâche aussi déséquilibrée, des valeurs absolues basses sont attendues.

**2. Le plafond de la tâche est bas par construction.**
- Les étiquettes viennent d'un test statistique GTEx (significatif dans ≥ 2 tissus) : elles dépendent de la
  **puissance statistique** et d'un seuil, donc contiennent du bruit d'étiquetage.
- Aucune variable issue du contraste de sexe GTEx n'est fournie au modèle (sinon **fuite d'information**) ;
  les gènes du chrY, triviaux, sont exclus. Le modèle doit prédire le biais sexuel humain *uniquement* à partir
  des réponses hormonales, chromosomiques (hiPSC, FCG souris) et de la structure du réseau : un signal indirect.

**3. L'estimation est bruitée.** L'ensemble de test ne contient qu'environ **{te_pos} gènes positifs** (15 % de {n_pos}) ;
un seul gène mal classé déplace sensiblement l'AUPRC. Les écarts-types entre graines (±0,01 à ±0,04) sont du même ordre
que les écarts entre modèles : **aucune différence d'AUPRC entre XGBoost, XGBoost + voisins, GCN et GAT n'est démontrée**.

**4. Pourquoi les modèles plus complexes ne font pas mieux** (explications plausibles, non testées une à une) :
- peu de positifs ({n_pos}) pour beaucoup de paramètres : un GAT à 4 têtes sur-apprend, ce qui se voit à son AUROC plus
  bas et plus variable ;
- le graphe apporte peu d'information : le SHAP attribue ≈ 2 % de l'importance aux variables du graphe, et les
  voisins d'un gène positif ne sont positifs que dans {nf(homo * 100, 1)} % des cas (contre {nf(prev * 100, 1)} % en
  moyenne) : un signal réel mais modeste, insuffisant pour que l'attention du GAT apporte un gain ;
- sur des données **tabulaires**, de petite taille et hétérogènes, les arbres boostés (XGBoost) restent très
  compétitifs face aux réseaux de neurones, résultat bien documenté ;
- une bonne part du signal est portée par des variables simples (expression moyenne, effet plaque), qu'un arbre
  exploite directement.

**À retenir :** c'est un résultat de comparaison honnête, pas un échec. Il justifie de retenir le modèle le plus simple
(XGBoost) pour l'interprétation par SHAP. Le modèle **hiérarchise des hypothèses** ; il ne démontre aucune causalité.
""", f"""
**1. A "low" AUPRC must be compared with chance, not with 1.**
Only **{n_pos} of {n_lab:,} genes** are positives (**{prev:.1%}**). For AUPRC, a random classifier scores exactly the
**prevalence** ({nf(prev)}), not 0.5 as for AUROC. Our models reach 0.10–0.13, i.e. **about 4× chance**. On such an
imbalanced task, low absolute values are expected.

**2. The ceiling of the task is low by design.**
- Labels come from a GTEx statistical test (significant in ≥ 2 tissues): they depend on **statistical power** and on
  a threshold, so they carry labelling noise.
- No feature derived from the GTEx sex contrast is given to the model (that would be **information leakage**), and
  trivial chrY genes are excluded. The model must predict human sex bias *only* from hormone responses, chromosome
  effects (hiPSC, mouse FCG) and network structure: an indirect signal.

**3. The estimate is noisy.** The test set holds only about **{te_pos} positive genes** (15% of {n_pos}); a single
misclassified gene visibly moves the AUPRC. Standard deviations across seeds (±0.01 to ±0.04) are of the same order as
the gaps between models: **no AUPRC difference between XGBoost, XGBoost + neighbours, GCN and GAT is demonstrated**.

**4. Why more complex models do not do better** (plausible explanations, not individually tested):
- few positives ({n_pos}) for many parameters: a 4-head GAT overfits, visible in its lower and more variable AUROC;
- the graph adds little information: SHAP gives ≈ 2% of importance to graph features, and neighbours of a positive
  gene are positive in only {nf(homo * 100, 1)}% of cases (vs {nf(prev * 100, 1)}% on average): a real but modest signal,
  too weak for GAT attention to bring a gain;
- on small, heterogeneous **tabular** data, gradient-boosted trees (XGBoost) remain very competitive against neural
  networks, a well-documented result;
- much of the signal sits in simple variables (mean expression, plaque effect) that a tree exploits directly.

**Take-away:** this is an honest comparison result, not a failure. It justifies keeping the simplest model (XGBoost)
for SHAP interpretation. The model **prioritises hypotheses**; it demonstrates no causality.
"""))
    if shap_fam is not None:
        st.plotly_chart(px.pie(shap_fam, names=shap_fam.columns[0], values="share",
                               title=_("Part de l'importance SHAP par famille de facteurs",
                                       "Share of SHAP importance by factor family")), width="stretch")
    if shap_v is not None and gene not in set(shap_v.gene):
        st.info(_("Ce gène n'est pas dans le graphe d'apprentissage : pas d'explication SHAP locale.",
                  "This gene is not in the training graph: no local SHAP explanation."))
    if shap_v is not None and gene in set(shap_v.gene):
        s = shap_v.set_index("gene").loc[gene].sort_values(key=np.abs, ascending=False).head(15)
        st.plotly_chart(px.bar(x=s.values, y=s.index, orientation="h",
                               title=_(f"SHAP local : pourquoi le modèle classe {gene} ainsi",
                                       f"Local SHAP: why the model ranks {gene} this way"),
                               labels={"x": _("contribution (log-odds)", "contribution (log-odds)"), "y": ""}),
                        width="stretch")
with tabs[7]:
    if tabs[7].open:
        _render_tab7()


# ------------------------------------------------------------------ 8. CVAE
def _render_tab8():
    if cvae is not None:
        c = cvae[cvae.gene == gene]
        if len(c):
            st.plotly_chart(px.bar(c, x="effect", y="delta_log2", color="tissue", barmode="group",
                                   title=_(f"{gene} : effet contrefactuel estimé par le CVAE (log2)",
                                           f"{gene}: counterfactual effect estimated by the CVAE (log2)"),
                                   labels={"effect": _("effet", "effect"), "tissue": _("tissu", "tissue")}),
                            width="stretch")
        if not len(c):
            st.info(_("Ce gène n'est pas dans le CVAE (modélisé uniquement pour les gènes à orthologue souris 1:1 exprimés). "
                      "Le classement ci-dessous reste consultable.",
                      "This gene is not in the CVAE (modelled only for expressed 1:1 mouse orthologs). "
                      "The ranking below remains available."))
        eff = st.selectbox(_("Top gènes pour l'effet", "Top genes for the effect"), sorted(cvae.effect.unique()))
        top = cvae[cvae.effect == eff].assign(a=lambda d: d.delta_log2.abs()).nlargest(30, "a")
        st.dataframe(top[["gene", "tissue", "delta_log2"]])

        # ---- validation des contrefactuels (point soulevé en relecture)
        vx, pc, v0 = load("cvae/validation_extended.csv"), load("cvae/positive_controls.csv"), load("cvae/validation.csv")
        with st.expander(_("✅ Comment les prédictions contrefactuelles ont-elles été validées ?",
                           "✅ How were the counterfactual predictions validated?"), expanded=True):
            st.markdown(_("""
**Le problème.** Un contrefactuel (« cette même souris, mais XY au lieu de XX ») n'est **jamais observable** : il n'existe
pas de vérité terrain individuelle. La validation est donc **indirecte**, en trois contrôles :

1. **Accord avec un modèle linéaire indépendant dans sa forme** (modèle limma-like de l'étape 5, ajusté sur les mêmes
   souris) : corrélation, concordance de signe et recouvrement des gènes les plus touchés (tableau ci-dessous).
2. **Contrôles positifs biologiques** pour XX → XY : *DDX3Y* (gène du chrY) doit **monter** et *XIST* (inactivation du X)
   doit **baisser**.
3. **Désentrelacement** : l'espace latent ne doit pas séparer les conditions (graphique du bas), sinon l'effet des
   conditions passerait par `z` et non par le décodeur.
""", """
**The problem.** A counterfactual ("this very mouse, but XY instead of XX") is **never observable**: there is no
individual ground truth. Validation is therefore **indirect**, through three checks:

1. **Agreement with a linear model of a different form** (the limma-like model of step 5, fitted on the same mice):
   correlation, sign agreement and overlap of the most affected genes (table below).
2. **Biological positive controls** for XX → XY: *DDX3Y* (chrY gene) must **go up** and *XIST* (X inactivation)
   must **go down**.
3. **Disentanglement**: the latent space must not separate the conditions (plot at the bottom); otherwise condition
   effects would pass through `z` rather than through the decoder.
"""))
            if vx is not None:
                names = {"chrom_XX_to_XY": _("XX → XY", "XX → XY"), "gonad_ov_to_testes": _("ovaires → testicules", "ovaries → testes"),
                         "hormone_none_to_E2": _("rien → œstradiol", "none → oestradiol"),
                         "hormone_none_to_T": _("rien → testostérone", "none → testosterone")}
                t = vx.assign(effect=vx.effect.map(names))
                t.columns = [_("tissu", "tissue"), _("effet", "effect"), _("n gènes", "n genes"), _("r de Pearson", "Pearson r"),
                             _("ρ de Spearman", "Spearman ρ"), _("même signe (tous)", "same sign (all)"),
                             _("même signe (10 % plus forts)", "same sign (top 10%)"),
                             _("recouvrement top 100", "top-100 overlap"), _("pente", "slope")]
                st.dataframe(t, width="stretch", hide_index=True)
            elif v0 is not None:
                st.dataframe(v0, width="stretch", hide_index=True)
            if pc is not None:
                st.markdown(_("**Contrôles positifs (XX → XY)**", "**Positive controls (XX → XY)**"))
                pc2 = pc.assign(ok=pc.ok.map({True: "✅", False: "❌"}))
                pc2.columns = [_("tissu", "tissue"), _("gène", "gene"), _("signe attendu", "expected sign"),
                               "Δ log2", _("conforme", "as expected")]
                st.dataframe(pc2, width="stretch", hide_index=True)
            st.markdown(_("""
**Limites à citer.**
- L'accord avec le modèle linéaire montre une **cohérence interne** (mêmes données), pas une validation externe
  indépendante.
- L'effet gonadique est très bien reproduit (r ≈ 0,96–0,97) ; l'effet chromosomique XX → XY l'est le moins (r = 0,64–0,68),
  logiquement : il est minuscule dans ces données (6–8 gènes significatifs).
- La **pente < 1** indique que le CVAE **sous-estime l'amplitude** des effets (rétrécissement dû à la régularisation) :
  utiliser les classements et les signes, pas les valeurs absolues.
- Prochaine étape naturelle : validation externe (animaux mis de côté, autre jeu de données FCG).
""", """
**Limitations to state.**
- Agreement with the linear model shows **internal consistency** (same data), not independent external validation.
- The gonadal effect is reproduced very well (r ≈ 0.96–0.97); the XX → XY chromosomal effect least well (r = 0.64–0.68),
  as expected: it is tiny in these data (6–8 significant genes).
- A **slope < 1** means the CVAE **underestimates effect size** (shrinkage from regularisation): use rankings and
  signs, not absolute values.
- Natural next step: external validation (held-out animals, another FCG dataset).
"""))
    lat = load("cvae/latent.parquet")
    if lat is not None:
        st.plotly_chart(px.scatter(lat, x="z0", y="z1", color="hormone", symbol="sex_chrom", facet_col="tissue",
                                   title=_("Espace latent : idéalement SANS structure liée aux conditions",
                                           "Latent space: ideally WITHOUT structure linked to the conditions")),
                        width="stretch")
with tabs[8]:
    if tabs[8].open:
        _render_tab8()


# ------------------------------------------------------------------ 9. enrichissements
def _render_tab9():
    if enr is not None:
        q = st.selectbox(_("Liste de gènes", "Gene list"), sorted(enr["query"].unique()))
        e = enr[enr["query"] == q].sort_values("Adjusted P-value").head(25)
        e["-log10 padj"] = -np.log10(e["Adjusted P-value"])
        st.plotly_chart(px.bar(e, x="-log10 padj", y="Term", color="Gene_set", orientation="h", height=700),
                        width="stretch")
        hits = enr[enr.Genes.str.contains(rf"(?:^|;){gene}(?:;|$)", regex=True)]
        st.write(_(f"Voies contenant {gene} :", f"Pathways containing {gene}:"))
        st.dataframe(hits[["query", "Term", "Adjusted P-value"]].head(50))
with tabs[9]:
    if tabs[9].open:
        _render_tab9()


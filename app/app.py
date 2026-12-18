"""Application de visualisation des gènes — sexe, hormones, chromosomes, interaction, réseau, IA.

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


@st.cache_data
def load(rel: str):
    p = RES / rel
    if not p.exists():
        return None
    return pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)


@st.cache_data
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

# ------------------------------------------------------------------ barre latérale
st.sidebar.title("🧬 Explorateur de gènes")
default = all_genes.index("KDM6A") if "KDM6A" in all_genes else 0
gene = st.sidebar.selectbox("Gène", all_genes, index=default)
st.sidebar.caption("Exemples : XIST, KDM6A, KDM5C, DDX3X, ESR1, AR, PGR, GREB1, PLVAP")
if fcg is not None and gene in set(fcg.gene):
    row = fcg[fcg.gene == gene]
    st.sidebar.markdown("**Facteur dominant (FCG souris)**")
    for _, r in row.iterrows():
        st.sidebar.write(f"{r.tissue} : `{r.dominant_factor}`")

tabs = st.tabs(["Vue d'ensemble", "Sexe (humain)", "Hormones", "Chromosomes", "Hormone × chromosome",
                "Réseau", "IA explicable", "CVAE contrefactuel", "Enrichissements"])

# ------------------------------------------------------------------ 1. vue d'ensemble
with tabs[0]:
    st.header(gene)
    c1, c2, c3, c4 = st.columns(4)
    if de_sex is not None:
        g = de_sex[(de_sex.gene == gene) & de_sex.dataset.str.startswith("GTEx")]
        c1.metric("Tissus GTEx biaisés par le sexe", f"{int(g.significant.sum())} / {len(g)}")
        if len(g):
            c2.metric("Chromosome", g.chrom_class.iloc[0])
    if de_h is not None:
        c3.metric("Contrastes hormonaux significatifs", int(de_h[de_h.gene == gene].significant.sum()))
    if pred is not None and gene in set(pred.gene):
        c4.metric("P(biais sexuel) — GAT", f"{pred.set_index('gene').loc[gene, 'p_gat']:.2f}")
    if fcg is not None:
        f = fcg[fcg.gene == gene]
        if len(f):
            mf = f.melt(id_vars="tissue", value_vars=["frac_chrom", "frac_hormone", "frac_gonad",
                                                       "frac_interaction", "frac_residual"])
            mf["variable"] = mf.variable.str.replace("frac_", "")
            st.plotly_chart(px.bar(mf, x="tissue", y="value", color="variable", barmode="stack",
                                   title="Décomposition de la variance (souris FCG)",
                                   labels={"value": "part de variance"}), width="stretch")
            st.info("Réponse à la question centrale : la barre ci-dessus montre, pour ce gène, la part "
                    "attribuable au complément chromosomique, aux hormones, à la gonade et à leur "
                    "interaction (modèle murin). Les onglets suivants confrontent ces résultats aux "
                    "données humaines.")
        else:
            st.warning(
                f"Pas de décomposition de variance pour **{gene}** : ce gène n'a pas d'orthologue souris "
                f"1:1, et le modèle à quatre génotypes n'existe que chez la souris. "
                f"{fcg.gene.nunique():,} gènes sur les 9 917 mesurés sont couverts.".replace(",", " "))
            st.caption("Essayez ESR1, AR ou DDX3X pour voir la décomposition complète.")
            st.info("Les huit autres onglets restent complets pour ce gène : ils reposent sur les "
                    "données humaines, qui ne dépendent pas de cet appariement.")

# ------------------------------------------------------------------ 2. sexe
with tabs[1]:
    if de_sex is not None:
        g = de_sex[de_sex.gene == gene].copy()
        g["label"] = g.dataset + " · " + g.contrast
        g["ci"] = 1.96 * g.se
        fig = px.scatter(g, x="logFC", y="label", error_x="ci", color="significant",
                         title=f"{gene} : log2FC femmes − hommes (IC 95 %)")
        fig.add_vline(x=0, line_dash="dot")
        st.plotly_chart(fig, width="stretch")
        ds = st.selectbox("Distribution dans", [d for d in sorted(de_sex.dataset.unique())])
        X, m = expr(ds)
        if X is not None and gene in X.index:
            d = pd.DataFrame({"expr": X.loc[gene, m.index].values, "sex": m.sex.values,
                              "condition": m.condition.astype(str).values})
            st.plotly_chart(px.box(d, x="sex", y="expr", color="condition", points="all",
                                   labels={"expr": "log2 expression"}), width="stretch")
        st.dataframe(g[["dataset", "contrast", "logFC", "t", "padj", "significant"]], width="stretch")

# ------------------------------------------------------------------ 3. hormones
with tabs[2]:
    if de_h is not None:
        h = de_h[de_h.gene == gene].copy()
        h["label"] = h.dataset + " · " + h.cell_type + " · " + h.contrast
        fig = px.bar(h.sort_values("logFC"), x="logFC", y="label", color="significant", orientation="h",
                     title=f"{gene} : réponse aux hormones / surexpressions")
        st.plotly_chart(fig, width="stretch")
    rec = load("receptor_expression.parquet")
    if rec is not None:
        st.subheader("Récepteurs hormonaux par dataset")
        st.plotly_chart(px.density_heatmap(rec, x="dataset", y="gene", z="mean_log2", histfunc="avg",
                                           color_continuous_scale="Viridis"), width="stretch")

# ------------------------------------------------------------------ 4. chromosomes
with tabs[3]:
    X, m = expr("GSE145079")
    if X is not None and gene in X.index:
        d = pd.DataFrame({"expr": X.loc[gene, m.index].values, "karyotype": m.sex_chrom.values})
        order = ["X0", "XX", "XY", "XXY"]
        st.plotly_chart(px.strip(d, x="karyotype", y="expr", category_orders={"karyotype": order},
                                 title=f"{gene} dans les hiPSC isogéniques (log2 CPM)"), width="stretch")
    if de_c is not None:
        st.dataframe(de_c[de_c.gene == gene][["contrast", "logFC", "t", "padj", "significant"]])
    if xdos is not None:
        fig = px.histogram(xdos[xdos.chrom_class.isin(["X", "autosome"])], x="XX_minus_XY", color="chrom_class",
                           barmode="overlay", histnorm="probability density", nbins=120,
                           title="Dosage : log2(XX/XY) — gènes du X vs autosomes")
        if gene in set(xdos.gene):
            fig.add_vline(x=float(xdos.set_index("gene").loc[gene, "XX_minus_XY"]), line_color="red")
        st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ 5. interaction FCG
with tabs[4]:
    X, m = expr("GSE176033")
    if X is not None and gene in X.index:
        d = m.assign(expr=X.loc[gene, m.index].values)
        agg = d.groupby(["tissue", "sex_chrom", "gonad", "hormone"]).expr.agg(["mean", "sem"]).reset_index()
        fig = px.line(agg, x="hormone", y="mean", error_y="sem", color="sex_chrom", line_dash="gonad",
                      facet_col="tissue", markers=True, category_orders={"hormone": ["none", "T", "E2"]},
                      title=f"{gene} : graphique d'interaction (lignes non parallèles = interaction)")
        st.plotly_chart(fig, width="stretch")
    if fcg is not None:
        st.dataframe(fcg[fcg.gene == gene].filter(regex="tissue|padj_|frac_|dominant"), width="stretch")
    if fcg_coef is not None:
        st.dataframe(fcg_coef[fcg_coef.gene == gene][["tissue", "coef", "logFC", "padj"]])

# ------------------------------------------------------------------ 6. réseau
with tabs[5]:
    if edges is not None:
        sub = edges[(edges.src == gene) | (edges.dst == gene)]
        st.write(f"{len(sub)} voisins directs ({sub.etype.value_counts().to_dict()})")
        if len(sub):
            sub = sub.head(80)
            nb = pd.Index(pd.concat([sub.src, sub.dst]).unique())
            ang = np.linspace(0, 2 * np.pi, len(nb), endpoint=False)
            pos = {n: (0.0, 0.0) if n == gene else (np.cos(a), np.sin(a)) for n, a in zip(nb, ang)}
            colors = {"TF_target": "#1f77b4", "ESR1_ChIP": "#d62728", "coexpression": "#aaaaaa"}
            fig = go.Figure()
            for _, e in sub.iterrows():
                fig.add_trace(go.Scatter(x=[pos[e.src][0], pos[e.dst][0]], y=[pos[e.src][1], pos[e.dst][1]],
                                         mode="lines", line=dict(color=colors.get(e.etype, "#999"), width=1),
                                         hoverinfo="text", text=e.etype, showlegend=False))
            lab = nodes.set_index("gene").label.reindex(nb) if nodes is not None else pd.Series(np.nan, nb)
            fig.add_trace(go.Scatter(x=[pos[n][0] for n in nb], y=[pos[n][1] for n in nb], mode="markers+text",
                                     text=list(nb), textposition="top center",
                                     marker=dict(size=12, color=lab.fillna(0.5).values, colorscale="RdBu_r",
                                                 cmin=0, cmax=1, line=dict(width=1)), showlegend=False))
            fig.update_layout(height=650, xaxis_visible=False, yaxis_visible=False,
                              title="Bleu foncé = TF→cible · rouge = ESR1 ChIP · gris = co-expression ; "
                                    "couleur du nœud = biais sexuel GTEx (rouge = oui)")
            st.plotly_chart(fig, width="stretch")
            st.dataframe(sub)

# ------------------------------------------------------------------ 7. IA explicable
with tabs[6]:
    if metrics is not None:
        st.subheader("Comparaison des modèles (ensemble de test, 5 graines)")
        st.plotly_chart(px.box(metrics.melt(id_vars=["model", "seed"]), x="model", y="value", color="variable",
                               points="all"), width="stretch")
    if shap_fam is not None:
        st.plotly_chart(px.pie(shap_fam, names=shap_fam.columns[0], values="share",
                               title="Part de l'importance SHAP par famille de facteurs"), width="stretch")
    if shap_v is not None and gene in set(shap_v.gene):
        s = shap_v.set_index("gene").loc[gene].sort_values(key=np.abs, ascending=False).head(15)
        st.plotly_chart(px.bar(x=s.values, y=s.index, orientation="h",
                               title=f"SHAP local : pourquoi le modèle classe {gene} ainsi",
                               labels={"x": "contribution (log-odds)", "y": ""}), width="stretch")

# ------------------------------------------------------------------ 8. CVAE
with tabs[7]:
    if cvae is not None:
        c = cvae[cvae.gene == gene]
        if len(c):
            st.plotly_chart(px.bar(c, x="effect", y="delta_log2", color="tissue", barmode="group",
                                   title=f"{gene} : effet contrefactuel estimé par le CVAE (log2)"),
                            width="stretch")
        eff = st.selectbox("Top gènes pour l'effet", sorted(cvae.effect.unique()))
        top = cvae[cvae.effect == eff].assign(a=lambda d: d.delta_log2.abs()).nlargest(30, "a")
        st.dataframe(top[["gene", "tissue", "delta_log2"]])
    lat = load("cvae/latent.parquet")
    if lat is not None:
        st.plotly_chart(px.scatter(lat, x="z0", y="z1", color="hormone", symbol="sex_chrom", facet_col="tissue",
                                   title="Espace latent : idéalement SANS structure liée aux conditions"),
                        width="stretch")

# ------------------------------------------------------------------ 9. enrichissements
with tabs[8]:
    if enr is not None:
        q = st.selectbox("Liste de gènes", sorted(enr["query"].unique()))
        e = enr[enr["query"] == q].sort_values("Adjusted P-value").head(25)
        e["-log10 padj"] = -np.log10(e["Adjusted P-value"])
        st.plotly_chart(px.bar(e, x="-log10 padj", y="Term", color="Gene_set", orientation="h", height=700),
                        width="stretch")
        hits = enr[enr.Genes.str.contains(rf"(?:^|;){gene}(?:;|$)", regex=True)]
        st.write(f"Voies contenant {gene} :")
        st.dataframe(hits[["query", "Term", "Adjusted P-value"]].head(50))

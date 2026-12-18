"""Étape 6e — [Outil D] Export d'un modèle en étoile (CSV) pour Power BI.

Tables produites dans powerbi/ :
  dim_gene.csv           gène, chromosome, type, candidat échappement X, prédictions GNN
  dim_dataset.csv        dataset, organisme, technologie, rôle
  fact_de.csv            tous les résultats différentiels (sexe, hormone, chromosome, plaque)
  fact_fcg.csv           parts de variance chromosome / hormone / gonade / interaction (FCG)
  fact_expr_stats.csv    moyennes par dataset x gène x sexe x condition (sortie Spark)
  fact_shap.csv          importance SHAP par feature et famille
  fact_cvae.csv          effets contrefactuels CVAE
  fact_model_metrics.csv performances XGBoost / GCN / GAT
Relations à créer dans Power BI : dim_gene[gene] 1—* fact_*[gene] ; dim_dataset[dataset] 1—* fact_de[dataset]
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import CFG, HARM, PBI, RES, gene_annotation, log  # noqa: E402


def w(df: pd.DataFrame, name: str):
    df.to_csv(PBI / f"{name}.csv", index=False)
    log(f"powerbi/{name}.csv  {len(df):,} lignes")


def maybe(p: Path):
    return pd.read_parquet(p) if p.exists() else None


def main():
    de = []
    for f, kind in (("de_sex", "sex"), ("de_hormone", "hormone"), ("de_chromosome", "chromosome")):
        d = maybe(RES / f"{f}.parquet")
        if d is not None:
            d = d.assign(analysis=kind)
            if "cell_type" not in d:
                d["cell_type"] = ""
            de.append(d[["gene", "dataset", "analysis", "contrast", "cell_type", "logFC", "t", "pval", "padj",
                         "AveExpr", "significant", "chrom_class"]])
    de = pd.concat(de, ignore_index=True)
    de.loc[de.contrast.str.startswith("plaque"), "analysis"] = "atherosclerosis"
    de["direction"] = de.logFC.gt(0).map({True: "up", False: "down"})
    w(de, "fact_de")

    genes = pd.Index(de.gene.unique())
    ann = gene_annotation().drop_duplicates("symbol").set_index("symbol")
    dim = pd.DataFrame({"gene": genes, "chrom": genes.map(ann.chrom), "chrom_class": genes.map(ann.chrom_class),
                        "gene_type": genes.map(ann.gene_type)})
    xd = maybe(RES / "x_dosage.parquet")
    if xd is not None:
        dim = dim.merge(xd[["gene", "escape_candidate", "XX_minus_XY"]], on="gene", how="left")
    pr = maybe(RES / "gnn" / "predictions.parquet")
    if pr is not None:
        dim = dim.merge(pr.drop(columns=["chrom_class"]), on="gene", how="left")
    w(dim, "dim_gene")

    w(pd.DataFrame([{"dataset": k, **v} for k, v in CFG["datasets"].items()]), "dim_dataset")

    fcg = maybe(RES / "fcg_anova.parquet")
    if fcg is not None:
        w(fcg, "fact_fcg")
    gs = HARM / "gene_stats"
    if gs.exists():
        st = pd.read_parquet(gs)
        w(st[st.gene.isin(genes)], "fact_expr_stats")
    for p, name in ((RES / "gnn" / "shap_importance.csv", "fact_shap"),
                    (RES / "gnn" / "metrics.csv", "fact_model_metrics")):
        if p.exists():
            w(pd.read_csv(p), name)
    cv = maybe(RES / "cvae" / "counterfactual_effects.parquet")
    if cv is not None:
        w(cv, "fact_cvae")


if __name__ == "__main__":
    main()

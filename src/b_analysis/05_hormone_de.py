"""Étape 3 — Régulation hormonale (œstradiol, androgènes) dans plusieurs types cellulaires.

  GSE171709 : E2 30 h vs 0 h, séparément pour progéniteurs SMC et EC
              ⚠ pas de contrôle véhicule à 30 h : l'effet E2 est confondu avec le temps de culture.
  GSE115112 : E2 6 h et 24 h vs contrôle, apparié par donneuse
  GSE86457  : DHT / testostérone / R1881 (chaque dose) vs DMSO, ajusté sur le lot
  GSE287081 : surexpression PLVAP / FAM110D vs contrôle dans HAEC et TeloHAEC (gènes athérosclérose)
Sorties : results/de_hormone.parquet, results/receptor_expression.parquet
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (MIN_LFC, PADJ, PROC, RES, filter_expressed, gene_annotation, lm_fit, log,  # noqa: E402
                    log2cpm, make_design, save)

RECEPTORS = ["ESR1", "ESR2", "GPER1", "AR", "PGR", "SRD5A1", "SRD5A2", "CYP19A1", "HSD17B1", "NCOA1", "NCOA3"]


def load(ds):
    return pd.read_parquet(PROC / ds / "expr.parquet"), pd.read_parquet(PROC / ds / "meta.parquet").set_index("sample_id")


def tag(r, ds, contrast, cell):
    r = r.copy()
    r["dataset"], r["contrast"], r["cell_type"] = ds, contrast, cell
    return r


def gse171709():
    X, m = load("GSE171709")
    out = []
    for cell, mm in m.groupby("cell_type"):
        Y = X[mm.index]
        Y = Y[Y.mean(axis=1) > np.percentile(Y.mean(axis=1), 20)]
        d = make_design(mm, ["hormone"], ref={"hormone": "none"})
        out.append(tag(lm_fit(Y, d, ["hormone[E2]"]), "GSE171709", "E2_30h_vs_0h", cell))
    return out


def gse115112():
    X, m = load("GSE115112")
    m = m[m.condition != "primary"]
    Y = log2cpm(filter_expressed(X[m.index]))
    d = make_design(m, ["condition", "donor"], ref={"condition": "control"})
    r = lm_fit(Y, d, ["condition[E2_6h]", "condition[E2_24h]"])
    return [tag(r[r.coef == c], "GSE115112", c.split("[")[1][:-1] + "_vs_control", "breast_organoid")
            for c in r.coef.unique()]


def gse86457():
    X, m = load("GSE86457")
    m = m[m.hormone.isin(["none", "DHT", "T", "R1881"])]
    Y = log2cpm(filter_expressed(X[m.index]))
    d = make_design(m, ["condition", "batch"], ref={"condition": "DMSO"})
    coefs = [c for c in d.columns if c.startswith("condition[")]
    r = lm_fit(Y, d, coefs)
    return [tag(r[r.coef == c], "GSE86457", c.split("[")[1][:-1] + "_vs_DMSO", "neural_stem_cell") for c in coefs]


def gse287081():
    X, m = load("GSE287081")
    out = []
    for cell, mm in m.groupby("cell_type"):
        Y = log2cpm(filter_expressed(X[mm.index]))
        d = make_design(mm, ["condition"], ref={"condition": "CTL"})
        coefs = [c for c in d.columns if c.startswith("condition[")]
        r = lm_fit(Y, d, coefs)
        out += [tag(r[r.coef == c], "GSE287081", "oe" + c.split("[")[1][:-1] + "_vs_CTL", cell) for c in coefs]
    return out


def receptor_table():
    """Expression des récepteurs hormonaux dans chaque dataset (log2 normalisé)."""
    rows = []
    for p in PROC.iterdir():
        if not (p / "expr.parquet").exists():
            continue
        X, m = load(p.name)
        Y = log2cpm(X) if m.value_type.iloc[0] == "counts" else (np.log2(X + 1) if m.value_type.iloc[0] == "tpm" else X)
        for g in RECEPTORS:
            if g in Y.index:
                for cond, idx in m.groupby(m.condition.fillna("all")).groups.items():
                    rows.append((p.name, g, cond, float(Y.loc[g, idx].mean()), len(idx)))
    return pd.DataFrame(rows, columns=["dataset", "gene", "condition", "mean_log2", "n"])


def main():
    res = []
    for f in (gse171709, gse115112, gse86457, gse287081):
        try:
            res += f()
        except FileNotFoundError as e:
            log(f"ignoré : {e}")
    df = pd.concat(res, ignore_index=True)
    ann = gene_annotation().drop_duplicates("symbol").set_index("symbol")
    df["chrom_class"] = df.gene.map(ann.chrom_class).fillna("unknown")
    df["significant"] = (df.padj < PADJ) & (df.logFC.abs() > MIN_LFC)
    save(df, RES / "de_hormone.parquet")
    save(receptor_table(), RES / "receptor_expression.parquet")
    print(df.groupby(["dataset", "cell_type", "contrast"]).significant.sum().to_string())


if __name__ == "__main__":
    main()

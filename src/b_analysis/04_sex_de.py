"""Étape 2 — Différences d'expression selon le sexe (humain).

Contrastes (logFC = femmes - hommes, log2) :
  GTEx (5 tissus cœur/artères) : ~ sexe + âge + RIN + temps d'ischémie + Hardy
  GSE212695 (cœur sain)        : moyenne par donneur sur les chambres, puis ~ sexe   (évite la pseudo-réplication)
  GSE193817 (SMC aortiques)    : ~ sexe + condition (proliférative/quiescente)
  GSE43292  (carotide)         : plaque vs intact (apparié par patient) + interaction plaque x sexe
Sortie : results/de_sex.parquet (+ CSV)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (CFG, MIN_LFC, PADJ, PROC, RES, filter_expressed, gene_annotation, lm_fit,  # noqa: E402
                    log, log2cpm, make_design, save)


def load(ds):
    return pd.read_parquet(PROC / ds / "expr.parquet"), pd.read_parquet(PROC / ds / "meta.parquet").set_index("sample_id")


def tag(res, dataset, contrast):
    res = res.copy()
    res["dataset"], res["contrast"] = dataset, contrast
    return res


def gtex():
    out = []
    for t in CFG["gtex_tissues"]:
        ds = f"GTEx_{t}"
        if not (PROC / ds).exists():
            continue
        X, m = load(ds)
        m = m.dropna(subset=["sex", "age", "rin", "ischemic_time"])
        Y = log2cpm(filter_expressed(X[m.index]))
        d = make_design(m, ["sex", "age", "rin", "ischemic_time", "hardy"], ref={"sex": "male"})
        r = lm_fit(Y, d, ["sex[female]"])
        out.append(tag(r, ds, "female_vs_male"))
        log(f"{ds}: n={len(m)}  DE sexe padj<{PADJ}: {(r.padj < PADJ).sum():,}")
    return out


def gse212695():
    X, m = load("GSE212695")
    Y = log2cpm(filter_expressed(X))
    Yd = Y.T.groupby(m.loc[Y.columns, "donor"]).mean().T  # moyenne par donneur
    md = m.groupby("donor").first()
    d = make_design(md, ["sex"], ref={"sex": "male"})
    r = lm_fit(Yd, d, ["sex[female]"])
    log(f"GSE212695: {len(md)} donneurs  DE sexe padj<{PADJ}: {(r.padj < PADJ).sum():,}")
    return [tag(r, "GSE212695", "female_vs_male")]


def gse193817():
    X, m = load("GSE193817")
    X = X[(X > 1).mean(axis=1) >= 0.2]
    Y = np.log2(X + 1)
    d = make_design(m, ["sex", "condition"], ref={"sex": "male"})
    r = lm_fit(Y, d, ["sex[female]"])
    log(f"GSE193817: n={len(m)}  DE sexe padj<{PADJ}: {(r.padj < PADJ).sum():,}")
    return [tag(r, "GSE193817", "female_vs_male")]


def gse43292():
    X, m = load("GSE43292")
    X = X[X.mean(axis=1) > np.percentile(X.mean(axis=1), 20)]
    m["plaque"] = (m.condition == "plaque").astype(float)
    m["plaque_x_female"] = m.plaque * (m.sex == "female")
    d = make_design(m, ["donor"])  # effet patient (appariement) ; le sexe est absorbé par le patient
    d["plaque"] = m.plaque
    d["plaque_x_female"] = m.plaque_x_female
    r = lm_fit(X, d, ["plaque", "plaque_x_female"])
    r["coef"] = r.coef.map({"plaque": "plaque_vs_intact", "plaque_x_female": "plaque_effect_female_minus_male"})
    out = [tag(r[r.coef == c], "GSE43292", c) for c in r.coef.unique()]
    log(f"GSE43292: {m.donor.nunique()} patients ({(m.groupby('donor').sex.first() == 'female').sum()} F inférées)")
    return out


def main():
    res = []
    for f in (gtex, gse212695, gse193817, gse43292):
        try:
            res += f()
        except FileNotFoundError as e:
            log(f"ignoré : {e}")
    df = pd.concat(res, ignore_index=True)
    ann = gene_annotation().drop_duplicates("symbol").set_index("symbol")
    df["chrom_class"] = df.gene.map(ann.chrom_class).fillna("unknown")
    df["significant"] = (df.padj < PADJ) & (df.logFC.abs() > MIN_LFC)
    save(df, RES / "de_sex.parquet")
    df[df.significant].to_csv(RES / "de_sex_significant.csv", index=False)
    print(df[df.significant].groupby(["dataset", "contrast", "chrom_class"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()

"""Étape 5 — Interaction hormones x chromosomes sexuels (GSE176033, souris Four Core Genotypes).

Plan expérimental : 4 génotypes (XX, XY-, XXSry, XY-Sry) => 2 facteurs croisés
  sex_chrom ∈ {XX, XY}         complément chromosomique
  gonad     ∈ {ovaries, testes} gonade d'origine (présence de Sry) — effets "organisationnels"
  hormone   ∈ {none, T, E2}    traitement hormonal (animaux gonadectomisés : à vérifier dans GEO)

Modèle, pour chaque gène et chaque tissu :
  expr ~ sex_chrom + hormone + gonad + sex_chrom:hormone
Tests F de type II (chaque terme ajusté sur les autres) et part de variance expliquée :
  frac_chrom, frac_hormone, frac_gonad, frac_interaction, frac_residual (somme = 1)
=> répond directement à la question centrale : pour un gène, quelle part est hormonale,
   chromosomique, et existe-t-il une interaction ?

Sorties : results/fcg_anova.parquet (par gène x tissu), results/fcg_coefficients.parquet
Usage   : python src/b_analysis/07_fcg_interaction.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (PADJ, PROC, RES, bh, gene_annotation, lm_fit, log, make_design,  # noqa: E402
                    mouse_to_human, save)


def design(m: pd.DataFrame, terms: list[str]) -> np.ndarray:
    X = pd.DataFrame({"Intercept": 1.0}, index=m.index)
    if "chrom" in terms:
        X["XY"] = (m.sex_chrom == "XY").astype(float)
    if "hormone" in terms:
        X["T"] = (m.hormone == "T").astype(float)
        X["E2"] = (m.hormone == "E2").astype(float)
    if "gonad" in terms:
        X["testes"] = (m.gonad == "testes").astype(float)
    if "inter" in terms:
        X["XY:T"] = X["XY"] * X["T"]
        X["XY:E2"] = X["XY"] * X["E2"]
    return X.values


def rss(Y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, int]:
    B, *_ = np.linalg.lstsq(X, Y.T, rcond=None)
    R = Y.T - X @ B
    return (R ** 2).sum(axis=0), X.shape[0] - np.linalg.matrix_rank(X)


def anova_type2(Y: pd.DataFrame, m: pd.DataFrame) -> pd.DataFrame:
    y = Y[m.index].values
    tss = ((y - y.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    rss_full, df_full = rss(y, design(m, ["chrom", "hormone", "gonad", "inter"]))
    rss_main, df_main = rss(y, design(m, ["chrom", "hormone", "gonad"]))
    out = pd.DataFrame(index=Y.index)
    tests = {  # terme : (modèle réduit, df du terme, modèle de référence)
        "chrom": (["hormone", "gonad"], 1, (rss_main, df_main)),
        "hormone": (["chrom", "gonad"], 2, (rss_main, df_main)),
        "gonad": (["chrom", "hormone"], 1, (rss_main, df_main)),
        "interaction": (None, 2, (rss_full, df_full)),
    }
    for term, (reduced, dft, (rss_ref, _)) in tests.items():
        rss_red = rss_main if reduced is None else rss(y, design(m, reduced))[0]
        ss = np.clip(rss_red - rss_ref, 0, None)
        F = (ss / dft) / (rss_full / df_full)
        out[f"F_{term}"] = F
        out[f"p_{term}"] = stats.f.sf(F, dft, df_full)
        out[f"padj_{term}"] = bh(out[f"p_{term}"].values)
        out[f"frac_{term}"] = ss / tss
    out["frac_residual"] = rss_full / tss
    # renormalisation (les SS de type II ne sont pas strictement additifs si le plan est déséquilibré)
    fr = [c for c in out.columns if c.startswith("frac_")]
    out[fr] = out[fr].div(out[fr].sum(axis=1), axis=0)
    out["dominant_factor"] = out[["frac_chrom", "frac_hormone", "frac_gonad", "frac_interaction"]].idxmax(axis=1) \
        .str.replace("frac_", "")
    sig = out[[f"padj_{t}" for t in ("chrom", "hormone", "gonad", "interaction")]].min(axis=1) < PADJ
    out.loc[~sig, "dominant_factor"] = "none"
    return out.reset_index().rename(columns={"index": "gene"})


def main():
    # on travaille sur les symboles SOURIS (9 900 gènes) et non sur les orthologues (4 500),
    # pour ne pas perdre de puissance ; la traduction en gène humain sert seulement à l'annotation
    Y = pd.read_parquet(PROC / "GSE176033" / "expr_mouse.parquet")
    m = pd.read_parquet(PROC / "GSE176033" / "meta.parquet").set_index("sample_id")
    log("effectifs génotype x hormone x tissu :")
    print(pd.crosstab([m.tissue, m.genotype], m.hormone))
    res, coefs = [], []
    for tissue, mm in m.groupby("tissue"):
        Yt = Y[mm.index]
        Yt = Yt[Yt.mean(axis=1) > np.percentile(Yt.mean(axis=1), 25)]  # retire les sondes non exprimées
        a = anova_type2(Yt, mm)
        a["tissue"] = tissue
        res.append(a)
        # coefficients interprétables (référence : XX, ovaires, sans hormone)
        d = make_design(mm, ["sex_chrom", "gonad", "hormone"],
                        ref={"sex_chrom": "XX", "gonad": "ovaries", "hormone": "none"})
        d["XY:E2"] = d["sex_chrom[XY]"] * d["hormone[E2]"]
        d["XY:T"] = d["sex_chrom[XY]"] * d["hormone[T]"]
        c = lm_fit(Yt, d, ["sex_chrom[XY]", "gonad[testes]", "hormone[E2]", "hormone[T]", "XY:E2", "XY:T"])
        c["tissue"] = tissue
        coefs.append(c)
        log(f"{tissue}: {len(Yt):,} gènes | padj<{PADJ} chrom={(a.padj_chrom < PADJ).sum()} "
            f"hormone={(a.padj_hormone < PADJ).sum()} gonad={(a.padj_gonad < PADJ).sum()} "
            f"interaction={(a.padj_interaction < PADJ).sum()}")
    res = pd.concat(res, ignore_index=True)
    coefs = pd.concat(coefs, ignore_index=True)
    mm_ = mouse_to_human()
    mh, meth = mm_.set_index("mouse")["human"], mm_.set_index("mouse")["method"]
    ann = gene_annotation().drop_duplicates("symbol").set_index("symbol")
    out = []
    for d in (res, coefs):
        d = d.rename(columns={"gene": "gene_mouse"})
        d["gene"] = d.gene_mouse.map(mh)              # orthologue humain (NaN si absent)
        d["ortholog_method"] = d.gene_mouse.map(meth)  # "1:1" (strict) ou "symbol" (repli par le nom)
        d["chrom_class"] = d.gene.map(ann.chrom_class).fillna("unknown")  # chromosome humain
        out.append(d)
    res, coefs = out
    save(res, RES / "fcg_anova.parquet")
    save(coefs, RES / "fcg_coefficients.parquet")
    print(res.groupby(["tissue", "dominant_factor"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()

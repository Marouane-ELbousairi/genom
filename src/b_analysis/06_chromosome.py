"""Étape 4 — Composante chromosomique (GSE145079 : hiPSC isogéniques XX, XY, XXY, X0).

  XY vs XX   (3 vs 3)  : effet du chromosome Y + d'un X en moins
  XXY vs XY  (2 vs 3)  : effet d'un X supplémentaire en présence de Y
  X0         (n = 1)   : pas de test statistique, seulement le ratio X0/XX (descriptif)
Calcule aussi un score de dosage X : log2(XX/XY) pour les gènes du chrX
(gènes "échappant" à l'inactivation du X ≈ ratio > 0.3).
Sorties : results/de_chromosome.parquet, results/x_dosage.parquet
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (MIN_LFC, PADJ, PROC, RES, filter_expressed, gene_annotation, lm_fit,  # noqa: E402
                    log2cpm, make_design, save)


def main():
    X = pd.read_parquet(PROC / "GSE145079" / "expr.parquet")
    m = pd.read_parquet(PROC / "GSE145079" / "meta.parquet").set_index("sample_id")
    Y = log2cpm(filter_expressed(X, min_frac=0.3))
    mt = m[m.sex_chrom != "X0"]
    d = make_design(mt, ["sex_chrom"], ref={"sex_chrom": "XX"})
    r1 = lm_fit(Y[mt.index], d, ["sex_chrom[XY]", "sex_chrom[XXY]"])
    r1["contrast"] = r1.coef.map({"sex_chrom[XY]": "XY_vs_XX", "sex_chrom[XXY]": "XXY_vs_XX"})
    # XXY vs XY = différence des deux coefficients -> refit avec XY en référence
    d2 = make_design(mt, ["sex_chrom"], ref={"sex_chrom": "XY"})
    r2 = lm_fit(Y[mt.index], d2, ["sex_chrom[XXY]"])
    r2["contrast"] = "XXY_vs_XY"
    df = pd.concat([r1, r2], ignore_index=True)
    df["dataset"] = "GSE145079"

    ann = gene_annotation().drop_duplicates("symbol").set_index("symbol")
    df["chrom_class"] = df.gene.map(ann.chrom_class).fillna("unknown")
    df["significant"] = (df.padj < PADJ) & (df.logFC.abs() > MIN_LFC)
    save(df, RES / "de_chromosome.parquet")

    # ---- dosage du X
    grp = Y.T.groupby(m.loc[Y.columns, "sex_chrom"]).mean().T
    dos = pd.DataFrame({"gene": grp.index,
                        "XX_minus_XY": grp.get("XX") - grp.get("XY"),
                        "XXY_minus_XY": grp.get("XXY") - grp.get("XY"),
                        "X0_minus_XX": grp.get("X0") - grp.get("XX")})
    dos["chrom_class"] = dos.gene.map(ann.chrom_class).fillna("unknown")
    dos["escape_candidate"] = (dos.chrom_class == "X") & (dos.XX_minus_XY > 0.3) & (dos.XXY_minus_XY > 0.3)
    save(dos.reset_index(drop=True), RES / "x_dosage.parquet")

    print(df[df.significant].groupby(["contrast", "chrom_class"]).size().unstack(fill_value=0))
    print("\nCandidats d'échappement à l'inactivation du X (XX>XY et XXY>XY) :")
    print(", ".join(dos[dos.escape_candidate].sort_values("XX_minus_XY", ascending=False).gene.head(40)))
    print("\nMédiane log2(XX/XY) chrX vs autosomes :",
          np.round(dos.groupby("chrom_class").XX_minus_XY.median().to_dict().get("X", np.nan), 3),
          np.round(dos.groupby("chrom_class").XX_minus_XY.median().to_dict().get("autosome", np.nan), 3))


if __name__ == "__main__":
    main()

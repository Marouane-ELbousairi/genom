"""Validation étendue des contrefactuels du CVAE (sans ré-entraîner : lit results/).

Le r de Pearson seul (validation.csv) peut être dominé par quelques gènes. On ajoute :
  * concordance de signe (tous les gènes, puis les 10 % d'effets linéaires les plus forts),
  * recouvrement des 100 gènes les plus affectés (CVAE vs modèle linéaire),
  * pente de régression (CVAE ~ linéaire) : < 1 = effets sous-estimés (rétrécissement),
  * contrôles positifs biologiques pour XX -> XY : DDX3Y doit monter, XIST doit baisser.
Sorties : results/cvae/validation_extended.csv, results/cvae/positive_controls.csv
Usage   : python src/e_cvae/13_validate_cvae.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import RES, log  # noqa: E402

MAP = {"chrom_XX_to_XY": "sex_chrom[XY]", "gonad_ov_to_testes": "gonad[testes]",
       "hormone_none_to_E2": "hormone[E2]", "hormone_none_to_T": "hormone[T]"}
CONTROLS = {"DDX3Y": +1, "XIST": -1}  # signe attendu pour XX -> XY (références : biologie du chrY / inactivation du X)


def main():
    eff = pd.read_parquet(RES / "cvae" / "counterfactual_effects.parquet")
    coef = pd.read_parquet(RES / "fcg_coefficients.parquet")
    rows, ctrl = [], []
    for tissue in sorted(eff.tissue.unique()):
        for name, col in MAP.items():
            a = eff[(eff.tissue == tissue) & (eff.effect == name)].dropna(subset=["gene"]).drop_duplicates("gene").set_index("gene").delta_log2
            b = coef[(coef.tissue == tissue) & (coef.coef == col)].dropna(subset=["gene"]).drop_duplicates("gene").set_index("gene")
            g = a.index.intersection(b.index)
            x, y = a[g], b.loc[g, "logFC"]
            strong = y.abs() >= y.abs().quantile(0.9)
            same = np.sign(x) == np.sign(y)
            rows.append(dict(tissue=tissue, effect=name, n_genes=len(g),
                             pearson_r=round(float(np.corrcoef(x, y)[0, 1]), 3),
                             spearman_rho=round(float(spearmanr(x, y)[0]), 3),
                             sign_agreement=round(float(same.mean()), 3),
                             sign_agreement_top10pct=round(float(same[strong].mean()), 3),
                             top100_overlap=len(set(x.abs().nlargest(100).index) & set(y.abs().nlargest(100).index)),
                             slope=round(float(np.polyfit(y, x, 1)[0]), 2)))
            if name == "chrom_XX_to_XY":
                for gene, sign in CONTROLS.items():
                    if gene in a.index:
                        ctrl.append(dict(tissue=tissue, gene=gene, expected_sign=sign,
                                         delta_log2=round(float(a[gene]), 3), ok=bool(np.sign(a[gene]) == sign)))
    pd.DataFrame(rows).to_csv(RES / "cvae" / "validation_extended.csv", index=False)
    pd.DataFrame(ctrl).to_csv(RES / "cvae" / "positive_controls.csv", index=False)
    log(pd.DataFrame(rows).to_string(index=False))
    log(pd.DataFrame(ctrl).to_string(index=False))


if __name__ == "__main__":
    main()

"""Fonctions partagées : chemins, annotations, normalisation, modèle linéaire, inférence du sexe."""
from __future__ import annotations

import gzip
import io
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load(open(ROOT / "config" / "config.yaml"))
RAW = ROOT / CFG["paths"]["raw"]
PROC = ROOT / CFG["paths"]["processed"]
HARM = ROOT / CFG["paths"]["harmonized"]
RES = ROOT / CFG["paths"]["results"]
PBI = ROOT / CFG["paths"]["powerbi"]
for p in (PROC, HARM, RES, PBI):
    p.mkdir(parents=True, exist_ok=True)

PADJ = CFG["thresholds"]["padj"]
MIN_LFC = CFG["thresholds"]["min_abs_logfc"]

# Gènes marqueurs pour inférer le sexe quand il manque dans les métadonnées
FEMALE_MARKERS = ["XIST", "TSIX"]
MALE_MARKERS = ["RPS4Y1", "DDX3Y", "KDM5D", "UTY", "EIF1AY", "USP9Y", "ZFY"]


def log(msg: str) -> None:
    print(f"[genom] {msg}", flush=True)


# --------------------------------------------------------------------------- annotations
def strip_version(ids: pd.Index | pd.Series) -> pd.Index:
    return pd.Index([str(i).split(".")[0] for i in ids])


def gene_annotation() -> pd.DataFrame:
    """Table des gènes GENCODE v26 : gene_id, symbol, chrom, start, end, strand, gene_type, tss."""
    cache = PROC / "gene_annotation.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    gtf = RAW / "ref" / "gencode.v26.annotation.gtf.gz"
    log(f"lecture de {gtf.name} …")
    rows = []
    rx = re.compile(r'(gene_id|gene_name|gene_type) "([^"]+)"')
    with gzip.open(gtf, "rt") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            f = line.split("\t", 8)
            if f[2] != "gene":
                continue
            a = dict(rx.findall(f[8]))
            rows.append((a["gene_id"].split(".")[0], a["gene_name"], f[0], int(f[3]), int(f[4]), f[6], a["gene_type"]))
    df = pd.DataFrame(rows, columns=["gene_id", "symbol", "chrom", "start", "end", "strand", "gene_type"])
    df["tss"] = np.where(df.strand == "+", df.start, df.end)
    df["chrom_class"] = np.select([df.chrom == "chrX", df.chrom == "chrY"], ["X", "Y"], "autosome")
    df.loc[df.chrom == "chrM", "chrom_class"] = "MT"
    df.to_parquet(cache)
    return df


def mouse_to_human(fallback: bool = True) -> pd.DataFrame:
    """Correspondance souris -> humain (MGI HOM_MouseHumanSequence). Colonnes : mouse, human, method.

    method = "1:1"    : orthologue strict (relation 1:1 dans MGI), prioritaire.
    method = "symbol" : repli (fallback=True) pour les gènes souris SANS relation 1:1 : le symbole souris, mis en
                        majuscules, est identique à un symbole humain encore non utilisé. Moins rigoureux qu'un
                        orthologue 1:1 (risque de paralogue) : à signaler dans toute interprétation.
    """
    t = pd.read_csv(RAW / "ref" / "HOM_MouseHumanSequence.rpt", sep="\t", dtype=str)
    key = "DB Class Key"
    m = t[t["Common Organism Name"].str.startswith("mouse")][[key, "Symbol"]].rename(columns={"Symbol": "mouse"})
    h = t[t["Common Organism Name"] == "human"][[key, "Symbol"]].rename(columns={"Symbol": "human"})
    mh = m.merge(h, on=key)
    # garder uniquement les relations 1:1
    strict = mh[~mh.mouse.duplicated(keep=False) & ~mh.human.duplicated(keep=False)][["mouse", "human"]].copy()
    strict["method"] = "1:1"
    if not fallback:
        return strict
    human_syms = set(h.human)
    used_h, used_m = set(strict.human), set(strict.mouse)
    cand = pd.DataFrame({"mouse": sorted(set(m.mouse) - used_m)})
    cand["human"] = cand.mouse.str.upper()
    cand = cand[cand.human.isin(human_syms) & ~cand.human.isin(used_h)]
    cand = cand[~cand.human.duplicated(keep=False)]  # deux souris -> un même humain : ambigu, on écarte
    cand["method"] = "symbol"
    return pd.concat([strict, cand], ignore_index=True)


def ensembl_to_symbol(df: pd.DataFrame, agg: str = "sum") -> pd.DataFrame:
    """Réindexe une matrice (index = Ensembl, éventuellement versionné) par symbole.
    agg='sum' pour des comptes/TPM, 'mean' pour des intensités log."""
    ann = gene_annotation().drop_duplicates("gene_id").set_index("gene_id")["symbol"]
    df = df.copy()
    df.index = strip_version(df.index)
    df = df[df.index.isin(ann.index)]
    df.index = ann.loc[df.index].values
    g = df.groupby(level=0)
    return (g.sum() if agg == "sum" else g.mean()).rename_axis("gene")


# --------------------------------------------------------------------------- lecture GEO
def read_series_matrix(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Lit une *_series_matrix.txt.gz -> (expression sondes x GSM, métadonnées GSM x champs)."""
    meta_lines, table_lines, in_table = [], [], False
    with gzip.open(path, "rt", errors="replace") as fh:
        for line in fh:
            if line.startswith("!series_matrix_table_begin"):
                in_table = True
                continue
            if line.startswith("!series_matrix_table_end"):
                break
            (table_lines if in_table else meta_lines).append(line)
    expr = pd.read_csv(io.StringIO("".join(table_lines)), sep="\t", index_col=0)
    expr.index = expr.index.astype(str)
    # métadonnées échantillons
    rec: dict[str, list] = {}
    ch_i = 0
    for line in meta_lines:
        if not line.startswith("!Sample_"):
            continue
        parts = [p.strip().strip('"') for p in line.rstrip("\n").split("\t")]
        key, vals = parts[0][len("!Sample_"):], parts[1:]
        if key == "characteristics_ch1":
            # "clé: valeur" -> une colonne par clé
            k0 = vals[0].split(":", 1)[0].strip().lower().replace(" ", "_") if ":" in vals[0] else f"char{ch_i}"
            ch_i += 1
            rec[k0] = [v.split(":", 1)[1].strip() if ":" in v else v for v in vals]
        elif key not in rec:
            rec[key] = vals
    meta = pd.DataFrame(rec)
    meta = meta.set_index("geo_accession")
    return expr, meta


def read_platform_table(path: Path) -> pd.DataFrame:
    lines, inside = [], False
    with open(path, errors="replace") as fh:
        for line in fh:
            if line.startswith("!platform_table_begin"):
                inside = True
                continue
            if line.startswith("!platform_table_end"):
                break
            if inside:
                lines.append(line)
    return pd.read_csv(io.StringIO("".join(lines)), sep="\t", dtype=str, low_memory=False)


def collapse_probes(expr: pd.DataFrame, probe2gene: pd.Series) -> pd.DataFrame:
    """Une sonde par gène : la plus exprimée en moyenne."""
    common = expr.index.intersection(probe2gene.dropna().index)
    e = expr.loc[common].copy()
    e["__g"] = probe2gene.loc[common].values
    e["__m"] = e.drop(columns="__g").mean(axis=1)
    e = e.sort_values("__m", ascending=False).drop_duplicates("__g")
    return e.set_index("__g").drop(columns="__m").rename_axis("gene")


# --------------------------------------------------------------------------- normalisation
def log2cpm(counts: pd.DataFrame, prior: float = 0.5) -> pd.DataFrame:
    lib = counts.sum(axis=0)
    return np.log2((counts + prior).div(lib + 1.0, axis=1) * 1e6)


def filter_expressed(counts: pd.DataFrame, min_cpm=None, min_frac=None) -> pd.DataFrame:
    min_cpm = min_cpm or CFG["thresholds"]["min_cpm"]
    min_frac = min_frac or CFG["thresholds"]["min_frac_samples"]
    cpm = counts.div(counts.sum(axis=0), axis=1) * 1e6
    return counts[(cpm > min_cpm).mean(axis=1) >= min_frac]


def quantile_normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Normalisation par quantiles ; les lignes contenant des valeurs manquantes sont écartées."""
    df = df.dropna(axis=0, how="any")
    ranks = (df.rank(method="first") - 1).astype(int)
    sorted_mean = np.sort(df.values, axis=0).mean(axis=1)
    return pd.DataFrame(sorted_mean[ranks.values], index=df.index, columns=df.columns)


def to_log2(df: pd.DataFrame) -> pd.DataFrame:
    """Passe en log2 si les valeurs semblent linéaires."""
    if np.nanmax(df.values) > 50:
        return np.log2(df.clip(lower=0) + 1)
    return df


# --------------------------------------------------------------------------- inférence du sexe
def sex_score(log_expr: pd.DataFrame) -> pd.DataFrame:
    """Scores de sexe, chaque marqueur étant rapporté au niveau médian de l'échantillon
    (comparable entre plateformes et entre technologies).
      y_rel    : moyenne des gènes du chrY - médiane de l'échantillon
      xist_rel : XIST - médiane de l'échantillon (NaN si absent de la plateforme)
      score    : y_rel - xist_rel ; > 0 => XY
    """
    f = [g for g in FEMALE_MARKERS if g in log_expr.index]
    m = [g for g in MALE_MARKERS if g in log_expr.index]
    if not m:
        raise ValueError("aucun marqueur du chromosome Y : impossible d'inférer le sexe")
    med = log_expr.median()
    y_rel = log_expr.loc[m].mean() - med
    x_rel = (log_expr.loc[f].mean() - med) if f else pd.Series(np.nan, index=med.index)
    return pd.DataFrame({"y_rel": y_rel, "xist_rel": x_rel,
                         "score": y_rel - x_rel.fillna(0.0)})


def infer_sex(log_expr: pd.DataFrame) -> pd.Series:
    """Sexe génétique estimé : XY si les gènes du chrY dominent XIST (seuil absolu à 0).
    Validé à 100 % sur GSE212695 et GSE287081, où le sexe est annoté dans GEO.
    Si XIST est absent de la plateforme (ex. GPL6244), on sépare les deux groupes de y_rel
    par k-moyennes 1D — inférence moins fiable, à signaler dans les résultats.
    log_expr : gènes (symboles) x échantillons, en log2."""
    s = sex_score(log_expr)
    if s.xist_rel.isna().all():
        log("XIST absent de la plateforme : sexe inféré à partir des seuls gènes du chrY (moins fiable)")
        v = s.y_rel
        thr = v.median()
        for _ in range(50):
            thr = (v[v <= thr].mean() + v[v > thr].mean()) / 2
    else:
        v, thr = s.score, 0.0
    return pd.Series(np.where(v > thr, "male", "female"), index=s.index, name="sex_inferred")


# --------------------------------------------------------------------------- modèle linéaire
def bh(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, float)
    out = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    n = ok.sum()
    if n == 0:
        return out
    order = np.argsort(p[ok])
    ranked = p[ok][order] * n / np.arange(1, n + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    tmp = np.empty(n)
    tmp[order] = np.minimum(ranked, 1)
    out[ok] = tmp
    return out


def lm_fit(Y: pd.DataFrame, design: pd.DataFrame, coefs: list[str], d0: float = 4.0) -> pd.DataFrame:
    """Régression linéaire gène par gène (vectorisée) avec variance modérée de type limma.

    Y      : gènes x échantillons (log-expression), colonnes alignées sur design.index
    design : échantillons x covariables (inclure 'Intercept')
    coefs  : coefficients à tester (colonnes de design)
    Retour : DataFrame long (gene, coef, logFC, se, t, pval, padj, AveExpr)
    """
    Y = Y[design.index]
    X = design.values.astype(float)
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    B = Y.values @ X @ XtX_inv  # genes x k
    resid = Y.values - B @ X.T
    df_res = n - np.linalg.matrix_rank(X)
    if df_res < 1:
        raise ValueError("pas assez d'échantillons pour ce design")
    s2 = (resid ** 2).sum(axis=1) / df_res
    s0 = np.nanmedian(s2)
    s2_post = (d0 * s0 + df_res * s2) / (d0 + df_res)  # shrinkage vers la médiane
    out = []
    for c in coefs:
        j = list(design.columns).index(c)
        se = np.sqrt(s2_post * XtX_inv[j, j])
        t = B[:, j] / se
        p = 2 * stats.t.sf(np.abs(t), df_res + d0)
        out.append(pd.DataFrame({"gene": Y.index, "coef": c, "logFC": B[:, j], "se": se, "t": t,
                                 "pval": p, "padj": bh(p), "AveExpr": Y.mean(axis=1).values}))
    return pd.concat(out, ignore_index=True)


def make_design(meta: pd.DataFrame, formula_terms: list[str], ref: dict | None = None) -> pd.DataFrame:
    """Matrice de design one-hot (référence = premier niveau ou ref[col]). Variables numériques gardées telles quelles."""
    ref = ref or {}
    X = pd.DataFrame({"Intercept": 1.0}, index=meta.index)
    for t in formula_terms:
        col = meta[t]
        if pd.api.types.is_numeric_dtype(col):
            X[t] = (col - col.mean()).astype(float)
            continue
        levels = sorted(col.astype(str).unique())
        base = ref.get(t, levels[0])
        for lv in levels:
            if lv != base:
                X[f"{t}[{lv}]"] = (col.astype(str) == lv).astype(float)
    return X


def save(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)
    log(f"écrit {path.relative_to(ROOT)}  ({len(df):,} lignes)")

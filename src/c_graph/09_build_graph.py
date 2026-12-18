"""Étape 6b — [Outil C, partie 1] Construction du graphe de régulation génique.

Nœuds  : gènes humains testés dans GTEx (cœur VG)
Arêtes :
  1. TF -> cible  : CollecTRI (via decoupler/OmniPath, nécessite Internet)
  2. ESR1 -> cible : pic ChIP-seq ENCODE (ENCSR000BKN) à ±10 kb du TSS (GENCODE v26)
  3. co-expression : k plus proches voisins (|r| > 0.7) dans GTEx cœur VG
Caractéristiques des nœuds (AUCUNE issue de GTEx-sexe pour éviter la fuite d'information) :
  effets hormonaux (E2, androgènes), effets chromosomiques (hiPSC), parts de variance FCG,
  plaque vs intact, liaison ESR1, classe chromosomique, expression moyenne.
Étiquette : gène biaisé par le sexe dans ≥ 2 tissus GTEx (1) / non biaisé (0) / ambigu (exclu).
Sorties : results/graph/nodes.parquet, results/graph/edges.parquet
"""
import gzip
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (PADJ, MIN_LFC, PROC, RAW, RES, filter_expressed, gene_annotation, log,  # noqa: E402
                    log2cpm, save)

OUT = RES / "graph"
WINDOW = 10_000


def collectri() -> pd.DataFrame:
    import decoupler as dc
    try:
        net = dc.op.collectri(organism="human")          # decoupler >= 2.0
    except AttributeError:
        net = dc.get_collectri(organism="human", split_complexes=False)  # decoupler 1.x
    return net.rename(columns={"source": "src", "target": "dst"})[["src", "dst"]].assign(etype="TF_target")


def esr1_edges(genes: set) -> tuple[pd.DataFrame, pd.DataFrame]:
    bed = RAW / "ENCODE" / "ENCFF809UPQ.bed.gz"
    peaks = pd.read_csv(gzip.open(bed, "rt"), sep="\t", header=None, usecols=[0, 1, 2, 6, 9],
                        names=["chrom", "start", "end", "signal", "summit"])
    peaks["pos"] = peaks.start + peaks.summit
    ann = gene_annotation()
    ann = ann[ann.symbol.isin(genes)].drop_duplicates("symbol")
    hits = []
    for chrom, g in ann.groupby("chrom"):
        p = peaks[peaks.chrom == chrom].sort_values("pos")
        if p.empty:
            continue
        pos = p.pos.values
        lo = np.searchsorted(pos, g.tss.values - WINDOW)
        hi = np.searchsorted(pos, g.tss.values + WINDOW)
        for sym, a, b in zip(g.symbol, lo, hi):
            if b > a:
                hits.append((sym, b - a, p.signal.values[a:b].max()))
    feat = pd.DataFrame(hits, columns=["gene", "esr1_peaks", "esr1_max_signal"])
    edges = pd.DataFrame({"src": "ESR1", "dst": feat.gene, "etype": "ESR1_ChIP"})
    return edges, feat


def coexpression(k: int = 5, n_genes: int = 3000, rmin: float = 0.7) -> pd.DataFrame:
    X = pd.read_parquet(PROC / "GTEx_heart_left_ventricle" / "expr.parquet")
    Y = log2cpm(filter_expressed(X))
    Y = Y.loc[Y.var(axis=1).sort_values(ascending=False).index[:n_genes]]
    Z = (Y.sub(Y.mean(axis=1), axis=0)).div(Y.std(axis=1), axis=0).values
    C = (Z @ Z.T) / (Z.shape[1] - 1)
    np.fill_diagonal(C, 0)
    idx = np.argsort(-np.abs(C), axis=1)[:, :k]
    rows = [(Y.index[i], Y.index[j]) for i in range(len(Y)) for j in idx[i] if abs(C[i, j]) > rmin]
    return pd.DataFrame(rows, columns=["src", "dst"]).assign(etype="coexpression")


def wide(df: pd.DataFrame, keys: list[str], value: str, prefix: str) -> pd.DataFrame:
    df = df.copy()
    df["feat"] = prefix + df[keys].astype(str).agg("|".join, axis=1)
    return df.pivot_table(index="gene", columns="feat", values=value, aggfunc="mean")


def node_features(universe: pd.Index) -> pd.DataFrame:
    F = pd.DataFrame(index=universe)
    p = RES / "de_hormone.parquet"
    if p.exists():
        h = pd.read_parquet(p)
        h = h[h.dataset != "GSE287081"]
        F = F.join(wide(h, ["dataset", "cell_type", "contrast"], "t", "horm_t:"))
    p = RES / "de_hormone.parquet"
    if p.exists():  # gènes athérosclérose (surexpression PLVAP/FAM110D)
        h = pd.read_parquet(p)
        F = F.join(wide(h[h.dataset == "GSE287081"], ["cell_type", "contrast"], "t", "athero_t:"))
    p = RES / "de_chromosome.parquet"
    if p.exists():
        F = F.join(wide(pd.read_parquet(p), ["contrast"], "t", "chrom_t:"))
    p = RES / "x_dosage.parquet"
    if p.exists():
        F = F.join(pd.read_parquet(p).set_index("gene")[["XX_minus_XY"]].add_prefix("chrom_dosage:"))
    p = RES / "fcg_anova.parquet"
    if p.exists():
        a = pd.read_parquet(p).melt(id_vars=["gene", "tissue"],
                                    value_vars=["frac_chrom", "frac_hormone", "frac_gonad", "frac_interaction"])
        F = F.join(a.pivot_table(index="gene", columns=["tissue", "variable"], values="value")
                   .pipe(lambda d: d.set_axis([f"fcg:{t}|{v}" for t, v in d.columns], axis=1)))
    p = RES / "de_sex.parquet"
    if p.exists():  # seulement la plaque (pas GTEx : c'est l'étiquette)
        s = pd.read_parquet(p)
        F = F.join(wide(s[s.dataset == "GSE43292"], ["contrast"], "t", "plaque_t:"))
    return F


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sex = pd.read_parquet(RES / "de_sex.parquet")
    g = sex[sex.dataset.str.startswith("GTEx")]
    universe = pd.Index(sorted(g.gene.unique()))
    ann = gene_annotation().drop_duplicates("symbol").set_index("symbol")

    # ---- étiquettes
    sig = g[(g.padj < PADJ) & (g.logFC.abs() > MIN_LFC)].groupby("gene").size()
    notsig = g.groupby("gene").padj.min() > 0.5
    label = pd.Series(np.nan, index=universe)
    label[notsig[notsig].index.intersection(universe)] = 0
    label[sig[sig >= 2].index.intersection(universe)] = 1
    chrom = universe.map(ann.chrom_class).fillna("unknown")
    label[chrom == "Y"] = np.nan  # gènes du Y : trivialement "masculins", exclus de l'apprentissage
    mean_lfc = g.groupby("gene").logFC.mean()

    # ---- arêtes
    edges = [esr1_edges(set(universe))[0]]
    try:
        edges.append(collectri())
    except Exception as e:
        log(f"CollecTRI indisponible ({e}) — graphe sans arêtes TF")
    try:
        edges.append(coexpression())
    except FileNotFoundError:
        log("GTEx cœur VG absent — pas d'arêtes de co-expression")
    E = pd.concat(edges, ignore_index=True)
    E = E[E.src.isin(universe) & E.dst.isin(universe) & (E.src != E.dst)].drop_duplicates()

    # ---- caractéristiques
    F = node_features(universe)
    _, esr1 = esr1_edges(set(universe))
    F = F.join(esr1.set_index("gene")).fillna({"esr1_peaks": 0, "esr1_max_signal": 0})
    F["genomic:is_X"] = (chrom == "X").astype(float)
    F["genomic:is_Y"] = (chrom == "Y").astype(float)
    F["genomic:mean_expr"] = g.groupby("gene").AveExpr.mean().reindex(universe).values
    F["graph:degree"] = pd.concat([E.src, E.dst]).value_counts().reindex(universe).fillna(0).values
    F = F.rename(columns={"esr1_peaks": "esr1:peaks", "esr1_max_signal": "esr1:max_signal"})
    for col in [c for c in F.columns if F[c].isna().any()]:
        F[col] = F[col].fillna(0)

    nodes = F.reset_index().rename(columns={"index": "gene"})
    nodes.insert(1, "label", label.values)
    nodes.insert(2, "mean_logFC_F_vs_M", mean_lfc.reindex(universe).values)
    nodes.insert(3, "chrom_class", chrom)
    save(nodes, OUT / "nodes.parquet")
    save(E, OUT / "edges.parquet")
    log(f"{len(nodes):,} nœuds, {len(E):,} arêtes ({E.etype.value_counts().to_dict()}), "
        f"{nodes.label.eq(1).sum()} positifs / {nodes.label.eq(0).sum()} négatifs, {F.shape[1]} features")


if __name__ == "__main__":
    main()

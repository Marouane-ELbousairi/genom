"""Étape 6a — [Outil B] Enrichissements fonctionnels (Enrichr via gseapy ; nécessite Internet).

Pour chaque contraste significatif (sexe, hormone, chromosome, FCG), les gènes UP et DOWN
sont testés contre : MSigDB Hallmark, KEGG, GO Biological Process, Reactome.
Sortie : results/enrichment.parquet
"""
import sys
import time
from pathlib import Path

import gseapy as gp
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import PADJ, RES, log, save  # noqa: E402

LIBS = ["MSigDB_Hallmark_2020", "KEGG_2021_Human", "GO_Biological_Process_2023", "Reactome_2022"]
MIN_GENES, MAX_GENES = 10, 500


def gene_lists():
    for f, keys in (("de_sex", ["dataset", "contrast"]), ("de_hormone", ["dataset", "cell_type", "contrast"]),
                    ("de_chromosome", ["dataset", "contrast"])):
        p = RES / f"{f}.parquet"
        if not p.exists():
            continue
        df = pd.read_parquet(p)
        for k, g in df[df.significant].groupby(keys):
            for direction, sub in (("up", g[g.logFC > 0]), ("down", g[g.logFC < 0])):
                yield f"{f}|{'|'.join(map(str, k))}|{direction}", sub.sort_values("pval").gene.head(MAX_GENES).tolist()
    p = RES / "fcg_anova.parquet"
    if p.exists():
        a = pd.read_parquet(p)
        for (tissue, fac), g in a[a.dominant_factor != "none"].groupby(["tissue", "dominant_factor"]):
            yield f"fcg|{tissue}|{fac}|dominant", g.sort_values(f"frac_{fac}", ascending=False).gene.head(MAX_GENES).tolist()


def main():
    out = []
    for name, genes in gene_lists():
        if len(genes) < MIN_GENES:
            continue
        log(f"{name}  ({len(genes)} gènes)")
        try:
            enr = gp.enrichr(gene_list=genes, gene_sets=LIBS, organism="human", outdir=None, cutoff=1.0)
        except Exception as e:  # réseau, quota Enrichr…
            log(f"  échec : {e}")
            continue
        r = enr.results
        r["query"] = name
        out.append(r[r["Adjusted P-value"] < 0.25])
        time.sleep(0.5)  # politesse envers le serveur Enrichr
    df = pd.concat(out, ignore_index=True)
    q = df["query"].str.split("|", expand=True)
    df["source"], df["direction"] = q[0], q[q.columns[-1]]
    save(df, RES / "enrichment.parquet")
    top = df[df["Adjusted P-value"] < PADJ].sort_values("Adjusted P-value").groupby("query").head(3)
    print(top[["query", "Gene_set", "Term", "Adjusted P-value"]].to_string(index=False))


if __name__ == "__main__":
    main()

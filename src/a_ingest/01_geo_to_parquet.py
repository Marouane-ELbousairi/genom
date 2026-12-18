"""Étape 1a — Lecture de chaque dataset GEO et conversion en format standard.

Sorties, pour chaque GSE, dans data/processed/<GSE>/ :
  expr.parquet       gènes (symboles) x échantillons — valeurs brutes (comptes, TPM ou log2-intensités)
  expr_long.parquet  format long (gene, sample_id, value) pour Spark
  meta.parquet       métadonnées standardisées (une ligne par échantillon)

Usage : python src/a_ingest/01_geo_to_parquet.py            (tous)
        python src/a_ingest/01_geo_to_parquet.py GSE176033  (un seul)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (PROC, RAW, collapse_probes, ensembl_to_symbol, infer_sex, log,  # noqa: E402
                    log2cpm, mouse_to_human, quantile_normalize, read_platform_table,
                    read_series_matrix, save, to_log2)

STD_COLS = ["sample_id", "dataset", "organism", "tech", "value_type", "sex", "sex_source",
            "sex_chrom", "gonad", "hormone", "dose", "time_h", "tissue", "cell_type",
            "condition", "donor", "batch"]


def standardize(meta: pd.DataFrame, dataset: str, organism: str, tech: str, value_type: str) -> pd.DataFrame:
    m = meta.copy()
    m["dataset"], m["organism"], m["tech"], m["value_type"] = dataset, organism, tech, value_type
    for c in STD_COLS:
        if c not in m.columns:
            m[c] = np.nan
    m["time_h"] = pd.to_numeric(m["time_h"], errors="coerce")
    return m[STD_COLS].reset_index(drop=True)


def write(dataset: str, expr: pd.DataFrame, meta: pd.DataFrame) -> None:
    expr = expr[meta.sample_id.tolist()]
    expr.index.name = "gene"
    out = PROC / dataset
    save(expr.astype("float32"), out / "expr.parquet")
    save(meta, out / "meta.parquet")
    long = expr.astype("float32").reset_index().melt(id_vars="gene", var_name="sample_id", value_name="value")
    save(long, out / "expr_long.parquet")
    log(f"{dataset}: {expr.shape[0]:,} gènes x {expr.shape[1]} échantillons")


# =========================================================================== parsers
def gse176033():
    """Souris Four Core Genotypes (XX, XY-, XXSry, XY-Sry) x hormone (Blank / T / E2), foie + tissu adipeux."""
    expr, meta = read_series_matrix(RAW / "GSE176033" / "GSE176033_series_matrix.txt.gz")
    gpl = read_platform_table(RAW / "platforms" / "GPL6885.txt").set_index("ID")["Symbol"]
    expr = collapse_probes(expr, gpl)
    # valeurs manquantes éparses sur les puces : retrait des gènes totalement absents, imputation du reste
    expr = expr[expr.isna().mean(axis=1) < 0.5]
    expr = expr.T.fillna(expr.mean(axis=1)).T
    # log2 + normalisation par quantiles à l'intérieur de chaque tissu
    expr = to_log2(expr)
    m = pd.DataFrame({"sample_id": meta.index})
    g = meta["genotype"].values
    m["genotype"] = g
    m["sex_chrom"] = np.where(pd.Series(g).str.startswith("XX"), "XX", "XY")
    m["gonad"] = np.where(pd.Series(g).str.contains("Sry"), "testes", "ovaries")
    m["hormone"] = meta["agent"].map({"Blank": "none", "Testosterone": "T", "Estradiol": "E2"}).values
    m["tissue"] = meta["tissue"].values
    m["condition"] = m.genotype + "_" + m.hormone
    m["sex"] = np.where(m.gonad == "testes", "male", "female")  # sexe gonadique
    m["sex_source"] = "gonad"
    parts = []
    for t, idx in m.groupby("tissue").groups.items():
        cols = m.loc[idx, "sample_id"]
        parts.append(quantile_normalize(expr[cols]))
    expr = pd.concat(parts, axis=1)
    # traduction en symboles humains (orthologues 1:1) — la version souris est gardée à part
    save(expr.astype("float32"), PROC / "GSE176033" / "expr_mouse.parquet")
    mh = mouse_to_human().set_index("mouse")["human"]
    expr = expr[expr.index.isin(mh.index)]
    expr.index = mh.loc[expr.index].values
    expr = expr.groupby(level=0).mean()
    meta_std = standardize(m, "GSE176033", "mouse", "microarray", "log2_intensity")
    meta_std["genotype"] = m["genotype"].values
    write("GSE176033", expr, meta_std)


def gse212695():
    """Cœurs humains sains : colonnes 'F26LA' = sexe (F/M), âge, chambre (LA/LV/RA/RV)."""
    df = pd.read_csv(RAW / "GSE212695" / "GSE212695_rnaseq_kallisto_genes.csv.gz", index_col=0)
    expr = ensembl_to_symbol(df).round()
    cols = pd.Series(expr.columns)
    m = pd.DataFrame({"sample_id": cols})
    m["sex"] = cols.str[0].map({"F": "female", "M": "male"})
    m["sex_source"] = "metadata"
    m["donor"] = cols.str[:-2]
    m["tissue"] = "heart_" + cols.str[-2:]
    m["condition"] = "healthy"
    write("GSE212695", expr, standardize(m, "GSE212695", "human", "rnaseq", "counts"))


def gse287081():
    """HAEC / TeloHAEC, surexpression CTL / FAM110D / PLVAP, 4 réplicats."""
    df = pd.read_csv(RAW / "GSE287081" / "GSE287081_raw_count_matrix.txt.gz", sep="\t")
    expr = df.drop(columns=["gene_name"]).set_index("Geneid")
    expr = ensembl_to_symbol(expr)
    _, gm = read_series_matrix(RAW / "GSE287081" / "GSE287081_series_matrix.txt.gz")
    title2sex = dict(zip(gm["title"].str.replace(" ", "_"), gm["sex"].str.lower()))
    cols = pd.Series(expr.columns)
    m = pd.DataFrame({"sample_id": cols})
    m["cell_type"] = cols.str.split("_").str[0]
    m["condition"] = cols.str.split("_").str[1].str.replace("oe", "")
    m["batch"] = m["cell_type"]
    m["sex"] = cols.map(title2sex)
    m["sex_source"] = "metadata"
    write("GSE287081", expr, standardize(m, "GSE287081", "human", "rnaseq", "counts"))


def gse171709():
    """Progéniteurs SMC / EC, œstradiol 0 h vs 30 h (puce, IDs Ensembl)."""
    expr, meta = read_series_matrix(RAW / "GSE171709" / "GSE171709_series_matrix.txt.gz")
    expr = to_log2(expr)
    expr = ensembl_to_symbol(expr, agg="mean")
    m = pd.DataFrame({"sample_id": meta.index})
    m["cell_type"] = meta["tissue"].str.replace("Progenitor ", "").str.replace(" Cells", "").values
    m["time_h"] = meta["estradiol_treatment"].str.extract(r"(\d+)")[0].astype(float).values
    m["hormone"] = np.where(m.time_h > 0, "E2", "none")
    m["condition"] = m.cell_type + "_" + m.hormone
    sex = infer_sex(expr[m.sample_id])
    m["sex"], m["sex_source"] = sex.loc[m.sample_id].values, "inferred_XIST_chrY"
    write("GSE171709", expr, standardize(m, "GSE171709", "human", "microarray", "log2_intensity"))


def gse145079():
    """hiPSC isogéniques : XX (3), XY (3), XXY (2), X0 (1) — comptes bruts du tableau DESeq2."""
    import gzip
    import shutil
    src = RAW / "GSE145079" / "GSE145079_DESeq2_final.xls.gz"
    dst = src.with_suffix("")  # .xls décompressé (xlrd ne lit pas le .gz)
    if not dst.exists():
        with gzip.open(src) as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo)
    x = pd.read_excel(dst, sheet_name=0)
    raw_cols = [c for c in x.columns if str(c).startswith("raw.")]
    expr = x.set_index("Gene_stable_ID")[raw_cols].apply(pd.to_numeric, errors="coerce").fillna(0)
    expr.columns = [c.replace("raw.", "") for c in raw_cols]
    expr = ensembl_to_symbol(expr)
    cols = pd.Series(expr.columns)
    m = pd.DataFrame({"sample_id": cols})
    m["sex_chrom"] = cols.str.split("-").str[0]
    m["sex"] = np.where(m.sex_chrom.str.contains("Y"), "male", "female")
    m["sex_source"] = "karyotype"
    m["cell_type"] = "hiPSC"
    m["condition"] = m.sex_chrom
    # le tableau DESeq2 publié est aussi gardé pour comparaison
    num = [c for c in x.columns if c.endswith(("lfcMLE", "padj"))]
    pub = x[["Gene_stable_ID", "Gene_name"] + num].copy()
    pub[num] = pub[num].apply(pd.to_numeric, errors="coerce")  # le tableau publié contient des '?'
    save(pub, PROC / "GSE145079" / "published_deseq2.parquet")
    write("GSE145079", expr, standardize(m, "GSE145079", "human", "rnaseq", "counts"))


def gse193817():
    """SMC aortiques de ~151 donneurs, conditions proliférative / quiescente (TPM)."""
    parts = [pd.read_csv(RAW / "GSE193817" / f"GSE193817_{c}.tsv.gz", sep="\t", index_col=0)
             for c in ("Proliferative", "Quiescent")]
    expr = ensembl_to_symbol(pd.concat(parts, axis=1).fillna(0))
    cols = pd.Series(expr.columns)
    m = pd.DataFrame({"sample_id": cols})
    m["donor"] = cols.str.split("_").str[0]
    m["condition"] = cols.str.split("_").str[1]
    m["cell_type"] = "aortic_SMC"
    sex = infer_sex(np.log2(expr + 1))
    # vote par donneur (les 2 conditions d'un même donneur doivent concorder)
    m["sex"] = m.donor.map(pd.Series(sex.values, index=m.donor.values).groupby(level=0).agg(lambda s: s.mode()[0]))
    m["sex_source"] = "inferred_XIST_chrY"
    write("GSE193817", expr, standardize(m, "GSE193817", "human", "rnaseq", "tpm"))


def gse115112():
    """Organoïdes mammaires de donneuses : contrôle, E2 6 h, E2 24 h, organoïde primaire."""
    d = RAW / "GSE115112"
    counts = pd.read_csv(d / "GSE115112_raw_counts_filtered.csv.gz", index_col=0)
    xref = pd.read_csv(d / "GSE115112_UCSC_Main_on_Human_kgXref.csv.gz", dtype=str)
    low = {c.lower().lstrip("#"): c for c in xref.columns}
    kg = low.get("kgid", xref.columns[0])
    sym = low.get("genesymbol", xref.columns[4])
    mp = xref.drop_duplicates(kg).set_index(kg)[sym]
    counts = counts[counts.index.isin(mp.index)]
    counts.index = mp.loc[counts.index].values
    expr = counts.groupby(level=0).sum()
    cd = pd.read_csv(d / "GSE115112_coldata.csv.gz", index_col=0)
    m = pd.DataFrame({"sample_id": expr.columns})
    tr = cd.loc[m.sample_id, "Treatment"].astype(str).values
    m["donor"] = cd.loc[m.sample_id, "line_type"].values
    m["condition"] = np.select([pd.Series(tr).str.startswith("T24"), pd.Series(tr).str.startswith("T6"),
                                pd.Series(tr).str.startswith("C")], ["E2_24h", "E2_6h", "control"], "primary")
    m["hormone"] = np.where(m.condition.str.startswith("E2"), "E2", "none")
    m["time_h"] = m.condition.map({"E2_24h": 24, "E2_6h": 6, "control": 0})
    m["sex"], m["sex_source"] = "female", "metadata"
    m["tissue"], m["cell_type"] = "breast", "epithelial_organoid"
    write("GSE115112", expr, standardize(m, "GSE115112", "human", "rnaseq", "counts"))


def gse86457():
    """Cellules souches neurales humaines : DMSO vs DHT / testostérone / R1881 (24 h)."""
    d = RAW / "GSE86457"
    files = {"batch1": "GSE86457_hNSCs_batch1_androgens_24h_DEanalysis.csv.gz",
             "batch2": "GSE86457_hNSCs_DHT_100nM_24h_DEanalysis.csv.gz"}
    parts, batches = [], {}
    for b, f in files.items():
        t = pd.read_csv(d / f, sep=";", index_col=0, encoding="latin-1")  # contient des µ (µM)
        rc = [c for c in t.columns if "raw read counts" in c]
        t = t[rc].apply(pd.to_numeric, errors="coerce").fillna(0)
        t.columns = [f"{b}_{c.replace(' (raw read counts)', '')}" for c in rc]
        batches.update({c: b for c in t.columns})
        parts.append(t)
    expr = ensembl_to_symbol(pd.concat(parts, axis=1).fillna(0))
    m = pd.DataFrame({"sample_id": expr.columns})
    m["batch"] = m.sample_id.map(batches)
    cond = m.sample_id.str.split("_", n=1).str[1].str.rsplit("_", n=1).str[0]  # ex. DHT_100nM
    m["condition"] = cond
    m["hormone"] = cond.str.split("_").str[0].replace({"DMSO": "none", "Testo": "T"})
    m["dose"] = cond.str.split("_").str[1]
    m["time_h"] = 24
    m["cell_type"] = "neural_stem_cell"
    sex = infer_sex(log2cpm(expr))
    m["sex"], m["sex_source"] = sex.loc[m.sample_id].values, "inferred_XIST_chrY"
    write("GSE86457", expr, standardize(m, "GSE86457", "human", "rnaseq", "counts"))


def gse43292():
    """Plaques carotidiennes vs tissu adjacent intact, 32 patients (HuGene 1.0 ST, RMA log2)."""
    expr, meta = read_series_matrix(RAW / "GSE43292" / "GSE43292_series_matrix.txt.gz")
    gpl = read_platform_table(RAW / "platforms" / "GPL6244.txt").set_index("ID")["gene_assignment"]
    sym = gpl.str.split(" // ").str[1].str.strip()
    sym = sym[sym.notna() & (sym != "---")]
    expr = collapse_probes(expr, sym)
    m = pd.DataFrame({"sample_id": meta.index})
    m["donor"] = "P" + meta["patient"].values
    m["condition"] = np.where(meta["tissue"].str.contains("plaque", case=False), "plaque", "intact")
    m["tissue"] = "carotid"
    sex = infer_sex(expr[m.sample_id])
    m["sex"] = m.donor.map(pd.Series(sex.values, index=m.donor.values).groupby(level=0).agg(lambda s: s.mode()[0]))
    m["sex_source"] = "inferred_XIST_chrY"
    write("GSE43292", expr, standardize(m, "GSE43292", "human", "microarray", "log2_intensity"))


PARSERS = {f.__name__.upper(): f for f in
           (gse176033, gse212695, gse287081, gse171709, gse145079, gse193817, gse115112, gse86457, gse43292)}

if __name__ == "__main__":
    todo = sys.argv[1:] or list(PARSERS)
    for g in todo:
        log(f"=== {g}")
        try:
            PARSERS[g.upper()]()
        except FileNotFoundError as e:
            log(f"  fichier manquant ({e.filename}) — lancez d'abord scripts/download_all.sh")

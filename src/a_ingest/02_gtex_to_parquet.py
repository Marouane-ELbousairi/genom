"""Étape 1b — GTEx v8 : comptes par tissu + métadonnées donneurs -> format standard.

Sorties : data/processed/GTEx_<tissu>/{expr,expr_long,meta}.parquet
Usage   : python src/a_ingest/02_gtex_to_parquet.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import CFG, PROC, RAW, ensembl_to_symbol, filter_expressed, log, save  # noqa: E402

G = RAW / "GTEx"


def load_meta() -> pd.DataFrame:
    sa = pd.read_csv(G / "GTEx_Analysis_v8_Annotations_SampleAttributesDS.txt", sep="\t",
                     usecols=["SAMPID", "SMTSD", "SMRIN", "SMTSISCH"], low_memory=False)
    sp = pd.read_csv(G / "GTEx_Analysis_v8_Annotations_SubjectPhenotypesDS.txt", sep="\t")
    sa["SUBJID"] = sa.SAMPID.str.split("-").str[:2].str.join("-")
    m = sa.merge(sp, on="SUBJID", how="left")
    m["sex"] = m.SEX.map({1: "male", 2: "female"})
    m["age"] = m.AGE.str[:2].astype(float) + 5  # milieu de la tranche d'âge
    return m


def main():
    meta_all = load_meta()
    for t in CFG["gtex_tissues"]:
        f = G / f"gene_reads_2017-06-05_v8_{t}.gct.gz"
        if not f.exists():
            log(f"absent : {f.name} (bash scripts/download_all.sh gtex)")
            continue
        log(f"lecture {f.name}")
        df = pd.read_csv(f, sep="\t", skiprows=2)
        df = df.set_index("Name")
        counts = df[[c for c in df.columns if c.startswith("GTEX-")]]
        counts = filter_expressed(ensembl_to_symbol(counts))
        m = meta_all.set_index("SAMPID").loc[counts.columns].reset_index()
        meta = pd.DataFrame({
            "sample_id": m.SAMPID, "dataset": f"GTEx_{t}", "organism": "human", "tech": "rnaseq",
            "value_type": "counts", "sex": m.sex, "sex_source": "metadata", "tissue": t,
            "donor": m.SUBJID, "age": m.age, "rin": m.SMRIN, "ischemic_time": m.SMTSISCH,
            "hardy": m.DTHHRDY.fillna(-1).astype(int).astype(str), "condition": "GTEx"})
        name = f"GTEx_{t}"
        save(counts.astype("float32"), PROC / name / "expr.parquet")
        save(meta, PROC / name / "meta.parquet")
        long = counts.astype("float32").reset_index().melt(id_vars="gene", var_name="sample_id", value_name="value")
        save(long, PROC / name / "expr_long.parquet")
        log(f"{name}: {counts.shape[0]:,} gènes x {counts.shape[1]} échantillons "
            f"({(meta.sex == 'female').sum()} F / {(meta.sex == 'male').sum()} H)")


if __name__ == "__main__":
    main()

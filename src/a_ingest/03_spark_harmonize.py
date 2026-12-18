"""Étape 1c — [Outil A] Pipeline PySpark : ingestion, harmonisation et statistiques.

Entrée  : data/processed/*/expr_long.parquet + meta.parquet (étapes 01 et 02)
Sorties : data/harmonized/
  expr_norm/     (partitionné par dataset) gene, sample_id, value, norm_log2, z, + métadonnées
  gene_stats/    moyenne, écart-type, n par dataset x gène x sexe x condition
  sex_contrast/  différence femmes - hommes (log2) brute par dataset x gène
  sample_qc/     taille de librairie, gènes détectés, sexe
Usage   : python src/a_ingest/03_spark_harmonize.py
Interface Spark : http://localhost:4040 pendant l'exécution.
"""
import sys
from functools import reduce
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import CFG, HARM, PROC, gene_annotation, log  # noqa: E402

from pyspark.sql import DataFrame, SparkSession, Window  # noqa: E402
from pyspark.sql import functions as F  # noqa: E402


def spark_session() -> SparkSession:
    return (SparkSession.builder.appName("genom-harmonize").master("local[*]")
            .config("spark.driver.memory", CFG["spark"]["driver_memory"])
            .config("spark.sql.shuffle.partitions", CFG["spark"]["shuffle_partitions"])
            .config("spark.sql.execution.arrow.pyspark.enabled", "true")
            .config("spark.driver.host", "127.0.0.1")
            .getOrCreate())


def main():
    spark = spark_session()
    spark.sparkContext.setLogLevel("WARN")
    dsets = sorted(p.name for p in PROC.iterdir() if (p / "expr_long.parquet").exists())
    log(f"{len(dsets)} datasets : {', '.join(dsets)}")

    # ---------- 1. Ingestion : union de tous les datasets
    longs, metas = [], []
    for d in dsets:
        longs.append(spark.read.parquet(str(PROC / d / "expr_long.parquet")).withColumn("dataset", F.lit(d)))
        metas.append(spark.read.parquet(str(PROC / d / "meta.parquet")))
    expr = reduce(DataFrame.unionByName, longs)
    meta = reduce(lambda a, b: a.unionByName(b, allowMissingColumns=True), metas)
    meta = meta.drop("dataset").withColumnRenamed("sample_id", "sid")

    # ---------- 2. Normalisation selon la technologie
    lib = expr.groupBy("dataset", "sample_id").agg(F.sum("value").alias("lib_size"),
                                                   F.sum((F.col("value") > 0).cast("int")).alias("n_detected"))
    x = (expr.join(lib, ["dataset", "sample_id"])
             .join(meta.select("sid", "value_type"), F.col("sample_id") == F.col("sid")).drop("sid"))
    x = x.withColumn("norm_log2", F.when(F.col("value_type") == "counts",
                                         F.log2((F.col("value") + 0.5) / (F.col("lib_size") + 1) * 1e6))
                                   .when(F.col("value_type") == "tpm", F.log2(F.col("value") + 1))
                                   .otherwise(F.col("value")))
    # z-score par gène à l'intérieur de chaque dataset (comparabilité inter-technologies)
    w = Window.partitionBy("dataset", "gene")
    x = x.withColumn("z", (F.col("norm_log2") - F.avg("norm_log2").over(w)) /
                     F.when(F.stddev("norm_log2").over(w) > 0, F.stddev("norm_log2").over(w)).otherwise(F.lit(1.0)))

    # ---------- 3. Annotation chromosomique (symbole -> chrX / chrY / autosome)
    # passage par un parquet plutôt que spark.createDataFrame : évite la dépendance pandas->Spark
    ann_path = HARM / "gene_annotation.parquet"  # sans '_' : Spark ignore les fichiers ainsi préfixés
    (gene_annotation().drop_duplicates("symbol")[["symbol", "chrom", "chrom_class", "gene_type"]]
     .rename(columns={"symbol": "gene"}).to_parquet(ann_path))
    ann_sdf = spark.read.parquet(str(ann_path))
    x = x.join(F.broadcast(ann_sdf), "gene", "left")

    meta_cols = ["sid", "sex", "sex_chrom", "gonad", "hormone", "condition", "tissue", "cell_type", "donor"]
    x = x.join(meta.select(*[c for c in meta_cols if c in meta.columns]),
               F.col("sample_id") == F.col("sid"), "left").drop("sid")
    x = x.cache()

    out = str(HARM / "expr_norm")
    x.drop("value_type").write.mode("overwrite").partitionBy("dataset").parquet(out)
    log(f"écrit {out}")

    # ---------- 4. Statistiques descriptives
    stats = (x.groupBy("dataset", "gene", "chrom_class", "sex", "condition")
               .agg(F.avg("norm_log2").alias("mean_log2"), F.stddev("norm_log2").alias("sd_log2"),
                    F.count("*").alias("n")))
    stats.write.mode("overwrite").parquet(str(HARM / "gene_stats"))

    sx = (x.filter(F.col("sex").isin("female", "male"))
           .groupBy("dataset", "gene", "chrom_class").pivot("sex", ["female", "male"]).avg("norm_log2")
           .withColumn("diff_F_minus_M", F.col("female") - F.col("male")))
    sx.write.mode("overwrite").parquet(str(HARM / "sex_contrast"))

    qc = (x.groupBy("dataset", "sample_id", "sex", "condition")
           .agg(F.first("lib_size").alias("lib_size"), F.first("n_detected").alias("n_detected"),
                F.avg(F.when(F.col("gene") == "XIST", F.col("norm_log2"))).alias("XIST"),
                F.avg(F.when(F.col("gene") == "RPS4Y1", F.col("norm_log2"))).alias("RPS4Y1")))
    qc.write.mode("overwrite").parquet(str(HARM / "sample_qc"))

    # ---------- 5. Résumé console
    qc.groupBy("dataset").agg(F.count("*").alias("samples"),
                              F.sum((F.col("sex") == "female").cast("int")).alias("F"),
                              F.sum((F.col("sex") == "male").cast("int")).alias("M")).orderBy("dataset").show(50, False)
    (sx.filter(F.col("chrom_class").isin("X", "Y")).groupBy("dataset", "chrom_class")
       .agg(F.round(F.avg("diff_F_minus_M"), 2).alias("mean_F_minus_M")).orderBy("dataset").show(50, False))
    spark.stop()


if __name__ == "__main__":
    main()

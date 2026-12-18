#!/usr/bin/env bash
# Téléchargement de toutes les données brutes du projet.
# Usage : bash scripts/download_all.sh            (tout)
#         bash scripts/download_all.sh geo        (GEO uniquement)
#         bash scripts/download_all.sh gtex|encode|ref
# Les téléchargements reprennent là où ils se sont arrêtés (curl -C -).
set -euo pipefail
cd "$(dirname "$0")/.."
RAW=data/raw
GEO=https://ftp.ncbi.nlm.nih.gov/geo/series
WHAT=${1:-all}

dl() {  # dl <url> <dossier>
  mkdir -p "$2"
  local f="$2/$(basename "${1%%\?*}")"
  if [[ -s "$f" ]]; then echo "  ✓ déjà présent : $f"; return; fi
  echo "  ↓ $1"
  curl -fL --retry 3 -C - -o "$f" "$1"
}

geo() {  # geo <GSE> <fichier suppl> ...
  local gse=$1; shift
  local stub="${gse:0:${#gse}-3}nnn"
  dl "$GEO/$stub/$gse/matrix/${gse}_series_matrix.txt.gz" "$RAW/$gse"
  for f in "$@"; do dl "$GEO/$stub/$gse/suppl/$f" "$RAW/$gse"; done
}

if [[ $WHAT == all || $WHAT == geo ]]; then
  echo "== GEO"
  geo GSE176033                                         # matrice de série (valeurs Illumina) suffit
  geo GSE212695 GSE212695_rnaseq_kallisto_genes.csv.gz
  geo GSE287081 GSE287081_raw_count_matrix.txt.gz
  geo GSE171709                                         # matrice de série (Ensembl IDs)
  geo GSE145079 GSE145079_DESeq2_final.xls.gz
  geo GSE193817 GSE193817_Proliferative.tsv.gz GSE193817_Quiescent.tsv.gz
  geo GSE115112 GSE115112_raw_counts_filtered.csv.gz GSE115112_coldata.csv.gz GSE115112_UCSC_Main_on_Human_kgXref.csv.gz
  geo GSE86457  GSE86457_hNSCs_batch1_androgens_24h_DEanalysis.csv.gz GSE86457_hNSCs_DHT_100nM_24h_DEanalysis.csv.gz
  geo GSE43292                                          # matrice de série (Affymetrix HuGene 1.0 ST)
  # Annotations de plateformes (sondes -> gènes)
  # (table de la plateforme seule, format SOFT texte ; GPL6244 ≈ 100 Mo)
  mkdir -p "$RAW/platforms"
  for p in GPL6885 GPL6244; do
    f="$RAW/platforms/$p.txt"
    [[ -s $f ]] && { echo "  ✓ déjà présent : $f"; continue; }
    echo "  ↓ $p"
    curl -fL --retry 3 -o "$f" "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=$p&targ=self&form=text&view=data"
  done
fi

if [[ $WHAT == all || $WHAT == gtex ]]; then
  echo "== GTEx v8 (comptes par tissu, ~15–25 Mo chacun)"
  G=https://storage.googleapis.com/adult-gtex
  for t in heart_left_ventricle heart_atrial_appendage artery_aorta artery_coronary artery_tibial; do
    dl "$G/bulk-gex/v8/rna-seq/counts-by-tissue/gene_reads_2017-06-05_v8_${t}.gct.gz" "$RAW/GTEx"
  done
  dl "$G/annotations/v8/metadata-files/GTEx_Analysis_v8_Annotations_SampleAttributesDS.txt" "$RAW/GTEx"
  dl "$G/annotations/v8/metadata-files/GTEx_Analysis_v8_Annotations_SubjectPhenotypesDS.txt" "$RAW/GTEx"
  # Optionnel (917 Mo) : tous les tissus
  # dl "$G/bulk-gex/v8/rna-seq/GTEx_Analysis_2017-06-05_v8_RNASeQCv1.1.9_gene_reads.gct.gz" "$RAW/GTEx"
fi

if [[ $WHAT == all || $WHAT == encode ]]; then
  echo "== ENCODE ESR1 ChIP-seq (ENCSR000BKN, GRCh38, pics IDR seuillés)"
  dl "https://www.encodeproject.org/files/ENCFF809UPQ/@@download/ENCFF809UPQ.bed.gz" "$RAW/ENCODE"
fi

if [[ $WHAT == all || $WHAT == ref ]]; then
  echo "== Références"
  # GENCODE v26 = annotation utilisée par GTEx v8 (Ensembl -> symbole, chromosome, TSS)
  dl "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_26/gencode.v26.annotation.gtf.gz" "$RAW/ref"
  # Orthologues souris <-> humain (MGI)
  dl "https://www.informatics.jax.org/downloads/reports/HOM_MouseHumanSequence.rpt" "$RAW/ref"
fi

echo "Terminé. Taille totale :"; du -sh "$RAW"

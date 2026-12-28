# Sexe, hormones et chromosomes sexuels dans l'expression génique

Pipeline intégratif reproductible : pour un gène donné, quelle part des différences d'expression
entre sexes est associée à la régulation hormonale, quelle part au complément chromosomique
(XX/XY), et existe-t-il une interaction entre les deux ?

📖 **Pour comprendre et utiliser la plateforme : [`GUIDE_UTILISATEUR.md`](GUIDE_UTILISATEUR.md)** (version web autonome : `app/static/guide-utilisateur.html`, lien dans la barre de gauche du site).

👉 **Lisez [`GUIDE.md`](GUIDE.md)** : installation, liens de téléchargement exacts, commande de
chaque étape, résultats obtenus et limites à citer.

## Démarrage rapide

```bash
make env && conda activate genom && make check
make all          # télécharge, ingère, analyse, modélise, exporte (~45 min)
make app          # application de visualisation -> http://localhost:8501
```

## Organisation

```
config/config.yaml            seuils, tissus GTEx, mémoire Spark, catalogue des datasets
scripts/download_all.sh       téléchargement GEO / GTEx / ENCODE / références
src/common.py                 annotations, normalisation, inférence du sexe, modèle linéaire modéré
src/a_ingest/
  01_geo_to_parquet.py        9 datasets GEO -> schéma commun          (étape 1)
  02_gtex_to_parquet.py       GTEx v8, 5 tissus cardiovasculaires      (étape 1)
  03_spark_harmonize.py       [A] PySpark : harmonisation + statistiques
src/b_analysis/
  04_sex_de.py                [B] différences selon le sexe            (étape 2)
  05_hormone_de.py            [B] œstradiol / androgènes               (étape 3)
  06_chromosome.py            [B] XX / XY / XXY / X0, dosage du X      (étape 4)
  07_fcg_interaction.py       [B] hormone × chromosome (FCG souris)    (étape 5)
  08_enrichment.py            [B] Hallmark, KEGG, GO, Reactome
src/c_graph/
  09_build_graph.py           [C] graphe TF + ESR1 ChIP-seq + co-expression
  10_train_gnn.py             [C] GAT vs GCN vs XGBoost + SHAP
src/e_cvae/11_cvae.py         [E] VAE conditionnel et contrefactuels
src/d_powerbi/12_export_powerbi.py  [D] modèle en étoile pour Power BI
app/app.py                    application de visualisation des gènes (9 onglets, bilingue EN/FR, anglais par défaut : bouton en haut)
```

## Résultats principaux (données réelles, pipeline exécuté)

* GTEx, 2 196 échantillons cardiovasculaires : 72 à 461 gènes biaisés par le sexe selon le tissu (padj < 0,05 et |log2FC| > 0,25 ; 80 à 1 440 avec le seuil padj seul),
  avec une forte sur-représentation des chromosomes X et Y.
* hiPSC isogéniques : le dosage du chrX est compensé globalement ; seuls les gènes échappant à
  l'inactivation s'écartent (XIST, PRRG3, CSF2RA, XG, ELF4…).
* Souris Four Core Genotypes : l'hormone domine (≈ 1 700–2 000 gènes), la gonade suit
  (180–324 gènes), le chromosome ne concerne que 6–8 gènes, et aucune interaction
  hormone × chromosome ne survit à la correction multiple avec 5 animaux par groupe.

Les limites méthodologiques sont listées en fin de `GUIDE.md` et doivent accompagner toute
présentation de ces résultats.

# Guide d'exécution — Mac Air M4

Projet : part hormonale, part chromosomique et interaction dans les différences d'expression
génique entre sexes, avec les 5 outils demandés (A… E) intégrés à une application de visualisation.

---

## 0. Installation (une fois, ~15 min)

```bash
cd ~/Desktop/genom

# 1) Miniforge (conda/mamba natif Apple Silicon) si absent
brew install --cask miniforge && conda init zsh && exec zsh

# 2) Environnement (Python 3.11 + Java 17 + PySpark + PyTorch MPS + …)
make env            # équivaut à : mamba env create -f environment.yml
conda activate genom
make check          # doit afficher pyspark 3.5.x | torch 2.x | MPS True
```

Pourquoi Python 3.11 : PySpark 3.5 utilise encore `distutils`, retiré de Python 3.12+.
Pourquoi `openjdk=17` dans l'environnement : Spark tourne sur la JVM ; aucun Java système n'est requis.

---

## 1. Étape 1 — Collecte et préparation des données

### 1.1 Téléchargement (~365 Mo, 10 min)

```bash
make download                      # tout
bash scripts/download_all.sh geo   # ou par bloc : geo | gtex | encode | ref
```

Liens exacts utilisés (tous vérifiés et accessibles sans compte) :

| Source | URL |
|---|---|
| GSE176033 (FCG souris) | `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE176nnn/GSE176033/matrix/GSE176033_series_matrix.txt.gz` |
| GSE212695 (cœur) | `…/GSE212nnn/GSE212695/suppl/GSE212695_rnaseq_kallisto_genes.csv.gz` |
| GSE287081 (HAEC) | `…/GSE287nnn/GSE287081/suppl/GSE287081_raw_count_matrix.txt.gz` |
| GSE171709 (E2 SMC/EC) | `…/GSE171nnn/GSE171709/matrix/GSE171709_series_matrix.txt.gz` |
| GSE145079 (XX/XY/XXY/X0) | `…/GSE145nnn/GSE145079/suppl/GSE145079_DESeq2_final.xls.gz` |
| GSE193817 (SMC aorte) | `…/GSE193nnn/GSE193817/suppl/GSE193817_{Proliferative,Quiescent}.tsv.gz` |
| GSE115112 (E2 sein) | `…/GSE115nnn/GSE115112/suppl/GSE115112_{raw_counts_filtered,coldata,UCSC_Main_on_Human_kgXref}.csv.gz` |
| GSE86457 (androgènes) | `…/GSE86nnn/GSE86457/suppl/GSE86457_hNSCs_*_DEanalysis.csv.gz` |
| GSE43292 (carotide) | `…/GSE43nnn/GSE43292/matrix/GSE43292_series_matrix.txt.gz` |
| Plateformes GPL6885 / GPL6244 | `https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL6885&targ=self&form=text&view=data` |
| GTEx v8 comptes par tissu | `https://storage.googleapis.com/adult-gtex/bulk-gex/v8/rna-seq/counts-by-tissue/gene_reads_2017-06-05_v8_<tissu>.gct.gz` |
| GTEx v8 métadonnées | `https://storage.googleapis.com/adult-gtex/annotations/v8/metadata-files/GTEx_Analysis_v8_Annotations_{SampleAttributesDS,SubjectPhenotypesDS}.txt` |
| ENCODE ESR1 (ENCSR000BKN) | `https://www.encodeproject.org/files/ENCFF809UPQ/@@download/ENCFF809UPQ.bed.gz` (pics IDR, GRCh38) |
| GENCODE v26 (= annotation GTEx v8) | `https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_26/gencode.v26.annotation.gtf.gz` |
| Orthologues MGI | `https://www.informatics.jax.org/downloads/reports/HOM_MouseHumanSequence.rpt` |

> ⚠ Le fichier ENCODE ne se télécharge qu'en suivant la redirection (`curl -fL`) ; le script le fait.
> Les comptes GTEx tous tissus (917 Mo) sont commentés dans le script : décommentez si besoin.

### 1.2 Conversion au format standard

```bash
make ingest     # src/a_ingest/01_geo_to_parquet.py puis 02_gtex_to_parquet.py
```

Produit `data/processed/<DATASET>/{expr,expr_long,meta}.parquet`.
`meta.parquet` a toujours les mêmes colonnes : `sample_id, dataset, organism, tech, value_type,
sex, sex_source, sex_chrom, gonad, hormone, dose, time_h, tissue, cell_type, condition, donor, batch`.
C'est ce schéma commun qui rend les datasets comparables malgré les technologies différentes.

Points techniques résolus dans le code :

* **Sondes → gènes** : GPL6885 via la colonne `Symbol`, GPL6244 via `gene_assignment`
  (`accession // SYMBOLE // description`), une sonde par gène (la plus exprimée).
* **Ensembl → symbole** : via GENCODE v26, versions `.12` retirées.
* **Sexe manquant** (GSE171709, GSE193817, GSE86457, GSE43292) : inféré à partir de
  `moyenne(RPS4Y1, DDX3Y, KDM5D, UTY, EIF1AY, USP9Y, ZFY) − XIST`, chaque valeur rapportée à la
  médiane de l'échantillon ; seuil absolu à 0. **Validé à 100 %** sur GSE212695 et GSE287081,
  où GEO donne le sexe. Résultats obtenus : GSE193817 = 222 H / 62 F, GSE43292 = 52 H / 12 F,
  GSE171709 et GSE86457 = lignées **entièrement masculines** (information absente de GEO).
  GPL6244 n'a pas de sonde XIST : pour GSE43292 l'inférence repose sur le seul chrY, donc moins fiable.
* **Souris → humain** : orthologues 1:1 MGI. Attention, l'ancienne annotation Illumina ne retrouve
  que 4 549 orthologues sur 9 917 gènes ; l'analyse FCG (étape 5) travaille donc sur les
  **symboles souris** (`expr_mouse.parquet`) et ne traduit qu'à la fin, pour ne pas perdre de puissance.

### 1.3 Outil A — Pipeline PySpark

```bash
make spark      # src/a_ingest/03_spark_harmonize.py — interface : http://localhost:4040
```

Ce que fait réellement Spark ici (et pourquoi c'est justifié) : union des 14 tables longues
(~75 millions de lignes gène × échantillon), normalisation conditionnelle selon `value_type`
(log2 CPM pour les comptes, log2(TPM+1), intensités déjà en log2), z-score par gène
**à l'intérieur de chaque dataset** via une fenêtre `partitionBy(dataset, gene)`,
jointure diffusée (`broadcast`) avec l'annotation chromosomique, puis trois agrégations.

Sorties dans `data/harmonized/` : `expr_norm/` (partitionné par dataset), `gene_stats/`,
`sex_contrast/` (différence F−H brute par gène), `sample_qc/` (taille de librairie, XIST, RPS4Y1).

Mémoire : `spark.driver_memory: 8g` dans `config/config.yaml` (16 Go de RAM) ; passez à `12g` si 24 Go.

---

## 2. Étapes 2 à 5 — Analyses statistiques (Outil B)

```bash
make analyses
```

Le moteur statistique commun est `lm_fit()` dans `src/common.py` : régression linéaire
vectorisée sur tous les gènes à la fois, avec **modération de variance façon limma**
(`s²_post = (d0·s0 + df·s²)/(d0 + df)`), indispensable avec 3 à 5 réplicats, puis correction
Benjamini-Hochberg.

### Étape 2 — `04_sex_de.py` : différences selon le sexe

| Dataset | Modèle | Résultat obtenu (padj < 0,05) |
|---|---|---|
| GTEx cœur VG (n=432) | `~ sexe + âge + RIN + ischémie + Hardy` | 174 gènes |
| GTEx auricule (n=429) | idem | 181 |
| GTEx aorte (n=432) | idem | 935 |
| GTEx coronaire (n=240) | idem | 80 |
| GTEx tibiale (n=663) | idem | 1 440 |
| GSE212695 (7 donneurs) | moyenne par donneur puis `~ sexe` | 25 |
| GSE193817 (n=284) | `~ sexe + condition` | 88 |
| GSE43292 (32 patients) | `~ patient + plaque + plaque×F` | 4 176 pour plaque vs intact |

Contrôle de validité : les chromosomes X et Y sont massivement sur-représentés parmi les gènes
significatifs (ex. aorte : 15 gènes du Y et 43 du X pour 403 autosomiques, alors que le Y ne compte
qu'une quarantaine de gènes exprimés) — c'est le signal attendu.

> Le modèle GSE212695 moyenne les 4 chambres par donneur : traiter les 20 échantillons comme
> indépendants gonflerait artificiellement la significativité (pseudo-réplication).

### Étape 3 — `05_hormone_de.py` : régulation hormonale

Résultats obtenus : GSE115112 (sein) 21 gènes à 6 h et 26 à 24 h ; GSE287081 (surexpressions
liées à l'athérosclérose) 1 125 gènes pour PLVAP et 425 pour FAM110D dans TeloHAEC ;
GSE86457 (androgènes sur cellules neurales) 1 seul gène à DHT 100 nM ; GSE171709 (E2 sur
progéniteurs vasculaires) 0 gène.

Ces deux derniers résultats sont **négatifs et attendus** : 3 réplicats par condition, et pour
GSE171709 l'effet E2 est confondu avec 30 h de culture supplémentaires (aucun véhicule à 30 h).
À signaler comme limite, pas à masquer. `receptor_expression.parquet` donne le niveau d'ESR1,
ESR2, GPER1, AR, PGR… par dataset : c'est l'explication probable (un tissu sans récepteur ne
peut pas répondre).

### Étape 4 — `06_chromosome.py` : dosage chromosomique

hiPSC isogéniques, contrastes XY vs XX, XXY vs XX, XXY vs XY (X0 : n=1, descriptif seulement).
Résultat : la médiane de log2(XX/XY) est identique pour le chrX et pour les autosomes
(−0,10 vs −0,05) — c'est **l'inactivation du X qui compense le dosage**, et seuls les gènes
échappant à l'inactivation s'écartent. Le fichier `x_dosage.parquet` liste ces candidats
(XIST en tête, puis PRRG3, CSF2RA, XG, ELF4, CD99L2…), avec le marqueur `escape_candidate`.

### Étape 5 — `07_fcg_interaction.py` : hormone × chromosome (cœur du projet)

Plan Four Core Genotypes, deux tissus, effectifs équilibrés (4 à 5 souris par case) :

```
                 E2   T   none
XX                5    5     5
XXSry             5    5     5
XY-               5    5     5
XY-Sry            5    5     5     (foie ; adipeux quasi identique)
```

Modèle par gène : `expression ~ chromosome + hormone + gonade + chromosome:hormone`,
tests F de type II, puis **décomposition de la variance** en `frac_chrom`, `frac_hormone`,
`frac_gonad`, `frac_interaction`, `frac_residual` (somme = 1). C'est exactement la réponse à
la question centrale, gène par gène.

Résultat obtenu :

| Tissu | chromosome | hormone | gonade | interaction |
|---|---|---|---|---|
| Foie | 8 gènes | **1 991** | 180 | 0 |
| Tissu adipeux inguinal | 6 | **1 693** | 324 | 0 |

Conclusion à écrire telle quelle : dans ce modèle murin, **le traitement hormonal domine
largement**, l'effet gonadique (organisationnel) vient ensuite, l'effet du complément
chromosomique ne concerne qu'une poignée de gènes, et **aucune interaction
hormone × chromosome ne survit à la correction multiple** avec 5 animaux par groupe.
Un effet d'interaction n'est pas exclu : il est simplement hors de portée de cette puissance.
La colonne `frac_interaction` permet de classer les gènes candidats pour une étude ultérieure.

### Enrichissements

```bash
make enrich     # 08_enrichment.py, nécessite Internet (Enrichr)
```
Hallmark, KEGG, GO BP et Reactome, séparément pour les gènes UP et DOWN de chaque contraste.

Ces enrichissements servent de **contrôles positifs** et le pipeline les passe :

| Liste de gènes | Voie retrouvée | padj |
|---|---|---|
| GSE115112, E2 6 h, UP | Hallmark **Estrogen Response Late** | 0,004 |
| GTEx aorte, femmes > hommes | Hallmark **Estrogen Response Late** | 0,025 |
| GSE145079, XY vs XX, UP | **HDMs Demethylate Histones** (KDM5C/KDM5D/KDM6A/UTY) | 0,010 |
| GSE145079, XXY vs XX, UP | **Positive Regulation Of Male Gonad Development** | 0,033 |

Autrement dit : les cellules traitées à l'œstradiol répondent bien par la voie des œstrogènes,
et les contrastes chromosomiques ressortent sur les paralogues X/Y des déméthylases d'histones —
exactement ce que la littérature prédit. C'est la meilleure preuve que la chaîne de traitement est correcte.

---

## 3. Étape 6 — Intégration, IA explicable, visualisation

### Outil C — Graphe de régulation + GAT vs baselines

```bash
make graph      # 09_build_graph.py
make gnn        # 10_train_gnn.py
```

**Tâche d'apprentissage** : prédire si un gène est biaisé par le sexe dans GTEx (positif = significatif
dans ≥ 2 tissus ; négatif = padj > 0,5 partout ; les gènes du chrY sont **exclus**, sinon la tâche est triviale).

**Arêtes** : TF→cible (CollecTRI/OmniPath), ESR1→cible (pic ChIP-seq ENCODE à ±10 kb du TSS GENCODE),
co-expression (5 plus proches voisins, |r| > 0,7, GTEx cœur VG).

**Caractéristiques des nœuds** : statistiques t des réponses hormonales, des contrastes chromosomiques,
du dosage X, les parts de variance FCG, la liaison ESR1, l'effet plaque, la classe chromosomique, le degré.
**Aucune caractéristique issue du contraste de sexe GTEx** — ce serait de la fuite d'information.

**Modèles comparés** sur les mêmes découpages, 5 graines : `xgb`, `xgb_neigh` (features + moyenne
des voisins = baseline « graphe sans GNN »), `gcn`, `gat`. Métriques AUROC et AUPRC, avec l'AUPRC
du hasard affichée pour référence.

**Explicabilité** : SHAP (TreeExplainer) sur XGBoost, agrégé par **famille** de facteurs
(hormone / chromosome / FCG / ESR1 / athérosclérose / génomique / graphe) → `shap_by_family.csv`,
plus les valeurs SHAP locales par gène. Côté GAT, les poids d'attention par arête sont exportés :
ils disent quels voisins le modèle a jugés informatifs.

**Résultats obtenus** (17 660 nœuds, 41 435 arêtes : 28 743 TF→cible, 11 322 co-expression,
1 370 ESR1 ; 6 050 gènes étiquetés dont 2,8 % positifs ; 3 graines dans `metrics.csv`, le script en lance 5 par défaut) :

| Modèle | AUROC | AUPRC |
|---|---|---|
| `xgb_neigh` (features + voisins) | **0,775** | 0,111 |
| `gcn` | 0,757 | **0,127** |
| `xgb` | 0,754 | 0,110 |
| `gat` | 0,690 | 0,104 |
| hasard | 0,500 | 0,028 |

Lecture honnête : tous les modèles battent nettement le hasard (AUPRC × 4), mais **le GAT est le
moins bon**. Avec 172 gènes positifs, un graphe peu dense et des features partiellement manquantes,
l'attention n'a pas de quoi s'exprimer. Ne présentez pas le GAT comme supérieur : le résultat
intéressant est précisément que la baseline simple « features + moyenne des voisins » suffit ici.

Répartition SHAP obtenue : athérosclérose 0,67 · génomique 0,18 · hormone 0,11 · chromosome 0,02 ·
graphe 0,02 · ESR1 et FCG ≈ 0.

> ⚠ Deux biais à signaler plutôt qu'à masquer. (1) `genomic:mean_expr` capte surtout la **puissance
> statistique** : un gène fortement exprimé a plus de chances d'être déclaré significatif dans GTEx.
> (2) Les features FCG sont nulles pour les 3/4 des gènes sans orthologue souris, ce qui écrase
> mécaniquement leur importance. Pour une analyse plus propre, relancez en restreignant les nœuds
> aux gènes ayant un orthologue.

> Honnêteté scientifique : ce modèle prédit une **association**, pas une causalité. Il sert à
> hiérarchiser des hypothèses, et SHAP indique quelle famille de facteurs porte le signal.

### Outil E — VAE conditionnel

```bash
make cvae       # 11_cvae.py --device mps  (GPU Apple)
```

Encodeur `q(z|x,c)`, décodeur `p(x|z,c)` avec `c = [XY, testes, T, E2]`, plus un **adversaire à
gradient inversé** qui tente de retrouver `c` depuis `z` : cela force `z` à ne pas contenir
l'information de condition, donc à séparer « identité de l'échantillon » et « effets sexe/hormone ».

**Contrefactuel** : on encode un échantillon réel, puis on décode le même `z` avec une condition
modifiée (XX→XY, ovaires→testicules, rien→E2, rien→T). La différence moyenne estime l'effet de
chaque facteur, de façon non linéaire.

**Validation intégrée** : `validation.csv` donne la corrélation de Pearson entre ces effets
contrefactuels et les coefficients du modèle linéaire de l'étape 5. Corrélations obtenues :

| Effet contrefactuel | Foie | Tissu adipeux |
|---|---|---|
| ovaires → testicules | **0,96** | **0,97** |
| rien → testostérone | 0,91 | 0,56 |
| rien → œstradiol | 0,83 | 0,87 |
| XX → XY | 0,64 | 0,68 |

**Validation étendue** (`13_validate_cvae.py` → `validation_extended.csv`, `positive_controls.csv`) : en plus du
r de Pearson, concordance de signe (66–91 % des gènes ; 87–100 % parmi les 10 % d'effets linéaires les plus forts),
recouvrement des 100 gènes les plus touchés (33–88) et pente de régression (0,21–0,74 : le CVAE **sous-estime
l'amplitude** des effets, il faut lire classements et signes). Contrôles positifs XX→XY : *DDX3Y* monte (+1,7 à +1,9 log2) et *XIST* baisse (−0,6 à −0,8) dans les deux tissus. Limite : cet accord est une cohérence interne (mêmes
souris), pas une validation externe.

Le CVAE retrouve donc les effets du modèle linéaire sans en avoir la formule : c'est le
garde-fou qui autorise à présenter ses contrefactuels. La corrélation plus faible pour XX→XY
est cohérente avec le fait que l'effet chromosomique est très petit dans ces données (6–8 gènes
significatifs) : le modèle a peu de signal à apprendre.

### Outil D — Dashboard Power BI

```bash
make powerbi    # 12_export_powerbi.py -> powerbi/*.csv
```

Modèle en étoile : `dim_gene`, `dim_dataset` et les tables de faits `fact_de`, `fact_fcg`,
`fact_expr_stats`, `fact_shap`, `fact_cvae`, `fact_model_metrics`.

Dans Power BI Desktop (Windows ; sur Mac, utilisez Power BI Service dans le navigateur ou une VM) :
1. **Obtenir les données → Dossier** → `~/Desktop/genom/powerbi` → charger les CSV.
2. **Modèle** : relier `dim_gene[gene]` (1) → `fact_*[gene]` (*), et `dim_dataset[dataset]` → `fact_de[dataset]`.
3. Mesures DAX utiles :
   ```DAX
   Gènes significatifs = CALCULATE(DISTINCTCOUNT(fact_de[gene]), fact_de[significant] = TRUE())
   Part hormonale = AVERAGE(fact_fcg[frac_hormone])
   Part chromosomique = AVERAGE(fact_fcg[frac_chrom])
   Part interaction = AVERAGE(fact_fcg[frac_interaction])
   ```
4. Pages suggérées : vue d'ensemble (cartes + matrice dataset × classe chromosomique),
   volcan (nuage logFC vs −log10 padj avec segment sur le contraste), décomposition FCG
   (barres empilées 100 % par tissu), modèles (AUROC/AUPRC), SHAP (barres par famille).

### Application de visualisation des gènes (intègre A à E)

```bash
make app        # streamlit run app/app.py  ->  http://localhost:8501
```

Neuf onglets, tous pilotés par le sélecteur de gène de la barre latérale :
vue d'ensemble (décomposition de variance FCG), sexe (forest plot + distribution réelle),
hormones (réponses + carte des récepteurs), chromosomes (XX/XY/XXY/X0 + dosage X),
hormone × chromosome (graphique d'interaction : des lignes non parallèles = interaction),
réseau (voisins colorés par type d'arête), IA explicable (comparaison des modèles + SHAP local),
CVAE contrefactuel (effets + espace latent), enrichissements.

---

## 4. Tout enchaîner

```bash
conda activate genom
make all        # download → ingest → spark → analyses → enrich → graph → gnn → cvae → powerbi
make app
```

Durées observées sur M4 : téléchargement 10 min, ingestion 8 min, Spark 6 min,
analyses 4 min, enrichissements 3 min, graphe + GNN 8 min, CVAE 4 min, export Power BI 1 min.

Volumes produits : `data/raw` 365 Mo, `data/harmonized/expr_norm` 954 Mo (75 M de lignes),
`powerbi/` 8 CSV dont `fact_expr_stats.csv` (1,08 M lignes) et `fact_de.csv` (383 k lignes).

### Vérifier que tout a fonctionné

Trois contrôles à refaire après chaque exécution :

1. **Spark** affiche en fin de job la différence F−H moyenne par classe chromosomique.
   Attendu : chrY ≈ **−8,5** dans GTEx (les femmes n'ont pas de Y) et chrX légèrement positif
   (+0,03 à +0,14, gènes échappant à l'inactivation). C'est le test le plus parlant.
2. **Enrichissements** : « Estrogen Response Late » doit sortir sur GSE115112 traité à l'E2.
3. **CVAE** : `results/cvae/validation.csv` doit montrer r > 0,7 pour l'effet gonadique.

Si l'un des trois échoue, c'est une erreur de traitement en amont, pas un résultat biologique.

---

## 5. Limites à écrire dans le mémoire

1. **GSE176033 est le seul plan expérimental croisé** ; il est murin. Les conclusions
   hormone/chromosome/interaction ne se transposent pas automatiquement à l'humain.
2. **Aucune interaction significative** après correction multiple (5 animaux/groupe).
   Le résultat à rapporter est la **hiérarchie** (hormone ≫ gonade > chromosome), pas une
   absence d'interaction démontrée.
3. **Le sexe de 4 datasets sur 9 est inféré** et non annoté ; la méthode est validée à 100 %
   là où la vérité existe, mais GSE43292 (sans sonde XIST) reste moins fiable.
4. **Les datasets humains ne séparent pas hormones et chromosomes** : chez l'humain, XX
   s'accompagne presque toujours d'un environnement hormonal féminin. La décomposition
   demandée dans l'énoncé n'est donc identifiable que dans le modèle FCG.
5. **GSE212695** : 20 échantillons GEO = 7 donneurs (et non les 31 individus du résumé de l'étude).
   **GSE287081** : les données déposées sont les surexpressions, pas le single-cell des plaques.
6. **GSE171709** : l'effet de l'œstradiol est confondu avec 30 h de culture supplémentaires.
7. **Le GNN prédit une association**, jamais une causalité ; les contrefactuels du CVAE sont des
   extrapolations de modèle, à valider contre le modèle linéaire (`validation.csv`).
8. **Le GAT n'est pas le meilleur modèle ici** (AUROC 0,69 contre 0,78 pour une baseline
   XGBoost + voisins). À présenter comme tel : la comparaison aux baselines est le résultat,
   pas un détail méthodologique.
9. **L'importance SHAP est biaisée** par la puissance statistique (expression moyenne) et par
   les valeurs manquantes imputées à zéro pour les gènes sans orthologue souris.


---

## Annexe — Correspondance souris → humain et onglet « Intégration & maladie »

* `mouse_to_human()` (`src/common.py`) renvoie désormais deux niveaux : `1:1` (orthologue strict MGI, prioritaire)
  et `symbol` (repli : symbole souris en majuscules = symbole humain libre, sans ambiguïté). Les résultats FCG
  portent la colonne `ortholog_method`. Le repli est **moins rigoureux** (risque de paralogue) : à signaler.
  Effet : 3 892 → 4 027 gènes avec décomposition hormone/chromosome/gonade ; CVAE : 4 712 gènes.
* Les graphes/GNN (`09`, `10`) n'ont **pas** été relancés : leurs variables FCG reposent encore sur les orthologues 1:1.
* Onglet **Intégration & maladie** : effets sexe / hormone / caryotype / plaque pour le gène, puis recoupements
  entre listes de gènes (test exact de Fisher, 8 croisements non corrigés pour les tests multiples).
  Résultat global : fort recoupement sexe × caryotype (gènes du X), pas de recoupement démontré sexe × hormone
  ni sexe × plaque ; aucun effet sexe × plaque significatif (GSE43292 : 6 femmes, 26 hommes → faible puissance).

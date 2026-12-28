# Guide d'utilisation complet — Explorateur « Sexe · Hormones · Chromosomes »

*Un mode d'emploi détaillé, en français, pour comprendre chaque onglet, chaque graphique et chaque tableau de la plateforme, avec la signification biologique de ce que l'on voit. Aucune formation en bioinformatique n'est nécessaire.*

---

## Sommaire

1. [À quoi sert la plateforme ?](#1-à-quoi-sert-la-plateforme-)
2. [Le vocabulaire de base](#2-le-vocabulaire-de-base-en-15-mots)
3. [D'où viennent les données ?](#3-dou-viennent-les-données-)
4. [Le haut de la page et la barre de gauche](#4-le-haut-de-la-page-et-la-barre-de-gauche)
5. [Les 10 onglets, un par un](#5-les-10-onglets-un-par-un)
   - [Onglet 1 — Vue d'ensemble](#onglet-1--vue-densemble)
   - [Onglet 2 — Intégration & maladie](#onglet-2--intégration--maladie)
   - [Onglet 3 — Sexe (humain)](#onglet-3--sexe-humain)
   - [Onglet 4 — Hormones](#onglet-4--hormones)
   - [Onglet 5 — Chromosomes](#onglet-5--chromosomes)
   - [Onglet 6 — Hormone × chromosome](#onglet-6--hormone--chromosome)
   - [Onglet 7 — Réseau](#onglet-7--réseau)
   - [Onglet 8 — IA explicable](#onglet-8--ia-explicable)
   - [Onglet 9 — CVAE contrefactuel](#onglet-9--cvae-contrefactuel)
   - [Onglet 10 — Enrichissements](#onglet-10--enrichissements)
6. [Trois parcours guidés](#6-trois-parcours-guidés)
7. [Les résultats principaux de l'étude](#7-les-résultats-principaux-de-létude)
8. [Ce que la plateforme ne permet PAS de conclure](#8-ce-que-la-plateforme-ne-permet-pas-de-conclure)
9. [Questions fréquentes](#9-questions-fréquentes)
10. [Glossaire](#10-glossaire)

---

## 1. À quoi sert la plateforme ?

### La question de recherche

Les hommes et les femmes n'expriment pas exactement les mêmes gènes, y compris dans le cœur et les artères. Cette différence peut venir de **deux causes** :

* les **hormones** (œstrogènes, testostérone…) : ce sont des messagers chimiques qui allument ou éteignent des gènes ;
* les **chromosomes sexuels** : les femmes ont en général deux chromosomes X (**XX**), les hommes un X et un Y (**XY**). Avoir un ou deux X, ou un Y, change directement l'activité de certains gènes, **indépendamment des hormones**.

**La question centrale de la plateforme :** *pour un gène donné, quelle part de la différence entre sexes vient des hormones, quelle part vient des chromosomes, et est-ce que les deux se combinent ?* Et en plus : *ces gènes sont-ils liés à une maladie comme l'athérosclérose (plaques dans les artères) ?*

### L'idée en une image

Imaginez que chaque gène est une **lampe** dont l'intensité est l'« expression » du gène.

* L'**interrupteur hormonal** : la lampe s'allume plus fort quand il y a de l'œstradiol, par exemple.
* L'**interrupteur chromosomique** : la lampe est plus forte chez XX que chez XY, même sans hormone.
* Parfois les deux interrupteurs sont **reliés** (on parle d'**interaction**) : l'effet de l'un dépend de l'autre.

La plateforme montre, gène par gène, **quel interrupteur bouge la lampe**, à partir de neuf jeux de données publics réels.

### Comment l'utiliser en trois gestes

1. Choisissez un **gène** dans le menu de gauche (par exemple `XIST`).
2. Parcourez les **onglets** : chacun montre ce gène sous un angle différent.
3. Lisez la **synthèse** (onglet 1) et les **encadrés « comment lire »** : ils disent ce que le résultat signifie.

> **Important :** la plateforme montre des **associations observées**, jamais des preuves de cause à effet. Elle sert à formuler des hypothèses, pas à les démontrer.

---

## 2. Le vocabulaire de base (en 15 mots)

| Mot | Explication simple |
|---|---|
| **Gène** | Une « recette » dans l'ADN. Chaque gène a un nom court, en majuscules : `XIST`, `ESR1`… |
| **Expression** | Le niveau d'activité d'un gène : combien de « copies de la recette » la cellule fabrique. Mesurée par séquençage (RNA-seq) ou puces à ADN. |
| **log2FC** (« logFC ») | **La taille de la différence** entre deux groupes, sur une échelle logarithmique. `0` = aucune différence. `+1` = **2 fois plus** dans le premier groupe. `−1` = 2 fois moins. `+0,5` ≈ 41 % de plus. `+0,25` ≈ 19 % de plus. |
| **padj** (p ajusté) | **La fiabilité statistique** : la probabilité que la différence soit due au hasard, corrigée du fait qu'on teste des milliers de gènes à la fois. **Plus c'est petit, plus c'est fiable.** Seuil de l'étude : `padj < 0,05`. |
| **Significatif** | Un résultat qui passe **les deux** filtres de l'étude : `padj < 0,05` **et** différence d'au moins `0,25` en log2FC (≈ 19 %). |
| **Intervalle de confiance (IC 95 %)** | Le trait horizontal autour d'un point : la plage où se trouve très probablement la vraie valeur. Si le trait **traverse le 0**, on ne peut pas affirmer qu'il y a une différence. |
| **XX / XY / XXY / X0** | Les combinaisons de chromosomes sexuels (caryotypes). XX = typiquement femme, XY = typiquement homme, XXY = syndrome de Klinefelter, X0 = syndrome de Turner. |
| **Inactivation du X** | Chez les XX, l'un des deux X est « mis en veille » pour que les femmes n'aient pas le double de produits des gènes du X. Le gène **XIST** fabrique l'ARN qui éteint ce X. |
| **Gène « échappeur »** | Un gène du X qui **échappe** à cette mise en veille : il reste actif sur les deux X, donc plus exprimé chez XX que chez XY (ex. `KDM6A`, `KDM5C`, `DDX3X`). |
| **Œstradiol (E2)** | La principale hormone « féminine » (un œstrogène). Agit surtout via les récepteurs `ESR1`/`ESR2`. |
| **Androgènes** | Hormones « masculines » : testostérone, DHT, R1881 (un androgène de synthèse). Agissent surtout via le récepteur `AR`. |
| **Récepteur hormonal** | La « serrure » à laquelle l'hormone se fixe pour agir : `ESR1`, `ESR2`, `GPER1` (œstrogènes), `AR` (androgènes), `PGR` (progestérone). |
| **Orthologue** | Le gène équivalent chez une autre espèce. Le gène `Ar` de la souris correspond au gène `AR` humain. |
| **Plaque d'athérosclérose** | Dépôt de graisse et de cellules qui rétrécit une artère. C'est la maladie étudiée ici. |
| **Association vs cause** | « Deux choses vont ensemble » n'est **pas** « l'une provoque l'autre ». La plateforme montre des associations. |

### Comment lire un log2FC : mini-tableau de conversion

| log2FC | Signification |
|---|---|
| `0` | identique |
| `+0,25` / `−0,25` | ≈ 19 % de plus / de moins (le seuil minimal de l'étude) |
| `+1` / `−1` | 2 fois plus / 2 fois moins |
| `+2` / `−2` | 4 fois plus / 4 fois moins |
| `+4,5` / `−4,5` | ≈ 23 fois plus / moins (ordre de grandeur des gènes du chromosome Y entre XX et XY) |

---

## 3. D'où viennent les données ?

Tout provient de **bases de données publiques** (GEO, GTEx). Aucune donnée n'a été inventée.

| Jeu de données | Ce que c'est | Rôle dans l'étude |
|---|---|---|
| **GTEx v8** | 2 196 échantillons de **personnes décédées**, 5 tissus cardiovasculaires : ventricule gauche, appendice auriculaire (oreillette), aorte, artère coronaire, artère tibiale | **La référence humaine** : y a-t-il une différence femmes/hommes dans un vrai tissu ? |
| **GSE212695** | Cœurs humains sains (20 échantillons, 7 donneurs), plusieurs cavités cardiaques | Différence de sexe, confirmation |
| **GSE193817** | Cellules musculaires lisses de l'aorte, **151 donneurs** | Différence de sexe dans un type cellulaire précis |
| **GSE43292** | **Plaques carotidiennes vs tissu sain** du même patient (32 patients : 6 femmes, 26 hommes) | L'effet de la **maladie** et sa différence selon le sexe |
| **GSE287081** | Cellules endothéliales d'aorte où l'on **surexprime** `PLVAP` ou `FAM110D` (deux gènes liés à l'athérosclérose) | Quels gènes ces facteurs de maladie dérèglent-ils ? |
| **GSE171709** | Œstradiol sur des progéniteurs de cellules endothéliales et musculaires lisses | Réponse hormonale dans les cellules de la paroi des artères |
| **GSE115112** | Œstradiol (6 h et 24 h) sur des organoïdes de sein | **Contrôle positif** : la réponse à l'œstradiol y est bien connue |
| **GSE86457** | Androgènes (DHT, testostérone, R1881) sur des cellules souches neurales | Réponse aux androgènes |
| **GSE145079** | Cellules souches pluripotentes **isogéniques** (mêmes gènes, seuls les chromosomes sexuels changent) : XX, XY, XXY, X0 | **L'effet des chromosomes seuls**, sans hormones |
| **GSE176033** | **Souris « Four Core Genotypes »** (4 génotypes), foie et tissu adipeux, traitées par rien / testostérone / œstradiol | **Séparer expérimentalement** chromosomes, gonades et hormones |
| **ENCODE** | ChIP-seq d'ESR1 | Où le récepteur aux œstrogènes se fixe sur l'ADN |

### La souris « Four Core Genotypes » (FCG) : pourquoi elle est essentielle

Chez l'humain, XX va presque toujours avec un environnement hormonal féminin : impossible de séparer les deux effets. Chez cette souris, on a **dissocié** :

* le **chromosome** (XX ou XY) ;
* la **gonade** (ovaires ou testicules, grâce au gène `Sry`) ;
* l'**hormone** (rien, testostérone, œstradiol, ajoutée à la main).

On obtient 4 génotypes (XX, XXSry, XY-, XY-Sry) × 3 traitements, avec 4 à 5 souris par case. C'est le **seul** jeu de données qui permet de répondre à la question centrale, et il ne contient que **deux tissus** (foie et tissu adipeux).

---

## 4. Le haut de la page et la barre de gauche

### La barre de langue (en haut à droite)

Deux boutons : **English** et **Français**. L'anglais est la langue par défaut. Le choix s'applique à tout le site. On peut aussi ouvrir directement le site en français avec `?lang=fr` à la fin de l'adresse.

### Les 10 onglets (sous la barre de langue)

Ils restent **fixes** en haut quand vous défilez. Sur un petit écran, faites défiler la barre d'onglets horizontalement.

### La barre de gauche

* **Gène** : le menu déroulant. **Tout le site dépend de ce choix.** Vous pouvez taper quelques lettres pour chercher. Les noms de gènes sont des symboles officiels humains, en majuscules (`XIST`, pas `xist`). Environ 29 600 gènes sont proposés ; tous n'ont pas de données dans tous les onglets (voir « Couverture des données » plus bas).
* **Exemples** : des gènes bien documentés pour tester : `XIST`, `KDM6A`, `KDM5C`, `DDX3X`, `ESR1`, `AR`, `PGR`, `GREB1`, `PLVAP`.
* **Facteur dominant (FCG souris)** : n'apparaît que si le gène existe dans le modèle de souris. Un mot par tissu qui résume **ce qui explique le mieux** l'expression chez la souris :

| Mot | Signification |
|---|---|
| `hormone` | ce sont les **hormones** qui commandent ce gène (le cas le plus fréquent) |
| `gonad` | c'est l'**origine gonadique** (ovaires ou testicules) |
| `chrom` | c'est le **chromosome** XX / XY |
| `interaction` | hormone et chromosome **se combinent** |
| `none` | aucun effet assez net pour conclure (**c'est le cas de la majorité des gènes, c'est normal**) |

* Le bouton **« « »** (flèche en haut de la barre) replie la barre latérale ; la flèche **« » »** en haut à gauche la rouvre.

---

## 5. Les 10 onglets, un par un

> **Un conseil général.** Chaque onglet répond à une sous-question. Si un onglet est vide pour votre gène, ce n'est pas une erreur : chaque source ne couvre qu'une partie des gènes. Un message vous explique pourquoi.

---

### Onglet 1 — Vue d'ensemble

**À quoi il sert :** la réponse en un coup d'œil pour le gène choisi.

#### Les quatre grandes cartes en haut

| Carte | Ce qu'elle dit | Comment l'interpréter |
|---|---|---|
| **Tissus GTEx biaisés par le sexe** | Dans combien des **5 tissus** cardiovasculaires GTEx le gène diffère significativement entre femmes et hommes. Ex. `5 / 5`. | `5/5` = différence très robuste. `0/5` = pas de différence détectée. |
| **Chromosome** | Sur quel chromosome se trouve le gène : **X**, **Y** ou **autosome** (les 22 autres paires, présentes chez tout le monde). | Un gène du X ou du Y peut être influencé directement par les chromosomes sexuels. Un autosome ne peut l'être que par les hormones ou des régulateurs. |
| **Contrastes hormonaux significatifs** | Combien de fois ce gène a **réagi** à un traitement hormonal (ou à une surexpression), parmi 13 comparaisons. | `0` = pas de réponse détectée. Un nombre élevé = gène sensible aux hormones. |
| **P(biais sexuel) — GAT** | La **prédiction de l'intelligence artificielle** (entre 0 et 1) que ce gène est biaisé par le sexe, d'après ses autres caractéristiques. | `0,80` = le modèle parie fortement sur un biais. C'est une **aide à l'hypothèse**, pas une mesure. Voir l'onglet 8. |

#### « Synthèse pour ce gène (données humaines) »

Des phrases générées automatiquement à partir des tableaux humains. Elles existent pour **la plupart des gènes** (contrairement au modèle de souris) :

* **Sexe** : dans combien de tissus GTEx il y a un biais, dans quel sens (« plus exprimé chez les femmes » = log2FC positif femmes − hommes) et son ampleur moyenne.
* **Hormones** : combien de contrastes hormonaux répondent ; le plus fort.
* **Chromosomes (hiPSC)** : combien de comparaisons de caryotype sont significatives.
* **Localisation** : si le gène est sur le X ou le Y, « une composante chromosomique est plausible » ; s'il est sur un autosome, un biais passerait plutôt par les hormones ou des régulateurs du X/Y.

**Sens biologique :** un gène du X qui échappe à l'inactivation (comme `KDM6A`) est plus exprimé chez les femmes **à cause de son dosage chromosomique**, pas de leurs hormones : la synthèse le suggère (biais 5/5, aucune réponse hormonale, localisation X).

#### « Couverture des données » (encadré à ouvrir)

Un tableau de 8 lignes (une par source) : ✅ = ce gène a des données dans cet onglet, — = non, avec **la raison**. Exemples de raisons : « gène trop peu exprimé pour être testé », « pas d'orthologue souris 1:1 », « aucun lien répertorié dans le réseau ».

**À retenir :** une ligne vide n'est pas une erreur, c'est une limite des données.

#### « Décomposition de la variance (souris FCG) » (le graphique principal)

Une **barre empilée par tissu** (foie, tissu adipeux inguinal) qui coupe la variabilité d'expression du gène en parts :

| Couleur | Ce que cette part représente |
|---|---|
| **chromosome** | la part expliquée par XX vs XY |
| **hormone** | la part expliquée par le traitement (rien / testostérone / œstradiol) |
| **gonade** | la part expliquée par l'origine ovaires / testicules |
| **interaction** | la part expliquée par la **combinaison** hormone × chromosome |
| **résiduel** | tout le reste : variations individuelles, bruit |

Les parts s'additionnent à 100 %. **Lecture :** plus un segment est grand, plus ce facteur explique les variations du gène. Un résiduel très grand signifie que le gène varie surtout pour d'autres raisons (individu, bruit).

> **Si ce graphique n'apparaît pas :** un message jaune explique que le gène n'a pas d'orthologue souris 1:1 exprimé dans les deux tissus. Seuls **4 027 gènes** (sur 9 917 mesurés chez la souris) sont couverts. Essayez `ESR1`, `AR` ou `DDX3X` pour un exemple complet.

**Exemple à essayer :** `XIST`. Vous verrez `5 / 5`, chromosome X : c'est le gène qui éteint un des deux X chez les femmes, donc il est massivement plus actif chez elles. C'est le meilleur test pour vérifier que tout fonctionne.

---

### Onglet 2 — Intégration & maladie

**À quoi il sert :** rassembler **sur une seule page** ce que les autres onglets montrent séparément : sexe, hormones, chromosomes et **maladie**. C'est l'onglet de la **synthèse biologique**.

#### Partie 1 : « Votre gène : les axes côte à côte »

Quatre petites cartes, une par axe, avec un symbole :

| Symbole | Signification |
|---|---|
| 🟢 | effet **significatif** (avec le nombre de contrastes significatifs, et le plus fort) |
| ➖ | le gène a été **testé** mais **ne bouge pas** (c'est une information, pas un oubli) |
| ⚪ | gène **non mesuré** dans cet axe |

Les axes :

* **Sexe (F − H)** : différence femmes − hommes dans les données humaines.
* **Hormones** : réponse à l'œstradiol ou aux androgènes.
* **Chromosomes (hiPSC)** : différence entre caryotypes XX, XY, XXY.
* **Maladie (athérosclérose)** : le gène change-t-il dans la plaque par rapport au tissu sain ?

Deux lignes en dessous :

* **Sexe × maladie** : la **réponse à la plaque diffère-t-elle** entre femmes et hommes ? (c'est la vraie question « maladie et sexe »).
* **Gènes de maladie (surexpression)** : le gène est-il dérégulé quand on surexprime `PLVAP` ou `FAM110D` ?

#### Le graphique « tous les effets humains mesurés »

Un graphique en **points avec barres d'erreur** (« forest plot ») :

* **une ligne = une comparaison** (par exemple « GTEx aorte · femmes vs hommes ») ;
* le **point** = la taille de l'effet (log2FC) ; la **barre** = l'intervalle de confiance à 95 % ;
* la **ligne verticale pointillée** = l'absence d'effet (0) ;
* **couleur** = l'axe (sexe, hormone, chromosome, maladie…) ;
* **losange plein** = significatif ; **cercle vide** = non significatif.

**Comment lire :** si la barre **traverse la ligne du 0**, la différence n'est pas démontrée. Si plusieurs lignes d'un même axe vont dans le même sens, le résultat est **cohérent**.

**Sens des signes :** sexe → positif = plus exprimé chez les **femmes** ; hormone → positif = le gène **monte** après le traitement ; chromosomes → lu dans le sens du nom (« XY vs XX » positif = plus haut chez XY) ; maladie → positif = plus haut **dans la plaque**.

#### Message « Convergence » / « Divergence »

S'il y a un biais de sexe significatif **et** une réponse significative à l'œstradiol, la plateforme compare les **sens** : *convergence* = l'œstradiol pousse le gène dans le même sens que la différence femmes − hommes (hypothèse : le biais pourrait être hormonal) ; *divergence* = sens opposé.

#### Partie 2 : « L'ensemble des gènes : ces axes se recoupent-ils ? »

**Premier tableau : combien de gènes par axe**

| Axe | Gènes significatifs | Gènes testés |
|---|---|---|
| Biaisé par le sexe (≥ 2 tissus GTEx) | 187 | 17 660 |
| Répond à l'œstradiol | 27 | 15 940 |
| Répond aux androgènes | 1 | 13 150 |
| Diffère selon le caryotype (hiPSC) | 15 | 13 893 |
| Change dans la plaque (vs tissu intact) | 3 782 | 13 880 |
| Réponse à la plaque différente F/H | 0 | 13 880 |

**Deuxième tableau : les recoupements.** Question : *les gènes de deux listes sont-ils les mêmes plus souvent que par hasard ?*

| Colonne | Signification |
|---|---|
| **en commun** | nombre de gènes présents dans les deux listes |
| **attendu au hasard** | combien il y en aurait si les deux listes étaient indépendantes |
| **odds ratio** | « combien de fois plus » (1 = hasard ; ≫ 1 = recoupement fort) |
| **p (Fisher)** | fiabilité du recoupement (plus petit = plus fiable) |
| **lecture** | verdict en mots : *recoupement net*, *indice faible* ou *pas de lien démontré* |

**Résultats obtenus et leur sens biologique :**

* **Sexe × caryotype : recoupement net** (13 gènes en commun contre 0,1 attendu). Biologiquement : ce sont des **gènes du chromosome X qui échappent à l'inactivation** (et des gènes du Y). Leur différence entre sexes vient du **dosage chromosomique**, pas des hormones. C'est la partie « chromosome » de la réponse.
* **Sexe × œstradiol / androgènes : aucun lien démontré.** Attention : les expériences hormonales sont faites **in vitro**, sur d'autres types de cellules (sein, cellules neurales, progéniteurs), et peu de gènes y sont significatifs. Cela **ne prouve pas** qu'il n'y a pas d'effet hormonal in vivo.
* **Œstradiol × plaque : indice faible** (13 gènes pour 6,8 attendus, p = 0,011, non corrigé pour 8 tests). À présenter comme une **piste**, pas un résultat.
* **Sexe × plaque et réponse à la plaque différente F/H : aucun lien démontré.** Le jeu de données n'a que **6 femmes et 26 hommes** : la puissance est faible. *L'absence de preuve n'est pas la preuve de l'absence.*

#### Partie 3 : « Gènes convergents »

Un tableau des gènes qui touchent **au moins 2 axes à la fois** (sexe, hormone, chromosome, maladie), avec des ✅. Peu de gènes en touchent 3 ou plus. **Ce sont des pistes à discuter**, à vérifier ensuite en laboratoire.

#### « Quelles données renseignent la maladie ? » (encadré)

Résume les jeux de données de maladie : plaque carotidienne (GSE43292), surexpression de `PLVAP`/`FAM110D` (GSE287081), œstradiol sur cellules de la paroi artérielle (GSE171709), cellules musculaires lisses aortiques (GSE193817).

---

### Onglet 3 — Sexe (humain)

**À quoi il sert :** vérifier **dans des données humaines** si le gène diffère entre femmes et hommes, et à quel point.

#### Graphique du haut : « log2FC femmes − hommes (IC 95 %) »

* **une ligne = un jeu de données et une comparaison** (5 tissus GTEx, cœurs sains GSE212695, cellules musculaires lisses GSE193817, plaque GSE43292) ;
* **point à droite du 0** = plus exprimé chez les **femmes** ; **à gauche** = plus chez les **hommes** ;
* la **barre** est l'incertitude ; **couleur** = significatif ou non.

> Les deux lignes « plaque » (GSE43292) ne sont pas des comparaisons de sexe pures : « plaque vs intact » compare la maladie au tissu sain ; « plaque_effect_female_minus_male » demande si cette réponse diffère selon le sexe.

**Sens biologique :** si le point est **loin du 0 dans les 5 tissus GTEx et dans le même sens**, le biais de sexe est robuste et propre au système cardiovasculaire. S'il apparaît dans un seul tissu, il peut être spécifique de ce tissu.

#### Menu « Distribution dans » + boîtes à moustaches

Choisissez un jeu de données : le graphique montre les **vraies mesures**, échantillon par échantillon (« log2 expression »), séparées par sexe et colorées par condition. Une boîte = 50 % des valeurs centrales, le trait = la médiane, chaque point = un individu.

**Comment lire :** deux boîtes **bien séparées** = vraie différence. Des boîtes qui se chevauchent beaucoup mais une barre d'erreur « significative » = différence petite mais constante, vue grâce à un grand nombre d'échantillons.

#### Tableau du bas

Colonnes : `dataset`, `contrast`, `logFC` (taille de l'effet), `t` (force statistique), `padj` (fiabilité), `significant` (vrai/faux).

**Limite à savoir :** pour **4 des 9 jeux de données**, le sexe n'était pas noté : il a été **déduit** à partir de l'expression de `XIST` (femme) et de gènes du chromosome Y (homme). La méthode est validée à 100 % là où la vérité existe, mais reste moins fiable pour GSE43292.

---

### Onglet 4 — Hormones

**À quoi il sert :** voir si le gène **réagit aux traitements hormonaux** et quels récepteurs hormonaux existent dans chaque jeu de données.

#### Graphique en barres horizontales : « réponse aux hormones / surexpressions »

* une barre = **une expérience** : `jeu de données · type cellulaire · comparaison` ;
* **barre vers la droite** = le gène **monte** après traitement ; **vers la gauche** = il **baisse** ;
* **couleur** = significatif ou non.

Les noms des comparaisons se lisent ainsi :

| Nom | Signification |
|---|---|
| `E2_6h_vs_control`, `E2_24h_vs_control` | œstradiol 6 h / 24 h contre témoin (organoïdes de sein) |
| `E2_30h_vs_0h` | œstradiol pendant 30 h contre le départ (cellules endothéliales et musculaires lisses) |
| `DHT_10nM`, `DHT_100nM`, `R1881_1nM`, `Testo_10nM`, `Testo_100nM` `_vs_DMSO` | androgènes à différentes doses contre solvant seul (cellules souches neurales) |
| `oePLVAP_vs_CTL`, `oeFAM110D_vs_CTL` | **surexpression** d'un gène de maladie contre témoin (cellules endothéliales aortiques) : ce n'est **pas** une hormone, mais l'effet d'un facteur de maladie |

**Sens biologique :** un gène qui **monte avec l'œstradiol dans plusieurs expériences** est probablement une cible des œstrogènes (par exemple `GREB1`, un gène classique de réponse à l'œstradiol). Un gène qui ne bouge dans aucune expérience n'est **pas** sensible à l'hormone dans ces cellules-là.

> **Limite :** l'effet de l'œstradiol dans GSE171709 est confondu avec 30 heures de culture supplémentaires. Les expériences sont faites en **laboratoire sur des cellules**, pas chez des personnes.

#### « Récepteurs hormonaux par dataset » (carte de chaleur)

Un tableau coloré : **lignes** = gènes de la machinerie hormonale ; **colonnes** = jeux de données ; **couleur** = niveau d'expression moyen (log2). Plus la couleur est **claire/jaune**, plus c'est exprimé.

| Gène | Rôle |
|---|---|
| `ESR1`, `ESR2`, `GPER1` | récepteurs des œstrogènes |
| `AR` | récepteur des androgènes |
| `PGR` | récepteur de la progestérone |
| `SRD5A1`, `SRD5A2` | enzymes qui transforment la testostérone en DHT (androgène plus puissant) |
| `CYP19A1` | l'**aromatase** : transforme la testostérone en œstradiol |
| `HSD17B1` | enzyme qui produit de l'œstradiol actif |
| `NCOA1`, `NCOA3` | **co-activateurs** : protéines qui aident le récepteur à allumer les gènes |

**À quoi ça sert :** si un récepteur n'est **pas exprimé** dans un type de cellule, une hormone ne peut pas y agir : c'est un contrôle de plausibilité essentiel pour interpréter l'absence d'effet.

---

### Onglet 5 — Chromosomes

**À quoi il sert :** isoler l'effet des **chromosomes sexuels seuls**, sans hormones, grâce à des cellules souches (hiPSC) **isogéniques** (même ADN, seul le caryotype change).

#### Graphique « dans les hiPSC isogéniques (log2 CPM) »

Un point par échantillon, regroupé par **caryotype** : `X0`, `XX`, `XY`, `XXY`. L'axe vertical est l'expression du gène.

**Comment lire :**

* un gène **sans effet chromosomique** : les 4 groupes à la même hauteur ;
* un gène du **Y** (`DDX3Y`…) : présent **seulement** chez XY et XXY ;
* un gène **échappeur du X** (`KDM6A`, `XIST`) : plus haut chez XX et XXY que chez XY et X0 : il suit le **nombre de X**.

> **Attention : très peu d'échantillons** (3 XX, 3 XY, 2 XXY, 1 X0). Le X0 (n = 1) est purement descriptif.

#### Tableau « contrastes »

Trois comparaisons : `XY_vs_XX`, `XXY_vs_XX`, `XXY_vs_XY` avec `logFC`, `t`, `padj`, `significant`. Peu de gènes sont significatifs : c'est **normal**, l'effet chromosomique est limité à un petit groupe de gènes.

#### Histogramme « Dosage : log2(XX/XY) — gènes du X vs autosomes »

Deux distributions superposées (gènes du X et autosomes) de la valeur **log2(expression XX ÷ expression XY)**. La **ligne rouge** = votre gène.

**Ce que l'on observe (et le sens biologique) :**

* les deux distributions sont **centrées sur 0** (médiane −0,10 pour le X, −0,05 pour les autosomes) : cela montre que **l'inactivation du X compense le dosage**. Malgré deux X, les femmes n'ont pas le double d'expression pour la plupart des gènes du X ;
* les **gènes du Y** sont à ≈ −4,5 (absents chez XX) ;
* quelques gènes du X sont **nettement à droite** (plus exprimés chez XX) : ce sont les **échappeurs** (`XIST`, `PRRG3`, `CSF2RA`, `XG`, `ELF4`…). Le fichier en recense **50 candidats**.

**À retenir :** si la ligne rouge est loin à droite dans la distribution du X, votre gène est un échappeur : sa différence de sexe est probablement **chromosomique**.

---

### Onglet 6 — Hormone × chromosome

**À quoi il sert :** c'est **le cœur du projet** : séparer l'effet des chromosomes, des gonades et des hormones, et chercher leur **interaction**, chez la souris FCG (foie et tissu adipeux).

#### Graphique d'interaction (« lignes non parallèles = interaction »)

* **axe horizontal** : le traitement (`none` = rien, `T` = testostérone, `E2` = œstradiol) ;
* **axe vertical** : l'expression moyenne du gène (avec barres d'erreur) ;
* **couleur** : le chromosome (XX / XY) ;
* **style de ligne** (plein / pointillé) : la gonade (ovaires / testicules) ;
* **deux panneaux** : les deux tissus.

**Comment lire — la règle d'or :**

| Ce que vous voyez | Signification biologique |
|---|---|
| **Lignes parallèles** | Chaque facteur agit **séparément** : pas d'interaction. |
| Toutes les lignes **montent** de la même façon avec `T` ou `E2` | Effet **hormonal** pur. |
| Les lignes XX et XY sont **à des hauteurs différentes mais parallèles** | Effet **chromosomique** pur. |
| Les lignes **se croisent ou divergent** | **Interaction** : l'effet de l'hormone dépend du chromosome (ou inversement). |

#### Tableau « F_, p_, padj_, frac_ » (décomposition)

Une ligne par tissu. Pour chacun des 4 facteurs (`chrom`, `hormone`, `gonad`, `interaction`) :

| Colonne | Signification |
|---|---|
| `padj_...` | fiabilité statistique de ce facteur (< 0,05 = effet réel) |
| `frac_...` | **part de variance** expliquée (0 à 1) |
| `frac_residual` | part non expliquée |
| `dominant_factor` | le facteur le plus fort (`none` si aucun n'est significatif) |

#### Tableau « coefficients »

Pour ce gène : `coef` (quel effet), `logFC`, `padj`. Les coefficients se lisent par rapport à la **référence : XX, ovaires, sans hormone** :

| `coef` | Signification |
|---|---|
| `sex_chrom[XY]` | effet d'avoir **XY au lieu de XX** |
| `gonad[testes]` | effet d'avoir des **testicules au lieu d'ovaires** |
| `hormone[E2]` | effet de l'**œstradiol** |
| `hormone[T]` | effet de la **testostérone** |
| `XY:E2`, `XY:T` | **interactions** (effet de l'hormone en plus chez XY) |

**Résultats globaux de l'étude (à retenir) :**

| Tissu | Gènes dominés par… |
|---|---|
| Foie | hormone **1 951** · gonade 51 · chromosome 8 · interaction 1 |
| Tissu adipeux | hormone **1 629** · gonade 232 · chromosome 9 · interaction 6 |

**Le traitement hormonal domine largement** ; la gonade vient ensuite ; le chromosome ne concerne qu'une poignée de gènes ; **aucune interaction ne passe la correction multiple** avec 4 à 5 animaux par groupe. Cela ne prouve pas l'absence d'interaction : elle est simplement **hors de portée statistique** de cette expérience.

---

### Onglet 7 — Réseau

**À quoi il sert :** voir les **voisins directs** du gène dans un **réseau de régulation** : qui le contrôle, qui il contrôle, qui lui ressemble.

#### Ce que contient le réseau

Un graphe de **17 660 gènes** et **41 435 liens** de trois sortes :

| Couleur du trait | Type de lien | Sens biologique | Nombre |
|---|---|---|---|
| **bleu foncé** | `TF_target` | un **facteur de transcription** (TF, protéine qui contrôle d'autres gènes) régule ce gène | 28 743 |
| **rouge** | `ESR1_ChIP` | le **récepteur aux œstrogènes ESR1** se fixe sur l'ADN près de ce gène (donnée ChIP-seq) : le gène est une **cible directe probable de l'œstradiol** | 1 370 |
| **gris** | `coexpression` | les deux gènes **montent et baissent ensemble** dans le cœur (probablement dans les mêmes circuits) | 11 322 |

#### Le graphique

Votre gène est **au centre** ; ses voisins (80 au maximum) sont **placés en cercle**. La **couleur de chaque rond** indique si ce voisin est lui aussi biaisé par le sexe dans GTEx : **rouge = oui**, **bleu = non**, **blanc/pâle = information inconnue**.

**Comment lire :** un gène entouré de **nombreux ronds rouges** est probablement dans un **circuit régulateur lié au sexe**. Un lien rouge (ESR1) suggère que l'œstradiol peut agir directement sur ce gène.

Un tableau liste ensuite les liens (`src` → `dst`, `etype`).

> **Message « Aucun lien répertorié » :** ce gène n'a pas de lien connu dans les bases utilisées. Ça ne veut pas dire qu'il n'a pas de régulateurs, seulement qu'ils ne sont pas répertoriés. Essayez `ESR1`.

---

### Onglet 8 — IA explicable

**À quoi il sert :** utiliser l'intelligence artificielle pour **prédire quels gènes seront biaisés par le sexe**, comparer des modèles, et **expliquer** pourquoi.

#### La tâche donnée à l'IA (à bien comprendre)

*« À partir des réponses hormonales d'un gène, de ses effets chromosomiques, de sa place dans le réseau et de son lien avec la plaque, devine s'il est biaisé par le sexe dans le cœur et les artères. »*

* **Positifs** (biaisés dans ≥ 2 tissus GTEx) : **172 gènes** sur **6 050** étiquetés (soit **2,8 %**).
* Les gènes du chromosome Y sont **exclus** (trop faciles) et l'IA ne voit **aucune** variable issue du contraste de sexe GTEx (sinon elle triche : c'est la « fuite d'information »).

#### Graphique + tableau « Comparaison des modèles »

Quatre modèles sont comparés sur les mêmes découpages de données (plusieurs essais aléatoires, appelés « graines », les points du graphique) :

| Modèle | Idée simple |
|---|---|
| `xgb` | **XGBoost** : un ensemble d'arbres de décision, la référence solide pour les tableaux de chiffres |
| `xgb_neigh` | XGBoost + la **moyenne des voisins** du réseau (« réseau sans réseau de neurones ») |
| `gcn` | réseau de neurones sur graphe (convolution) |
| `gat` | réseau de neurones sur graphe **à attention** (le plus complexe) |

Deux notes (de 0 à 1, plus c'est haut mieux c'est) :

* **AUROC** : la capacité à **classer** un gène biaisé avant un gène non biaisé. `0,5` = hasard, `1` = parfait.
* **AUPRC** : la **précision** quand on cherche les rares gènes biaisés. **Son hasard n'est pas 0,5 mais la proportion de positifs : 0,028.**

| Modèle | AUROC | AUPRC | AUPRC ÷ hasard |
|---|---|---|---|
| `xgb_neigh` | 0,775 | 0,111 | × 3,9 |
| `gcn` | 0,757 | 0,127 | × 4,5 |
| `xgb` | 0,754 | 0,110 | × 3,9 |
| `gat` | 0,690 | 0,104 | × 3,7 |
| hasard | 0,500 | 0,028 | × 1 |

*(moyennes sur 3 graines ; la plateforme affiche aussi les écarts-types.)*

#### L'encadré « Comment lire ces performances »

Il répond à deux questions fréquentes :

* **« L'AUPRC est faible (0,10–0,13), est-ce mauvais ? »** Non : avec seulement 2,8 % de positifs, le hasard donne 0,028 ; les modèles font **environ 4 fois mieux**. De plus, le test ne contient qu'environ 26 gènes positifs, donc les scores sont bruités.
* **« Pourquoi le modèle sophistiqué (GAT) ne bat-il pas XGBoost ? »** Peu de positifs pour beaucoup de paramètres, un réseau qui apporte peu d'information (les voisins d'un gène biaisé ne le sont que dans 9,2 % des cas, contre 2,8 % en moyenne), et sur des données tabulaires les arbres boostés restent très compétitifs. Les différences entre modèles sont **du même ordre que les variations entre essais** : aucune supériorité n'est démontrée.

#### Camembert « Part de l'importance SHAP par famille de facteurs »

**SHAP** est une méthode qui mesure **combien chaque variable pèse** dans les décisions du modèle. Le camembert regroupe les variables par famille :

| Famille | Part | Sens |
|---|---|---|
| **athérosclérose** | 67 % | effets de la plaque / des gènes de maladie |
| **génomique** | 18 % | propriétés du gène (surtout son niveau d'expression moyen) |
| **hormone** | 11 % | réponses aux hormones |
| **chromosome** | 2 % | effets des caryotypes, dosage du X |
| **graphe** | 2 % | position dans le réseau |
| ESR1, FCG | ≈ 0 | liaison d'ESR1 ; décomposition souris (valeurs manquantes pour la plupart des gènes) |

> **Deux biais à connaître.** (1) Le niveau moyen d'expression pèse surtout parce qu'un gène très exprimé a **plus de puissance statistique** pour être déclaré significatif. (2) Les variables de la souris sont absentes pour la plupart des gènes, ce qui écrase mécaniquement leur poids.

#### Barres « SHAP local : pourquoi le modèle classe ce gène ainsi »

Pour **votre gène**, les 15 variables les plus influentes : **barre vers la droite = pousse vers « biaisé par le sexe »** ; **vers la gauche = pousse vers « non biaisé »**.

**À retenir :** l'IA **repère des associations**, jamais des causes. Elle sert à **hiérarchiser des hypothèses**.

---

### Onglet 9 — CVAE contrefactuel

**À quoi il sert :** répondre à des questions « **et si…** » impossibles à tester dans la vraie vie : *« si cette souris avait eu XY au lieu de XX, sans rien changer d'autre, que ferait ce gène ? »*

#### Le principe (simple)

Un **CVAE** (autoencodeur variationnel conditionnel) est un modèle d'IA entraîné sur les souris FCG. Il apprend à « résumer » une souris en quelques nombres (son **identité biologique**), puis à **reconstruire** son expression **en connaissant ses conditions** (XX/XY, ovaires/testicules, hormone). Pour faire un **contrefactuel** : on garde le même résumé (la même souris) et on **change une condition** avant de reconstruire. La **différence** estime l'effet de cette condition, gène par gène.

#### Graphique en barres : « effet contrefactuel estimé par le CVAE (log2) »

Pour votre gène, une barre par **changement imaginaire** et par tissu :

| Effet | Question posée |
|---|---|
| `chrom_XX_to_XY` | et si la souris était XY au lieu de XX ? |
| `gonad_ov_to_testes` | et si elle avait des testicules au lieu d'ovaires ? |
| `hormone_none_to_E2` | et si on lui donnait de l'œstradiol ? |
| `hormone_none_to_T` | et si on lui donnait de la testostérone ? |

La valeur `delta_log2` : **positive** = le gène **monterait**, **négative** = il **baisserait**.

#### Menu « Top gènes pour l'effet » + tableau

Choisissez un effet : le tableau liste les **30 gènes les plus bousculés** (en valeur absolue) par ce changement.

#### Encadré « Comment les prédictions ont-elles été validées ? »

Un contrefactuel n'est **jamais observable** (on ne peut pas avoir la même souris XX et XY), donc la validation est **indirecte**, en trois contrôles :

1. **Accord avec un modèle statistique classique** (modèle linéaire fait sur les mêmes souris) : tableau avec corrélation de Pearson `r`, de Spearman, **concordance de signe**, recoupement des 100 gènes les plus touchés et **pente**.
2. **Contrôles positifs biologiques** pour XX → XY : le gène du chromosome Y `DDX3Y` doit **monter** (+1,7 à +1,9 en log2) et `XIST` doit **baisser** (−0,6 à −0,8) : c'est le cas dans les deux tissus ✅.
3. **Désentrelacement** : l'espace latent (graphique du bas) ne doit pas séparer les conditions.

| Effet | Corrélation `r` avec le modèle classique (foie / tissu adipeux) |
|---|---|
| ovaires → testicules | 0,96 / 0,97 |
| rien → œstradiol | 0,83 / 0,87 |
| rien → testostérone | 0,91 / 0,56 |
| XX → XY | 0,64 / 0,68 |

**Limites à citer :** l'accord prouve une **cohérence interne** (mêmes données), pas une validation externe. L'effet chromosomique est le moins bien reproduit (il est minuscule dans ces données). La **pente < 1** signifie que le modèle **sous-estime l'amplitude** : fiez-vous aux **signes et classements**, pas aux valeurs absolues.

#### Nuage de points « Espace latent »

Chaque point est une souris résumée en deux nombres (`z0`, `z1`) ; couleur = hormone, forme = chromosome. **C'est un contrôle de qualité : les couleurs et formes doivent être MÉLANGÉES.** Si elles se séparaient en groupes nets, le résumé contiendrait l'information de condition et les contrefactuels ne seraient pas fiables.

---

### Onglet 10 — Enrichissements

**À quoi il sert :** un gène seul dit peu de chose. Cet onglet regroupe les gènes par **fonction biologique** : à quoi servent les gènes qui changent ensemble ?

#### Menu « Liste de gènes »

Chaque liste est un groupe de gènes **qui montent (`up`)** ou **qui baissent (`down`)** dans une comparaison. Le nom se lit de gauche à droite :

`de_hormone | GSE115112 | breast_organoid | E2_6h_vs_control | up`

= *les gènes qui **augmentent** après 6 h d'œstradiol dans les organoïdes de sein.*

#### Graphique en barres horizontales

* chaque barre = une **voie biologique** (un ensemble de gènes qui travaillent ensemble, ex. « Estrogen Response Early ») ;
* **longueur de la barre** = `−log10(padj)` : **plus la barre est longue, plus l'enrichissement est fiable**. Le seuil de fiabilité `padj = 0,05` correspond à une valeur d'environ **1,3** ;
* **couleur** = la base de données d'origine :

| Base | Contenu |
|---|---|
| **MSigDB Hallmark** | 50 grands « thèmes » biologiques bien définis |
| **KEGG** | voies métaboliques et de signalisation |
| **GO Biological Process** | processus biologiques (très détaillé) |
| **Reactome** | voies moléculaires curées |

**Sens biologique et contrôle de qualité :** les enrichissements servent de **contrôles positifs**. Par exemple : après œstradiol, on retrouve bien « **Estrogen Response Early/Late** » ; chez les gènes plus exprimés chez les XY, on retrouve les **déméthylases d'histones** (`KDM5C`, `KDM5D`, `KDM6A`, `UTY`), qui sont des gènes du X/Y. Si la plateforme retrouve ce que la biologie connaît déjà, c'est un signe que la chaîne d'analyse est **correcte**.

#### Tableau « Voies contenant le gène »

Toutes les voies (de toutes les listes) qui **contiennent votre gène**, avec leur `Adjusted P-value`. Vide pour la plupart des gènes : c'est normal (seuls ~1 700 gènes appartiennent à une voie enrichie).

---

## 6. Trois parcours guidés

### Parcours A — « Un gène classique du chromosome X : XIST »

1. **Vue d'ensemble** : `5 / 5` tissus biaisés, chromosome X.
2. **Chromosomes** : la ligne rouge est tout à droite de la distribution du X ; en hiPSC, `XIST` est présent chez XX et XXY, absent de XY.
3. **Sexe (humain)** : points très à droite du 0 (plus chez les femmes).
4. **Conclusion à expliquer :** `XIST` est l'interrupteur de l'inactivation du X ; sa différence de sexe est **purement chromosomique**.

### Parcours B — « Un gène plutôt hormonal : ESR1 ou GREB1 »

1. **Hormones** : les barres montent après œstradiol dans plusieurs expériences.
2. **Hormone × chromosome** : lignes qui montent avec `E2` ; le facteur dominant est `hormone`.
3. **Réseau** : liens rouges (ESR1 ChIP) : cible directe probable.
4. **Enrichissements** : voies de réponse à l'œstrogène.
5. **Conclusion :** gène **hormono-dépendant**.

### Parcours C — « Un gène lié à la maladie : PLVAP »

1. **Intégration & maladie** : regardez la carte *Maladie* et *Gènes de maladie (surexpression)*.
2. **Sexe (humain)** : ses lignes « plaque » montrent si le gène change dans la plaque.
3. **IA explicable** : la famille *athérosclérose* pèse 67 % de l'importance.
4. **Conclusion prudente :** le gène est lié à la plaque ; une différence **F/H** de cette réponse n'est pas démontrée (6 femmes seulement).

---

## 7. Les résultats principaux de l'étude

1. **Différences de sexe dans le cœur et les artères** : de 72 (coronaire) à 461 (aorte) gènes biaisés par le sexe selon le tissu, avec une **forte sur-représentation des chromosomes X et Y**.
2. **Compensation du dosage du X** : chez les cellules XX, l'inactivation du X compense le double de gènes ; seuls les **gènes échappeurs** (`XIST`, `KDM6A`, `PRRG3`, `CSF2RA`…) s'écartent.
3. **Souris FCG** : **l'hormone domine** (≈ 1 700–2 000 gènes par tissu), la gonade suit (180–324 gènes), le **chromosome** ne concerne que 6 à 9 gènes, et **aucune interaction** hormone × chromosome ne survit à la correction multiple.
4. **Sexe ↔ chromosomes** se recoupent fortement (gènes du X) ; **sexe ↔ hormones** non, dans les données disponibles.
5. **Maladie** : la plaque modifie des milliers de gènes, mais pas spécifiquement ceux biaisés par le sexe ; aucune réponse à la plaque différente entre sexes n'est démontrée (6 femmes, 26 hommes).
6. **IA** : tous les modèles font ≈ 4 fois mieux que le hasard ; le modèle le plus simple suffit ; l'athérosclérose est la famille la plus informative.
7. **Contrefactuels** : le CVAE retrouve les effets du modèle linéaire (r jusqu'à 0,97) et les contrôles biologiques (`DDX3Y` monte, `XIST` baisse).

---

## 8. Ce que la plateforme ne permet PAS de conclure

* **Aucune causalité** : tout est association. L'IA et le CVAE sont des outils pour **formuler des hypothèses**.
* **Humain : hormones et chromosomes sont confondus** (XX va avec un environnement hormonal féminin). Seul le modèle de souris les sépare, et seulement dans **2 tissus** (pas le cœur).
* **Les expériences hormonales sont en laboratoire** (cellules cultivées), pas chez des patients.
* **Petits effectifs** : 3 XX / 3 XY en hiPSC ; 6 femmes en plaque ; 4–5 souris par groupe. Une absence de résultat peut venir du **manque de puissance**.
* **Le sexe de 4 jeux de données sur 9 est déduit** (XIST, gènes du Y), non noté.
* **Les contrefactuels sont des extrapolations de modèle**, validées seulement par cohérence interne.
* **Correspondance souris ↔ humain** : majoritairement par orthologues stricts 1:1 ; un repli par le nom du gène a ajouté quelques gènes (moins rigoureux).
* **Tests multiples** : plusieurs croisements sont faits ; un « indice faible » (p entre 0,001 et 0,05) n'est pas un résultat.

---

## 9. Questions fréquentes

**Un onglet est vide pour mon gène. Est-ce un bug ?**
Non. Chaque source ne couvre qu'une partie des gènes. Ouvrez « Couverture des données » dans la Vue d'ensemble : une raison est indiquée pour chaque source.

**Pourquoi la décomposition hormone / chromosome n'existe que pour quelques gènes ?**
Parce qu'elle vient d'un modèle **de souris**, mesuré dans **deux tissus**, et qu'il faut un orthologue humain 1:1 exprimé. Environ 4 000 gènes sont couverts.

**Qu'est-ce qu'un résultat « significatif » ?**
`padj < 0,05` **et** différence d'au moins 19 % (log2FC ≥ 0,25 en valeur absolue).

**Que veut dire « ➖ » dans l'onglet Intégration ?**
Le gène a été testé et ne montre pas d'effet. C'est une information utile.

**Pourquoi l'AUPRC est si faible ?**
Parce que la référence (le hasard) n'est pas 0,5 mais 0,028 ; les modèles font environ 4 fois mieux.

**Les résultats prouvent-ils que les hormones causent la différence entre sexes ?**
Non : ils montrent des associations. Les hormones dominent dans la souris FCG, mais cela ne se transpose pas automatiquement à l'humain.

**Je veux changer de langue.**
Boutons *English / Français* en haut à droite.

**Le site est lent à s'ouvrir.**
Il charge des tables volumineuses ; patientez quelques secondes au premier affichage.

---

## 10. Glossaire

| Terme | Définition |
|---|---|
| **AUROC** | Note de 0,5 (hasard) à 1 (parfait) de la capacité à classer les cas positifs avant les négatifs. |
| **AUPRC** | Note de précision pour les classes rares ; le hasard vaut la proportion de positifs. |
| **Autosome** | Chromosome non sexuel (1 à 22). |
| **CVAE** | Autoencodeur variationnel conditionnel : modèle d'IA qui reconstruit l'expression selon des conditions. |
| **Contrefactuel** | Résultat hypothétique : « que se passerait-il si on changeait une seule condition ? ». |
| **ChIP-seq** | Technique qui repère où une protéine (ex. ESR1) se fixe sur l'ADN. |
| **Co-expression** | Deux gènes qui varient ensemble. |
| **Dosage génique** | Quantité de produit d'un gène ; ici, la comparaison XX vs XY. |
| **Échappeur (gène)** | Gène du X qui échappe à l'inactivation. |
| **Enrichissement** | Test qui montre qu'un groupe de gènes appartient plus souvent que par hasard à une voie biologique. |
| **FCG (Four Core Genotypes)** | Souris qui dissocient chromosome, gonade et hormone. |
| **GTEx** | Grande base humaine d'expression génique par tissu. |
| **hiPSC** | Cellules souches pluripotentes induites humaines. |
| **Interaction** | Effet combiné de deux facteurs différent de la somme de leurs effets. |
| **IC 95 %** | Intervalle de confiance à 95 %. |
| **Odds ratio** | Rapport de cotes : mesure de combien un recoupement dépasse le hasard. |
| **padj** | p-valeur corrigée pour les tests multiples (FDR de Benjamini–Hochberg). |
| **SHAP** | Méthode d'explication : contribution de chaque variable à une prédiction. |
| **TF (facteur de transcription)** | Protéine qui active ou éteint d'autres gènes. |
| **Test de Fisher** | Test statistique de recoupement entre deux listes. |
| **XIST** | Gène qui initie l'inactivation d'un chromosome X. |

---

*Ce guide décrit la plateforme telle qu'elle est déployée. Les chiffres cités proviennent des résultats actuellement chargés (dossier `results/`) et peuvent évoluer si le pipeline est relancé. Aucun résultat ne doit être présenté sans ses limites (section 8).*

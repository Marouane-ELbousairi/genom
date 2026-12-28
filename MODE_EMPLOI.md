> **Ce document est remplacé par [`GUIDE_UTILISATEUR.md`](GUIDE_UTILISATEUR.md)** (plus complet : 10 onglets, tous les tableaux et graphiques, sens biologique, glossaire).

# Mode d'emploi du site — de A à Z

Ce document explique **comment se servir du site**, sans aucune connaissance en informatique
ni en biologie. Chaque partie est décrite dans l'ordre où elle apparaît à l'écran :
ce que vous voyez, comment le lire, et un exemple concret.

---

## 1. Ouvrir le site

Ouvrez l'application Terminal et tapez ces deux lignes :

```bash
cd ~/Desktop/genom
make app
```

Votre navigateur s'ouvre tout seul sur **http://localhost:8501**.
Si ce n'est pas le cas, ouvrez cette adresse à la main.

Pour **fermer** le site : revenez dans le Terminal et appuyez sur `Ctrl` + `C`.

> Le site fonctionne sur votre ordinateur uniquement. Rien n'est envoyé sur Internet,
> et personne d'autre ne peut y accéder.

---

## 2. Comprendre 4 mots, une fois pour toutes

Tout le site repose sur ces quatre notions. Prenez deux minutes, le reste coulera de source.

| Mot | Traduction simple | Exemple |
|---|---|---|
| **Gène** | Une « fiche recette » de l'organisme. Le site en connaît ~20 000. | `XIST`, `ESR1` |
| **Expression** | À quel point la recette est utilisée dans un tissu. | Fort dans le cœur, faible dans la peau |
| **logFC** | De combien l'expression change entre deux groupes. | `+1` = **2 fois plus** ; `+2` = 4 fois ; `−1` = 2 fois moins ; `0` = pas de changement |
| **padj** | Le risque de se tromper en annonçant une différence. | `0,001` = très fiable ; **au-dessus de 0,05 = on ne conclut rien** |

**La règle d'or du site** : une différence n'est retenue que si `padj < 0,05`
**et** si le changement dépasse `logFC` de 0,25. Le site affiche alors `significatif = vrai`.

> ⚠️ Deux pièges classiques.
> **Significatif ne veut pas dire important** : avec 2 000 personnes, une différence minuscule
> devient significative. **Non significatif ne veut pas dire « pas de différence »** : cela veut
> dire qu'on n'a pas assez de données pour trancher.

---

## 3. La colonne de gauche (barre latérale)

Elle est visible depuis tous les onglets et pilote **tout le site**.

**🧬 Explorateur de gènes**

1. **Le menu « Gène »** — c'est le cœur du site. Cliquez dessus, **tapez les premières lettres**
   d'un nom de gène, puis choisissez-le dans la liste. Tous les onglets se mettent à jour
   instantanément pour ce gène.
2. **Les exemples proposés** sous le menu (`XIST, KDM6A, KDM5C, DDX3X, ESR1, AR, PGR, GREB1, PLVAP`) :
   ce sont de bons gènes pour découvrir le site. Commencez par **XIST**.
3. **« Facteur dominant (FCG souris) »** — un mot par tissu, qui résume ce qui explique le mieux
   l'expression de ce gène chez la souris :
   * `hormone` → ce sont les hormones qui commandent ;
   * `chrom` → c'est le fait d'avoir XX ou XY ;
   * `gonad` → ce sont les ovaires ou les testicules ;
   * `interaction` → hormones et chromosomes se combinent ;
   * `none` → aucun effet assez net pour conclure (**le cas le plus fréquent, c'est normal**).

> Le nom des gènes s'écrit **en majuscules** (XIST, pas xist). Si un gène n'apparaît pas dans la
> liste, c'est qu'il n'a été mesuré dans aucun des jeux de données.

---

## 4. Les 10 onglets, un par un

En haut de la page, dix onglets. À droite, le bouton **Français / English** change la langue de tout le site. Cliquez pour passer de l'un à l'autre.

### Onglet 1 — « Vue d'ensemble » : la réponse en un coup d'œil

**Quatre chiffres en haut :**

| Encadré | Ce qu'il signifie |
|---|---|
| Tissus GTEx biaisés par le sexe | Dans combien des 5 tissus (cœur, aorte, coronaire…) ce gène diffère entre hommes et femmes. `5 / 5` = dans tous |
| Chromosome | `X`, `Y` ou `autosome` (= un chromosome présent chez tout le monde) |
| Contrastes hormonaux significatifs | Combien de fois ce gène a réagi à un traitement hormonal |
| P(biais sexuel) — GAT | La prédiction de l'intelligence artificielle, entre 0 et 1. `0,80` = le modèle parie fortement sur une différence hommes/femmes |

**La barre colorée en dessous** se lit comme un camembert mis à plat. Elle répond à la question
centrale du projet : pour ce gène, qu'est-ce qui explique son expression ?
Chaque couleur est une cause, et plus sa part est large, plus elle compte.
`residual` = la part qu'on n'explique pas (souvent la plus grande, c'est attendu).

> **Exemple à essayer.** Choisissez `XIST`. Vous verrez `5 / 5` tissus et chromosome `X` :
> c'est le gène qui éteint le deuxième chromosome X chez les femmes, donc il est
> massivement plus actif chez elles. C'est le meilleur test pour vérifier que le site marche.

### Onglet 2 — « Intégration & maladie » : hormones, chromosomes et maladie côte à côte

C'est l'onglet qui met **ensemble** ce que les autres montrent séparément.

**1. Votre gène.** Quatre cartes : *Sexe*, *Hormones*, *Chromosomes*, *Maladie*. 🟢 = effet significatif,
➖ = testé, rien de significatif (c'est une information), ⚪ = gène non mesuré. Dessous, un graphique place
**tous** les effets humains mesurés sur le même axe (log2FC avec intervalle de confiance).

**2. Tous les gènes.** Un tableau dit si les listes de gènes se recoupent plus que le hasard (colonne « attendu au hasard »).
Résultat : fort recoupement *sexe × caryotype* (gènes du X), aucun lien démontré *sexe × hormone* ni *sexe × plaque*.

**3. Gènes convergents.** Les gènes qui touchent plusieurs axes à la fois : des pistes, pas des preuves.

> **À ne pas sur-interpréter.** Ce sont des associations. Les expériences hormonales sont faites *in vitro* ; le jeu de données
> « plaque » compte 6 femmes et 26 hommes, donc trop peu pour détecter une réponse différente selon le sexe.
> « Pas de lien démontré » ne veut pas dire « pas de lien ».

### Onglet 3 — « Sexe (humain) » : hommes contre femmes

**Le graphique du haut** : un point par jeu de données.
* Le point **à droite du trait vertical** = le gène est plus actif **chez les femmes** ;
* **à gauche** = plus actif **chez les hommes** ;
* **sur le trait** = pas de différence.
* La barre horizontale autour du point est la marge d'erreur : **si elle touche le trait,
  la différence n'est pas fiable**.
* La couleur indique si le résultat est retenu (`significant` vrai ou faux).

**Le menu « Distribution dans »** : choisissez un jeu de données pour voir les **vraies mesures**,
pas le résumé. Chaque point est une personne. Deux boîtes côte à côte : femmes et hommes.
Des boîtes qui ne se chevauchent pas = une différence nette.

**Le tableau du bas** reprend tout en chiffres, prêt à être recopié dans un rapport.

> **Exemples réels de vos résultats :** `XIST` logFC = **+9,8** (les femmes en ont ~900 fois plus) ;
> `RPS4Y1` logFC = **−9,1** (gène du chromosome Y, donc masculin) ;
> `KDM6A` logFC = **+0,66** seulement, mais `padj` = 0,0000…1 : une petite différence,
> mesurée de façon extrêmement fiable. Les trois cas de figure en trois gènes.

### Onglet 4 — « Hormones » : réaction aux traitements

**Les barres horizontales** : une par expérience. Chaque barre dit si le gène augmente
(barre vers la droite) ou diminue (vers la gauche) **après un traitement hormonal**
(œstradiol, testostérone, DHT) ou après avoir forcé un autre gène.

**La carte de chaleur en bas** (« Récepteurs hormonaux par dataset ») : les récepteurs sont les
« antennes » par lesquelles l'hormone agit. **Clair = l'antenne est présente ; foncé = absente.**
C'est souvent l'explication quand un tissu ne réagit pas : *sans antenne, pas de signal.*

> **Exemple réel :** dans les organoïdes de sein traités à l'œstradiol, `MYH15` monte de
> logFC +2,2 (≈ 4,5 fois plus). À l'inverse, les cellules vasculaires de l'étude GSE171709
> ne montrent **aucune** réaction : regardez la carte des récepteurs, vous comprendrez pourquoi.

### Onglet 5 — « Chromosomes » : l'effet XX / XY / XXY / X0

**Le graphique du haut** : des cellules souches **identiques sauf leurs chromosomes sexuels**.
Quatre colonnes : `X0` (un seul X), `XX`, `XY`, `XXY`. Les points montent-ils avec le nombre de X ?
Alors le gène est sensible au **dosage**.

**Le tableau** donne les comparaisons chiffrées (XY contre XX, etc.).

**Le graphique du bas** compare tous les gènes du chromosome X à tous les autres. Le **trait rouge**
indique où se situe votre gène. S'il est **très à droite**, votre gène « échappe » à l'extinction
du deuxième X — un petit groupe de gènes très étudiés.

> À savoir : la plupart des gènes du X ne montrent **aucune** différence XX/XY. C'est normal et
> c'est même un résultat : l'organisme compense automatiquement le deuxième chromosome X.

### Onglet 6 — « Hormone × chromosome » : le cœur du projet

C'est l'onglet qui répond à la question : *les hormones et les chromosomes agissent-ils
séparément, ou se combinent-ils ?*

**Comment lire le graphique :** en bas, les trois traitements (`none`, `T`, `E2`).
Deux lignes de couleur : `XX` et `XY`.

* **Lignes parallèles** → les deux causes s'additionnent simplement, **sans interaction** ;
* **Lignes qui se croisent ou s'écartent** → **il y a interaction** : l'hormone n'a pas le même
  effet selon les chromosomes. C'est le résultat le plus intéressant à repérer.

**Les tableaux en dessous** chiffrent chaque effet. Regardez la colonne `padj_interaction` :
**en dessous de 0,05**, l'interaction est confirmée.

> **Résultat obtenu sur vos données, à connaître :** les lignes sont presque toujours parallèles,
> et **aucune interaction n'est confirmée**. Le gène le mieux classé (`Anks3`, 22 % de variance
> attribuée à l'interaction) a un `padj_interaction` de 1,0 : c'est une **piste à explorer**,
> pas une découverte. Avec 5 souris par groupe, le site n'a pas la puissance de trancher —
> et c'est honnête de le dire ainsi.

### Onglet 7 — « Réseau » : les gènes voisins

Votre gène est au **centre**, ses partenaires autour. Chaque trait est un lien connu :

* **bleu foncé** = un gène régulateur commande votre gène ;
* **rouge** = le récepteur des œstrogènes (ESR1) se fixe près de ce gène ;
* **gris** = les deux gènes varient ensemble, sans qu'on sache qui commande.

La **couleur des ronds** indique si ces voisins diffèrent eux aussi entre hommes et femmes
(rouge = oui). Un gène entouré de voisins rouges est probablement dans un circuit lié au sexe.

> Si l'onglet affiche « 0 voisin direct », ce gène n'a simplement aucun lien répertorié.
> Essayez un gène plus connu, comme `ESR1`.

### Onglet 8 — « IA explicable » : peut-on faire confiance au modèle ?

**Le graphique du haut** compare 4 intelligences artificielles. Deux notes, entre 0 et 1,
**plus c'est haut, mieux c'est** : `AUROC` et `AUPRC`.

**Le camembert** répond à : *sur quoi le modèle s'appuie-t-il pour décider ?* Chaque part est une
famille d'indices (hormones, chromosomes, athérosclérose…).

**Les barres du bas** sont les plus parlantes : elles expliquent **la décision pour VOTRE gène**.
Barre vers la droite = cet indice pousse le modèle à dire « différence entre les sexes » ;
vers la gauche = il l'en dissuade.

> **À savoir, et à ne pas cacher dans un rapport :** sur vos données, le modèle le plus
> sophistiqué (`gat`) est **le moins performant** (0,69 contre 0,78 pour le plus simple).
> Tous font bien mieux que le hasard, mais la complexité n'a rien apporté ici.
> Le modèle **repère des associations, jamais des causes**.

### Onglet 9 — « CVAE contrefactuel » : « et si… ? »

Cet onglet répond à des questions impossibles à poser en vrai :
**« si cette souris avait eu XY au lieu de XX, sans rien changer d'autre, que serait-il arrivé ? »**

**Les barres** montrent l'effet estimé de chaque changement imaginaire
(XX→XY, ovaires→testicules, rien→œstradiol, rien→testostérone).

**Le menu « Top gènes pour l'effet »** liste les gènes les plus bousculés par le changement choisi.

**Le nuage de points du bas** est un contrôle de qualité. Il doit être **bien mélangé** :
si les couleurs se séparent nettement en groupes, le modèle est mal entraîné.

> Fiabilité vérifiée sur vos données : ces prédictions retrouvent les calculs classiques à
> **r = 0,56 à 0,97** (1,00 = accord parfait). L'effet des gonades est le mieux reproduit (0,96–0,97),
> l'effet chromosomique le moins bien (0,64–0,68) — à mentionner si vous citez ces résultats.

### Onglet 10 — « Enrichissements » : à quoi servent ces gènes ?

Un gène seul dit peu de chose. Cet onglet regroupe les gènes par **fonction biologique**.

**Le menu « Liste de gènes »** choisit le groupe à examiner. Le nom se lit de gauche à droite :
`de_hormone | GSE115112 | breast_organoid | E2_6h_vs_control | up`
= *gènes qui **augmentent** (`up`) après 6 h d'œstradiol dans les organoïdes de sein*.

**Les barres** : plus la barre est longue, plus cette fonction est présente dans la liste.

**Le tableau du bas** répond à : *dans quelles fonctions biologiques mon gène apparaît-il ?*

> **Exemple rassurant :** sur les cellules traitées à l'œstradiol, la fonction n° 1 détectée est
> « **Estrogen Response Late** » (réponse aux œstrogènes). Le site retrouve tout seul ce qu'on
> savait déjà : c'est la preuve que les calculs sont justes.

---

## 5. Trois parcours guidés

### A. « Ce gène diffère-t-il entre hommes et femmes ? » — 1 minute
1. Tapez le nom du gène dans la barre de gauche.
2. Onglet **Vue d'ensemble** → lisez l'encadré « Tissus GTEx biaisés par le sexe ».
3. Onglet **Sexe (humain)** → le point est-il loin du trait vertical, et de quel côté ?
4. Même onglet, menu « Distribution dans » → regardez les vraies mesures.

### B. « Est-ce une histoire d'hormones ou de chromosomes ? » — 3 minutes
1. Onglet **Vue d'ensemble** → la barre colorée donne la réponse immédiate.
2. Onglet **Hormones** → le gène réagit-il à un traitement ?
3. Onglet **Chromosomes** → varie-t-il avec le nombre de X ?
4. Onglet **Hormone × chromosome** → les lignes sont-elles parallèles ?
5. Concluez en citant `padj` : *« effet hormonal confirmé (padj = 0,003), pas d'effet chromosomique »*.

### C. « Je prépare une diapositive » — 5 minutes
1. Survolez n'importe quel graphique : une **barre d'outils** apparaît en haut à droite.
2. Cliquez sur **l'icône appareil photo** 📷 pour enregistrer l'image (format PNG).
3. Dans les tableaux, survolez puis cliquez sur l'icône de **téléchargement** pour obtenir un CSV.
4. Notez toujours le `padj` à côté du chiffre : un résultat sans son `padj` n'est pas interprétable.

---

## 6. Problèmes courants

| Ce que vous voyez | Ce que ça veut dire | Quoi faire |
|---|---|---|
| Un onglet est **vide pour un gène** | Normal : chaque source ne couvre qu'une partie des gènes. Ouvrez « Couverture des données » dans la *Vue d'ensemble* | Essayez ESR1, AR, XIST |
| Un onglet est **vide pour tous les gènes** | L'étape de calcul correspondante n'a pas encore été lancée | Dans le Terminal : `make all` |
| « 0 voisin direct » | Ce gène n'a aucun lien répertorié | Essayez un gène plus étudié (`ESR1`) |
| Mon gène est **absent du menu** | Il n'a été mesuré dans aucun jeu de données | Vérifiez l'orthographe, en majuscules |
| `significant` = faux partout | Aucune différence fiable détectée | **C'est un résultat valable**, à rapporter tel quel |
| La page affiche « Connecting… » | Le site s'est arrêté dans le Terminal | Relancez `make app` |
| Le site est lent au 1er clic | Il charge les données en mémoire | Patientez 10 s, ensuite tout est rapide |

---

## 7. Les 5 phrases à retenir

1. **Tout part du menu « Gène »** à gauche ; les 10 onglets suivent.
2. **`logFC`** = l'ampleur du changement ; **`padj`** = la fiabilité. Toujours citer les deux.
3. **Positif = plutôt féminin, négatif = plutôt masculin** dans l'onglet Sexe.
4. **Lignes parallèles = pas d'interaction** dans l'onglet Hormone × chromosome.
5. **Un résultat négatif reste un résultat** : dire « non confirmé avec 5 souris par groupe »
   est plus juste, et plus solide, que de forcer une conclusion.

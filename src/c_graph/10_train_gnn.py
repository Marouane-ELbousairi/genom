"""Étape 6c — [Outil C, partie 2] GAT comparé à des baselines (XGBoost, GCN) + IA explicable (SHAP).

Tâche : prédire si un gène est biaisé par le sexe dans GTEx (cœur/artères) à partir
de ses réponses hormonales, chromosomiques, FCG, ESR1… et de sa position dans le graphe.
Modèles (mêmes découpages, 5 graines) :
  xgb        XGBoost sur les caractéristiques seules
  xgb_neigh  XGBoost + moyenne des caractéristiques des voisins (baseline "graphe sans GNN")
  gcn        Graph Convolutional Network (2 couches)
  gat        Graph Attention Network (2 couches, 4 têtes)
Explicabilité : SHAP (TreeExplainer) sur xgb, agrégé par famille de facteurs
                (hormone / chromosome / FCG / ESR1 / génomique / graphe) ; attention GAT par arête.
Sorties : results/gnn/{metrics.csv, predictions.parquet, shap_values.parquet,
                       shap_by_family.csv, gat_attention.parquet}
Usage   : python src/c_graph/10_train_gnn.py [--device mps|cpu] [--seeds 5]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as Fn
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
from torch_geometric.nn import GATConv, GCNConv
from torch_geometric.utils import to_undirected
import xgboost as xgb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import RES, log, save  # noqa: E402

OUT = RES / "gnn"
FAMILIES = {"horm_t": "hormone", "chrom_t": "chromosome", "chrom_dosage": "chromosome", "fcg": "FCG",
            "esr1": "ESR1", "genomic": "genomic", "graph": "graph", "plaque_t": "atherosclerosis",
            "athero_t": "atherosclerosis"}


class GNN(torch.nn.Module):
    def __init__(self, kind: str, d_in: int, d_h: int = 64, heads: int = 4, p: float = 0.3):
        super().__init__()
        self.kind, self.p = kind, p
        if kind == "gat":
            self.c1 = GATConv(d_in, d_h, heads=heads, dropout=p)
            self.c2 = GATConv(d_h * heads, 1, heads=1, concat=False, dropout=p)
        else:
            self.c1 = GCNConv(d_in, d_h)
            self.c2 = GCNConv(d_h, 1)

    def forward(self, x, ei, return_attention=False):
        x = Fn.dropout(x, self.p, self.training)
        x = Fn.elu(self.c1(x, ei))
        x = Fn.dropout(x, self.p, self.training)
        if return_attention and self.kind == "gat":
            out, (ei2, att) = self.c2(x, ei, return_attention_weights=True)
            return out.squeeze(-1), (ei2, att)
        return self.c2(x, ei).squeeze(-1)


def train_gnn(kind, X, ei, y, tr, va, te, device, epochs=300, patience=30):
    model = GNN(kind, X.shape[1]).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=5e-3, weight_decay=5e-4)
    pos_w = torch.tensor([(y[tr] == 0).sum() / max((y[tr] == 1).sum(), 1)], device=device)
    Xd, eid, yd = X.to(device), ei.to(device), torch.tensor(y, dtype=torch.float32, device=device)
    best, best_state, wait = -1, None, 0
    for ep in range(epochs):
        model.train()
        opt.zero_grad()
        logits = model(Xd, eid)
        loss = Fn.binary_cross_entropy_with_logits(logits[tr], yd[tr], pos_weight=pos_w)
        loss.backward()
        opt.step()
        model.eval()
        with torch.no_grad():
            pr = torch.sigmoid(model(Xd, eid)).cpu().numpy()
        ap = average_precision_score(y[va], pr[va])
        if ap > best:
            best, wait = ap, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            wait += 1
            if wait > patience:
                break
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        pr = torch.sigmoid(model(Xd, eid)).cpu().numpy()
    return model, pr


def neighbor_mean(X: np.ndarray, ei: torch.Tensor) -> np.ndarray:
    src, dst = ei.numpy()
    agg = np.zeros_like(X)
    np.add.at(agg, dst, X[src])
    deg = np.bincount(dst, minlength=len(X))[:, None]
    return agg / np.maximum(deg, 1)


def family(col: str) -> str:
    return FAMILIES.get(col.split(":")[0], "other")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="cpu", help="cpu (recommandé, PyG) ou mps (GPU Apple)")
    ap.add_argument("--seeds", type=int, default=5)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    device = torch.device(args.device if args.device != "mps" or torch.backends.mps.is_available() else "cpu")

    nodes = pd.read_parquet(RES / "graph" / "nodes.parquet")
    edges = pd.read_parquet(RES / "graph" / "edges.parquet")
    idx = pd.Series(np.arange(len(nodes)), index=nodes.gene)
    ei = torch.tensor(np.vstack([idx[edges.src].values, idx[edges.dst].values]), dtype=torch.long)
    ei = to_undirected(ei, num_nodes=len(nodes))

    feat_cols = [c for c in nodes.columns if ":" in c]
    Xraw = nodes[feat_cols].values.astype(np.float32)
    Xs = (Xraw - Xraw.mean(0)) / (Xraw.std(0) + 1e-6)
    X = torch.tensor(Xs)
    Xn = np.hstack([Xs, neighbor_mean(Xs, ei)])
    y_all = nodes.label.values
    lab = np.where(~np.isnan(y_all))[0]
    y = np.nan_to_num(y_all).astype(int)
    log(f"{len(lab):,} gènes étiquetés ({y[lab].mean():.1%} positifs), {len(feat_cols)} features, device={device}")

    metrics, preds = [], {}
    for seed in range(args.seeds):
        torch.manual_seed(seed)
        np.random.seed(seed)
        tr, tmp = train_test_split(lab, test_size=0.3, stratify=y[lab], random_state=seed)
        va, te = train_test_split(tmp, test_size=0.5, stratify=y[tmp], random_state=seed)
        spw = (y[tr] == 0).sum() / max((y[tr] == 1).sum(), 1)
        for name, XX in (("xgb", Xs), ("xgb_neigh", Xn)):
            clf = xgb.XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.05, subsample=0.8,
                                    colsample_bytree=0.8, scale_pos_weight=spw, eval_metric="aucpr",
                                    early_stopping_rounds=30, random_state=seed, tree_method="hist")
            clf.fit(XX[tr], y[tr], eval_set=[(XX[va], y[va])], verbose=False)
            pr = clf.predict_proba(XX)[:, 1]
            preds.setdefault(name, []).append(pr)
            metrics.append((name, seed, roc_auc_score(y[te], pr[te]), average_precision_score(y[te], pr[te])))
            if name == "xgb" and seed == 0:
                xgb_model = clf
        for kind in ("gcn", "gat"):
            model, pr = train_gnn(kind, X, ei, y, tr, va, te, device)
            preds.setdefault(kind, []).append(pr)
            metrics.append((kind, seed, roc_auc_score(y[te], pr[te]), average_precision_score(y[te], pr[te])))
            if kind == "gat" and seed == 0:
                gat_model = model
        log(f"graine {seed} : " + "  ".join(f"{m}={a:.3f}/{p:.3f}" for m, s, a, p in metrics if s == seed))

    met = pd.DataFrame(metrics, columns=["model", "seed", "AUROC", "AUPRC"])
    met.to_csv(OUT / "metrics.csv", index=False)
    summary = met.groupby("model")[["AUROC", "AUPRC"]].agg(["mean", "std"]).round(3)
    print(summary)
    print(f"AUPRC du hasard = {y[lab].mean():.3f}")

    pred = pd.DataFrame({"gene": nodes.gene, "label": nodes.label, "chrom_class": nodes.chrom_class})
    for k, v in preds.items():
        pred[f"p_{k}"] = np.mean(v, axis=0)
    save(pred, OUT / "predictions.parquet")

    # ---- SHAP (XGBoost)
    import shap
    sv = shap.TreeExplainer(xgb_model).shap_values(Xs)
    shap_df = pd.DataFrame(sv, columns=feat_cols)
    shap_df.insert(0, "gene", nodes.gene.values)
    save(shap_df, OUT / "shap_values.parquet")
    imp = pd.DataFrame({"feature": feat_cols, "mean_abs_shap": np.abs(sv).mean(0)})
    imp["family"] = imp.feature.map(family)
    fam = imp.groupby("family").mean_abs_shap.sum().sort_values(ascending=False)
    (fam / fam.sum()).rename("share").to_csv(OUT / "shap_by_family.csv")
    imp.sort_values("mean_abs_shap", ascending=False).to_csv(OUT / "shap_importance.csv", index=False)
    print("\nPart de l'importance SHAP par famille de facteurs :\n", (fam / fam.sum()).round(3))

    # ---- attention GAT (couche 2) par arête
    with torch.no_grad():
        _, (ei2, att) = gat_model.to("cpu")(X, ei, return_attention=True)
    att_df = pd.DataFrame({"src": nodes.gene.values[ei2[0].numpy()], "dst": nodes.gene.values[ei2[1].numpy()],
                           "attention": att.squeeze(-1).numpy()})
    att_df = att_df[att_df.src != att_df.dst]
    save(att_df, OUT / "gat_attention.parquet")


if __name__ == "__main__":
    main()

"""Étape 6d — [Outil E] VAE conditionnel : séparation chromosome / gonade / hormone + contrefactuels.

Données : GSE176033 (souris FCG), un modèle par tissu. Conditions c = [XY, testes, T, E2].
  Encodeur  q(z | x, c)   Décodeur p(x | z, c)
  + un adversaire qui essaie de prédire c depuis z (gradient inversé) : pousse z à ne PAS contenir
    l'information sur c, pour que les effets de c passent par le décodeur (désentrelacement).
Contrefactuel : on encode un échantillon avec ses vraies conditions, puis on décode le même z
avec une condition modifiée (ex. XX -> XY, ou sans hormone -> E2). La différence moyenne
Δ = x̂(c') - x̂(c) estime l'effet de chaque facteur gène par gène, de façon non linéaire.
Validation : corrélation entre Δ (CVAE) et les coefficients du modèle linéaire (étape 07).

Sorties : results/cvae/counterfactual_effects.parquet, results/cvae/latent.parquet,
          results/cvae/validation.csv, results/cvae/model_<tissu>.pt
Usage   : python src/e_cvae/11_cvae.py [--device mps] [--epochs 400] [--n-genes 100000]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import PROC, RES, log, save  # noqa: E402

OUT = RES / "cvae"
COND = ["XY", "testes", "T", "E2"]
# contrefactuels : (nom, colonne modifiée, valeur de départ, valeur d'arrivée, filtre éventuel)
SWAPS = [("chrom_XX_to_XY", "XY", 0, 1), ("gonad_ov_to_testes", "testes", 0, 1),
         ("hormone_none_to_E2", "E2", 0, 1), ("hormone_none_to_T", "T", 0, 1)]


class GradReverse(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, lam):
        ctx.lam = lam
        return x.view_as(x)

    @staticmethod
    def backward(ctx, g):
        return -ctx.lam * g, None


class CVAE(nn.Module):
    def __init__(self, d_x, d_c, d_z=16, d_h=256):
        super().__init__()
        self.enc = nn.Sequential(nn.Linear(d_x + d_c, d_h), nn.LayerNorm(d_h), nn.GELU(),
                                 nn.Linear(d_h, d_h // 2), nn.GELU())
        self.mu, self.logvar = nn.Linear(d_h // 2, d_z), nn.Linear(d_h // 2, d_z)
        self.dec = nn.Sequential(nn.Linear(d_z + d_c, d_h // 2), nn.GELU(),
                                 nn.Linear(d_h // 2, d_h), nn.LayerNorm(d_h), nn.GELU(), nn.Linear(d_h, d_x))
        self.adv = nn.Sequential(nn.Linear(d_z, 64), nn.GELU(), nn.Linear(64, d_c))

    def encode(self, x, c):
        h = self.enc(torch.cat([x, c], 1))
        return self.mu(h), self.logvar(h)

    def decode(self, z, c):
        return self.dec(torch.cat([z, c], 1))

    def forward(self, x, c):
        mu, lv = self.encode(x, c)
        z = mu + torch.randn_like(mu) * torch.exp(0.5 * lv)
        return self.decode(z, c), mu, lv, z


def train(Xt, Ct, epochs, device, beta_max=0.5, lam_adv=1.0):
    model = CVAE(Xt.shape[1], Ct.shape[1]).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    Xt, Ct = Xt.to(device), Ct.to(device)
    n = len(Xt)
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(n, device=device)
        beta = beta_max * min(1.0, ep / (epochs * 0.3))  # montée progressive du KL (évite l'effondrement)
        tot = 0.0
        for i in range(0, n, 32):
            b = perm[i:i + 32]
            xh, mu, lv, z = model(Xt[b], Ct[b])
            rec = F.mse_loss(xh, Xt[b], reduction="sum") / len(b)
            kl = -0.5 * torch.sum(1 + lv - mu.pow(2) - lv.exp()) / len(b)
            adv = F.binary_cross_entropy_with_logits(model.adv(GradReverse.apply(z, lam_adv)), Ct[b])
            loss = rec + beta * kl + adv * Xt.shape[1] * 0.01
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += loss.item() * len(b)
        if ep % 50 == 0 or ep == epochs - 1:
            log(f"  epoch {ep:4d}  loss={tot / n:,.1f}  beta={beta:.2f}")
    return model


@torch.no_grad()
def counterfactual(model, Xt, Ct, cond_cols, device):
    model.eval()
    Xt, Ct = Xt.to(device), Ct.to(device)
    mu, _ = model.encode(Xt, Ct)
    out = {}
    for name, col, a, b in SWAPS:
        j = cond_cols.index(col)
        sel = Ct[:, j] == a
        if col in ("T", "E2"):  # partir des animaux sans hormone uniquement
            sel &= (Ct[:, cond_cols.index("T")] == 0) & (Ct[:, cond_cols.index("E2")] == 0)
        if sel.sum() == 0:
            continue
        c0 = Ct[sel].clone()
        c1 = c0.clone()
        c1[:, j] = b
        out[name] = (model.decode(mu[sel], c1) - model.decode(mu[sel], c0)).mean(0).cpu().numpy()
    return out, mu.cpu().numpy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="mps")
    ap.add_argument("--epochs", type=int, default=400)
    ap.add_argument("--n-genes", type=int, default=100000)  # 100000 = tous les gènes orthologues exprimés
    args = ap.parse_args()
    device = torch.device("mps" if args.device == "mps" and torch.backends.mps.is_available() else "cpu")
    OUT.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(0)

    E = pd.read_parquet(PROC / "GSE176033" / "expr.parquet")
    m = pd.read_parquet(PROC / "GSE176033" / "meta.parquet").set_index("sample_id")
    coefs = pd.read_parquet(RES / "fcg_coefficients.parquet") if (RES / "fcg_coefficients.parquet").exists() else None
    effects, latents, valid = [], [], []
    for tissue, mm in m.groupby("tissue"):
        log(f"=== {tissue} ({len(mm)} échantillons, device={device})")
        X = E[mm.index]
        X = X.loc[X.var(axis=1).sort_values(ascending=False).index[:args.n_genes]]
        mean, sd = X.mean(axis=1), X.std(axis=1) + 1e-6
        Xz = ((X.sub(mean, axis=0)).div(sd, axis=0)).T  # échantillons x gènes
        C = pd.DataFrame({"XY": (mm.sex_chrom == "XY"), "testes": (mm.gonad == "testes"),
                          "T": (mm.hormone == "T"), "E2": (mm.hormone == "E2")}).astype(np.float32)
        Xt = torch.tensor(Xz.values, dtype=torch.float32)
        Ct = torch.tensor(C.values)
        model = train(Xt, Ct, args.epochs, device)
        torch.save(model.state_dict(), OUT / f"model_{tissue.replace(' ', '_')}.pt")
        cf, mu = counterfactual(model, Xt, Ct, COND, device)
        for name, delta in cf.items():
            # retour en unités log2 (×sd du gène)
            effects.append(pd.DataFrame({"gene": X.index, "tissue": tissue, "effect": name,
                                         "delta_log2": delta * sd.values}))
        lat = pd.DataFrame(mu, columns=[f"z{i}" for i in range(mu.shape[1])], index=mm.index)
        latents.append(lat.join(mm[["sex_chrom", "gonad", "hormone", "tissue"]]).reset_index())
        if coefs is not None:  # validation contre le modèle linéaire
            cc = coefs[coefs.tissue == tissue].pivot_table(index="gene", columns="coef", values="logFC")
            for name, col in (("chrom_XX_to_XY", "sex_chrom[XY]"), ("gonad_ov_to_testes", "gonad[testes]"),
                              ("hormone_none_to_E2", "hormone[E2]"), ("hormone_none_to_T", "hormone[T]")):
                if name in cf and col in cc:
                    d = pd.Series(cf[name] * sd.values, index=X.index)
                    common = d.index.intersection(cc.index)
                    r = np.corrcoef(d[common], cc.loc[common, col])[0, 1]
                    valid.append((tissue, name, len(common), round(r, 3)))
                    log(f"  {name}: corrélation CVAE vs modèle linéaire r = {r:.3f}")
    save(pd.concat(effects, ignore_index=True), OUT / "counterfactual_effects.parquet")
    save(pd.concat(latents, ignore_index=True), OUT / "latent.parquet")
    pd.DataFrame(valid, columns=["tissue", "effect", "n_genes", "pearson_r_vs_linear"]).to_csv(
        OUT / "validation.csv", index=False)


if __name__ == "__main__":
    main()

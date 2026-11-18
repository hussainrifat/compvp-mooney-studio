"""Analysis of both vision systems: original vs. Mooney (extra, for slides and Part 3).

Depth (Result1, raw .npy in outputs_raw/depth):
  - per image Pearson and Spearman correlation between the depth of the original
    and the depth of its Mooney (both are relative depth, correlation is scale-free)
  - chance baseline: correlation between an original and the Mooney of a *different* face
VLM (Result2, JSON):
  - face detected, light_horizontal / light_vertical / head_pose accuracy vs. ground truth
  - agreement between the answer on the original and on its Mooney
Everything is also split by light strength (mild / medium / strong).

Writes  analysis/depth_per_image.csv, analysis/vlm_per_image.csv, analysis/summary.csv,
        figures/depth_*.png, figures/vlm_*.png
Usage:  python analyze.py [depth|vlm|all]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import pearsonr, spearmanr

PROJ, RAW, META = Path("project"), Path("outputs_raw/depth"), Path("data/metadata.csv")
OUT, FIG = Path("analysis"), Path("figures")
STRENGTHS = ["mild", "medium", "strong"]


# ----------------------------------------------------------------------------- depth
def depth_analysis(meta: pd.DataFrame) -> dict:
    rows = []
    for name in meta.index:
        d_o = np.load(RAW / "Original" / f"{name}.npy").ravel()
        d_m = np.load(RAW / "Mooney" / f"{name}.npy").ravel()
        # does the predicted depth just follow pixel brightness? (shortcut check)
        g_o = np.asarray(Image.open(PROJ / "Original" / f"{name}.png").convert("L"), float).ravel()
        g_m = np.asarray(Image.open(PROJ / "Mooney" / f"{name}.png"), float).ravel()
        rows.append({"name": name, "pearson": pearsonr(d_o, d_m)[0],
                     "spearman": spearmanr(d_o, d_m)[0],
                     "bright_depth_orig": pearsonr(g_o, d_o)[0],
                     "bright_depth_mooney": pearsonr(g_m, d_m)[0]})
    df = pd.DataFrame(rows).set_index("name").join(meta[["strength", "light_from_image"]])

    # chance baseline: pair each original with the Mooney of another face (fixed shift)
    names = list(meta.index)
    base = [pearsonr(np.load(RAW / "Original" / f"{a}.npy").ravel(),
                     np.load(RAW / "Mooney" / f"{b}.npy").ravel())[0]
            for a, b in zip(names, names[37:] + names[:37])]
    df.to_csv(OUT / "depth_per_image.csv")

    print("\n== Depth: correlation original vs. Mooney depth ==")
    print(f"Pearson  mean {df.pearson.mean():.3f} ± {df.pearson.std():.3f}")
    print(f"Spearman mean {df.spearman.mean():.3f} ± {df.spearman.std():.3f}")
    print(f"Chance baseline (other face) Pearson {np.mean(base):.3f} ± {np.std(base):.3f}")
    print(df.groupby("strength")["pearson"].agg(["mean", "std", "count"]).reindex(STRENGTHS).round(3))
    bm = df.bright_depth_mooney
    print(f"|corr(brightness, depth)|: original {df.bright_depth_orig.abs().mean():.3f}, "
          f"Mooney {bm.abs().mean():.3f}  (Mooney: white=near {(bm > 0.3).sum()}, "
          f"black=near {(bm < -0.3).sum()}, weak {(bm.abs() <= 0.3).sum()})")

    # figure 1: box plot by light strength + baseline
    fig, ax = plt.subplots(figsize=(6, 4))
    data = [df[df.strength == s].pearson for s in STRENGTHS] + [base]
    navy, royal, grey = "#021E69", "#005ADB", "#8A97B1"
    bp = ax.boxplot(data, tick_labels=STRENGTHS + ["chance\n(other face)"], patch_artist=True, widths=0.55,
                    medianprops=dict(color=royal, lw=2), whiskerprops=dict(color=navy), capprops=dict(color=navy),
                    flierprops=dict(marker="o", markeredgecolor=navy, markersize=4))
    for i, box in enumerate(bp["boxes"]):
        box.set(facecolor="#EEF4FD" if i < 3 else "#F2F4F7", edgecolor=navy if i < 3 else grey)
    ax.axhline(0, color=grey, lw=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_ylabel("Pearson r (original depth vs. Mooney depth)", color=navy)
    ax.set_title("Depth Anything V2: does the Mooney keep the 3D shape?", color=navy)
    fig.tight_layout(); fig.savefig(FIG / "depth_correlation_by_strength.png", dpi=200); plt.close(fig)

    # figure 2: best / median / worst examples
    srt = df.sort_values("pearson")
    picks = {"best": srt.index[-1], "median": srt.index[len(srt) // 2], "worst": srt.index[0]}
    fig, axes = plt.subplots(3, 4, figsize=(8, 7))
    for r, (label, n) in enumerate(picks.items()):
        imgs = [Image.open(PROJ / "Original" / f"{n}.png"), Image.open(PROJ / "Result1/Original" / f"{n}.png"),
                Image.open(PROJ / "Mooney" / f"{n}.png"), Image.open(PROJ / "Result1/Mooney" / f"{n}.png")]
        for c, (im, t) in enumerate(zip(imgs, ["original", "depth (original)", "Mooney", "depth (Mooney)"])):
            axes[r, c].imshow(im, cmap="gray" if c in (0, 2) else "inferno"); axes[r, c].axis("off")
            if r == 0:
                axes[r, c].set_title(t, fontsize=9)
        axes[r, 0].text(-10, 96, f"{label}\n{n}\nr={df.loc[n, 'pearson']:.2f}", ha="right", va="center", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "depth_examples.png", dpi=200); plt.close(fig)

    return {"depth_pearson_mean": df.pearson.mean(), "depth_pearson_std": df.pearson.std(),
            "depth_spearman_mean": df.spearman.mean(), "depth_chance_pearson_mean": float(np.mean(base)),
            "abs_bright_depth_orig": df.bright_depth_orig.abs().mean(),
            "abs_bright_depth_mooney": bm.abs().mean(),
            "mooney_white_near": int((bm > 0.3).sum()), "mooney_black_near": int((bm < -0.3).sum()),
            **{f"depth_pearson_{s}": df[df.strength == s].pearson.mean() for s in STRENGTHS}}


# ----------------------------------------------------------------------------- VLM
def vertical_truth(el: int) -> str:
    """Yale B elevation (deg) -> coarse label used in the prompt."""
    if el >= 20:
        return "above"
    if el <= -20:
        return "below"
    return "level"


def load_answer(kind: str, name: str) -> dict | None:
    p = PROJ / "Result2" / kind / f"{name}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text()).get("answer")


def vlm_analysis(meta: pd.DataFrame) -> dict:
    rows = []
    for name, m in meta.iterrows():
        a_o, a_m = load_answer("Original", name), load_answer("Mooney", name)
        if a_o is None or a_m is None:
            continue
        r = {"name": name, "strength": m.strength, "gt_horizontal": m.light_from_image,
             "gt_vertical": vertical_truth(m.elevation)}
        for kind, a in (("orig", a_o), ("mooney", a_m)):
            r[f"{kind}_face"] = bool(a.get("contains_face"))
            r[f"{kind}_conf"] = a.get("confidence")
            r[f"{kind}_horizontal"] = a.get("light_horizontal")
            r[f"{kind}_vertical"] = a.get("light_vertical")
            r[f"{kind}_pose"] = a.get("head_pose")
            r[f"{kind}_h_ok"] = a.get("light_horizontal") == m.light_from_image
            r[f"{kind}_v_ok"] = a.get("light_vertical") == r["gt_vertical"]
            r[f"{kind}_pose_ok"] = a.get("head_pose") == "frontal"   # all Yale B crops are frontal
        r["agree_horizontal"] = r["orig_horizontal"] == r["mooney_horizontal"]
        r["agree_pose"] = r["orig_pose"] == r["mooney_pose"]
        rows.append(r)
    if not rows:
        print("\n== VLM: no complete results yet ==")
        return {}
    df = pd.DataFrame(rows).set_index("name")
    df.to_csv(OUT / "vlm_per_image.csv")

    metrics = {"face detected": "face", "light horizontal correct": "h_ok",
               "light vertical correct": "v_ok", "head pose = frontal": "pose_ok"}
    tab = pd.DataFrame({k: [100 * df[f"orig_{v}"].mean(), 100 * df[f"mooney_{v}"].mean()]
                        for k, v in metrics.items()}, index=["Original", "Mooney"]).T
    print(f"\n== VLM: {len(df)} images with both answers ==")
    print(tab.round(1))
    print(f"Agreement orig vs. Mooney: horizontal {100*df.agree_horizontal.mean():.1f} %, "
          f"pose {100*df.agree_pose.mean():.1f} %")
    by = df.groupby("strength")[["orig_h_ok", "mooney_h_ok"]].mean().reindex(STRENGTHS) * 100
    print("Light horizontal correct by strength (%):"); print(by.round(1))
    print("Mooney horizontal answers:", df.mooney_horizontal.value_counts().to_dict())

    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(tab)); w = 0.38
    ax.bar(x - w / 2, tab.Original, w, label="Original")
    ax.bar(x + w / 2, tab.Mooney, w, label="Mooney")
    ax.set_xticks(x, tab.index, fontsize=9); ax.set_ylabel("% of images"); ax.set_ylim(0, 105)
    ax.axhline(50, color="grey", lw=0.8, ls="--")
    ax.set_title(f"Qwen2.5-VL 7B on {len(df)} faces"); ax.legend()
    fig.tight_layout(); fig.savefig(FIG / "vlm_accuracy.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 4))
    by.plot(kind="bar", ax=ax, rot=0); ax.set_ylim(0, 105); ax.axhline(50, color="grey", lw=0.8, ls="--")
    ax.set_ylabel("% light direction (left/right) correct"); ax.set_xlabel("light strength")
    ax.legend(ax.containers, ["Original", "Mooney"]); fig.tight_layout()
    fig.savefig(FIG / "vlm_light_by_strength.png", dpi=200); plt.close(fig)

    out = {"vlm_n": len(df), "vlm_agree_horizontal": 100 * df.agree_horizontal.mean(),
           "vlm_agree_pose": 100 * df.agree_pose.mean()}
    for k, v in metrics.items():
        out[f"vlm_{v}_orig"] = 100 * df[f"orig_{v}"].mean()
        out[f"vlm_{v}_mooney"] = 100 * df[f"mooney_{v}"].mean()
    return out


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
    meta = pd.read_csv(META).set_index("name")
    summary = {}
    if what in ("depth", "all"):
        summary.update(depth_analysis(meta))
    if what in ("vlm", "all"):
        summary.update(vlm_analysis(meta))
    pd.Series(summary).round(4).to_csv(OUT / f"summary_{what}.csv", header=["value"])


if __name__ == "__main__":
    main()

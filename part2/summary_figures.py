"""Task 3, step 5: summary figures comparing the three conditions (used in the video).

Similarity measure: for one cell type, the Pearson correlation across its ~721 columns
between two activity maps; averaged over cell types of a region and over the 10 faces.

Writes ../Results/Summary/similarity.png   (a) Original vs Mooney and order effect per region
                                           (b) time course after the switch
       ../Results/Summary/example_face_053.png  key cell types, steady vs. 70 ms after the switch
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from flyvis.analysis.visualization.plots import hex_scatter, quick_hex_scatter
from flyvis.connectome import ConnectomeFromAvgFilters

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "Results" / "Summary"
NODES = ConnectomeFromAvgFilters().nodes.to_df()
TYPES = np.asarray(NODES.type.values, dtype=str)

BLUE, ORANGE, GREY, INK, MUTED = "#2a78d6", "#eb6834", "#8a8a85", "#1f1f1e", "#6b6b66"


def region(ct):
    if ct.startswith("R"):
        return "Retina"
    if ct.startswith(("L", "Am", "C2", "C3", "CT1")):
        return "Lamina\n+ C, CT1"
    if ct.startswith("Mi"):
        return "Medulla\nintrinsic (Mi)"
    if ct.startswith(("T4", "T5")):
        return "T4 / T5\n(motion)"
    return "Transmedullary\n(T1-3, Tm, TmY)"


REGIONS = ["Retina", "Lamina\n+ C, CT1", "Medulla\nintrinsic (Mi)",
           "Transmedullary\n(T1-3, Tm, TmY)", "T4 / T5\n(motion)"]


def corr_per_type(a, b):
    """a, b: (..., neurons) -> dict cell type -> correlation (...,) across that type's columns."""
    out = {}
    for ct in np.unique(TYPES):
        m = TYPES == ct
        x = a[..., m] - a[..., m].mean(-1, keepdims=True)
        y = b[..., m] - b[..., m].mean(-1, keepdims=True)
        den = np.sqrt((x ** 2).sum(-1) * (y ** 2).sum(-1))
        out[ct] = np.where(den > 0, (x * y).sum(-1) / np.maximum(den, 1e-12), 1.0)
    return out


def by_region(corrs):
    return np.array([np.mean([corrs[ct].mean() for ct in corrs if region(ct) == r]) for r in REGIONS])


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#c9c8c2")
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(axis="y", color="#ecebe6", lw=0.6)
    ax.set_axisbelow(True)


def similarity_figure(d):
    st = d["steady"].astype(np.float32)                    # (10, 2[Orig, Mooney], N)
    ms, dt = int(d["measure_ms"]), float(d["dt"])
    snap_mf, snap_rf = d["snap_MooneyFirst"], d["snap_RGBFirst"]
    bars = {
        "SteadyState: Original vs Mooney": (by_region(corr_per_type(st[:, 0], st[:, 1])), GREY),
        f"MooneyFirst: Original {ms} ms after switch vs its SteadyState":
            (by_region(corr_per_type(snap_mf[:, 1], st[:, 0])), BLUE),
        f"RGBFirst: Mooney {ms} ms after switch vs its SteadyState":
            (by_region(corr_per_type(snap_rf[:, 1], st[:, 1])), ORANGE),
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.35, 1]})
    x = np.arange(len(REGIONS))
    w = 0.26
    for i, (label, (vals, col)) in enumerate(bars.items()):
        ax1.bar(x + (i - 1) * w, vals, w * 0.92, color=col, label=label)
        for xi, v in zip(x + (i - 1) * w, vals):
            ax1.text(xi, v + 0.012, f"{v:.2f}", ha="center", fontsize=6.5, color=INK)
    ax1.set_xticks(x, REGIONS, fontsize=8)
    ax1.set_ylim(0, 1.32)
    ax1.set_yticks(np.arange(0, 1.01, 0.2))
    ax1.set_ylabel("similarity of activity maps (r)", fontsize=9, color=INK)
    ax1.set_title("(a) How similar are the activity maps?", fontsize=10, loc="left", color=INK)
    ax1.legend(fontsize=7.5, frameon=False, loc="upper left", ncol=1)
    style(ax1)

    # (b) time course: similarity of the whole network to the 2nd image's steady state
    t = (np.arange(-10, 30)) * dt * 1000
    for cond, target, col, label in (("MooneyFirst", st[:, 0], BLUE, "MooneyFirst (Mooney → Original)"),
                                     ("RGBFirst", st[:, 1], ORANGE, "RGBFirst (Original → Mooney)")):
        sw = d[f"switch_{cond}"].astype(np.float32)        # (10, 40, N)
        c = corr_per_type(sw, target[:, None])
        mean = np.mean([c[ct] for ct in c], axis=0)         # (10, 40) mean over cell types
        ax2.plot(t, mean.mean(0), color=col, lw=2, label=label)
        ax2.fill_between(t, mean.min(0), mean.max(0), color=col, alpha=0.15, lw=0)
    ax2.axvline(0, color=MUTED, lw=0.8, ls="--")
    ax2.axvline(ms, color=INK, lw=0.8)
    ax2.text(2, 0.5, "switch", fontsize=7.5, color=MUTED)
    ax2.text(ms + 3, 0.5, f"measured\n({ms} ms)", fontsize=7.5, color=INK)
    ax2.set_ylim(0, 1.05)
    ax2.set_xlim(t[0], t[-1])
    ax2.set_xlabel("time relative to the switch (ms)", fontsize=9, color=INK)
    ax2.set_ylabel("similarity to the 2nd image's SteadyState (r)", fontsize=9, color=INK)
    ax2.set_title("(b) How fast is the first image forgotten?", fontsize=10, loc="left", color=INK)
    ax2.legend(fontsize=7.5, frameon=False, loc="lower right")
    style(ax2)

    fig.text(0.01, 0.01, "r = correlation across the 721 columns of one cell type, averaged over cell types "
             "and the 10 faces (band in b: range over faces). Best pretrained model flow/0000/000.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "similarity.png", dpi=200)
    plt.close(fig)
    return bars


def example_figure(d, r, face="face_053", cells=("Mi1", "Tm3", "Tm9", "T4c")):
    i = list(d["faces"]).index(face)
    hexidx = {(n, k): j for j, (n, k) in enumerate(zip(r["names"], r["kinds"]))}
    ms = int(d["measure_ms"])
    cols = [("Original\nSteadyState", d["steady"][i, 0], "Original"),
            (f"Original, {ms} ms after\nMooney (MooneyFirst)", d["snap_MooneyFirst"][i, 1], "Original"),
            ("Mooney\nSteadyState", d["steady"][i, 1], "Mooney"),
            (f"Mooney, {ms} ms after\nOriginal (RGBFirst)", d["snap_RGBFirst"][i, 1], "Mooney")]
    fig, axes = plt.subplots(len(cells) + 1, 4, figsize=(8, 2 * (len(cells) + 1)))
    for c, (title, act, kind) in enumerate(cols):
        quick_hex_scatter(r["hexes"][hexidx[(face, kind)]], vmin=0, vmax=1, cbar=False,
                          fig=fig, ax=axes[0, c], cmap=plt.cm.binary_r)
        axes[0, c].set_title(title, fontsize=8.5, color=INK)
        for k, ct in enumerate(cells):
            m = TYPES == ct
            allv = np.concatenate([cc[1][m] for cc in cols])
            hex_scatter(NODES.u.values[m], NODES.v.values[m], act[m], fig=fig, ax=axes[k + 1, c],
                        cmap=plt.cm.binary_r, cbar=False, fill=True, label=ct if c == 0 else "",
                        fontsize=8, vmin=np.percentile(allv, 1), vmax=np.percentile(allv, 99))
    axes[0, 0].text(-0.05, 0.5, "fly-eye\ninput", transform=axes[0, 0].transAxes, ha="right",
                    va="center", fontsize=8.5, color=INK)
    fig.suptitle(f"{face}: the first image leaves a 'ghost' after the switch (bright = depolarised)",
                 fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / f"example_{face}.png", dpi=200)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = np.load(HERE / "outputs/activations.npz")
    r = np.load(HERE / "stimuli/rendered.npz")
    bars = similarity_figure(d)
    for label, (vals, _) in bars.items():
        print(label)
        for reg, v in zip(REGIONS, vals):
            print(f"   {reg.replace(chr(10), ' '):32s} {v:.2f}")
    example_figure(d, r)
    print("saved to", OUT)


if __name__ == "__main__":
    main()

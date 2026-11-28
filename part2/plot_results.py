"""Task 3, step 4: whole-network activation figures for all 20 images in all 3 conditions.

Style follows figure 1g of the paper (flyvis WholeNetworkFigure + hex_scatter): one hexagonal
map per cell type, ordered retina -> lamina -> medulla -> T4/T5; bright = depolarised.
Unlike the paper, every cell type uses ONE fixed colour range across all 60 snapshots
(1st-99th percentile), so figures of different images and conditions are directly comparable.

Writes ../Results/{SteadyState,MooneyFirst,RGBFirst}/<face>_*.png  (20 per condition)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from flyvis.analysis.visualization import plt_utils
from flyvis.analysis.visualization.network_fig import WholeNetworkFigure
from flyvis.analysis.visualization.plots import hex_scatter, quick_hex_scatter
from flyvis.connectome import ConnectomeFromAvgFilters
from flyvis.utils.color_utils import cell_type_colors

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "Results"

CTOME = ConnectomeFromAvgFilters()
NODES = CTOME.nodes.to_df()
TYPES = np.asarray(NODES.type.values, dtype=str)


def colour_ranges(snapshots):
    """Fixed (vmin, vmax) per cell type over all snapshots."""
    ranges = {}
    for ct in np.unique(TYPES):
        vals = snapshots[:, TYPES == ct]
        lo, hi = np.percentile(vals, [1, 99])
        ranges[ct] = (lo, hi if hi > lo else lo + 1e-6)
    return ranges


def network_figure(activity, hexinput, title, ranges, path):
    wnf = WholeNetworkFigure(CTOME)
    wnf.init_figure(
        figsize=(10.5, 2.9), decoder_box=False, cell_type_labels=False, fontsize=6,
        add_graph_kwargs={"constant_edge_width": 0.2, "edge_width": 0.15,
                          "constant_edge_color": "k", "edge_alpha": 0.1,
                          "nx_kwargs": {"min_source_margin": 0, "min_target_margin": 5,
                                        "selfloop_x0": 0, "selfloop_y0": 0,
                                        "selfloop_h_shift": 0.025, "selfloop_v_shift": 0.1275}},
        network_layout_axes_kwargs={"types_per_column": 4, "region_spacing": 1.25, "wspace": 0.0},
    )
    fig = wnf.fig
    for i, ct in enumerate(wnf.layout.keys()):
        ax = wnf.axes[i]
        m = TYPES == ct
        vmin, vmax = ranges[ct]
        hex_scatter(NODES.u.values[m], NODES.v.values[m], activity[m], fig=fig, ax=ax,
                    label=ct, label_color=cell_type_colors[ct], cmap=plt.cm.binary_r,
                    cbar=False, fontsize=5, fill=True, labelxy="auto", vmin=vmin, vmax=vmax)
        xmin, ymin, xmax, ymax = ax.dataLim.extents
        ax.set_xlim(plt_utils.get_lims((xmin, xmax), 0.01))
        ax.set_ylim(plt_utils.get_lims((ymin, ymax), 0.02))

    # make room on the left for the stimulus the fly sees
    for ax in fig.axes:
        b = ax.get_position()
        ax.set_position([0.13 + b.x0 * 0.87, b.y0 * 0.9, b.width * 0.87, b.height * 0.9])
    ax_in = fig.add_axes([0.005, 0.12, 0.11, 0.66])
    quick_hex_scatter(hexinput, vmin=0, vmax=1, cbar=False, fig=fig, ax=ax_in, cmap=plt.cm.binary_r)
    ax_in.set_title("fly-eye input", fontsize=7)
    fig.text(0.995, 0.985, "bright = depolarised, dark = hyperpolarised; fixed colour range per cell type\n"
             "across all images and conditions (best pretrained model, flow/0000/000)",
             fontsize=5.5, ha="right", va="top")
    fig.suptitle(title, fontsize=8, x=0.01, y=0.985, ha="left")
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main(only_first=False, cond_filter=None):
    d = np.load(HERE / "outputs/activations.npz")
    r = np.load(HERE / "stimuli/rendered.npz")
    hexidx = {(n, k): i for i, (n, k) in enumerate(zip(r["names"], r["kinds"]))}
    faces, ms = list(d["faces"]), int(d["measure_ms"])

    snaps = np.concatenate([d["steady"].reshape(-1, len(TYPES)),
                            d["snap_MooneyFirst"].reshape(-1, len(TYPES)),
                            d["snap_RGBFirst"].reshape(-1, len(TYPES))])
    ranges = colour_ranges(snaps)

    jobs = []
    for i, f in enumerate(faces):
        for j, kind in enumerate(("Original", "Mooney")):
            jobs.append(("SteadyState", f"{f}_{kind}.png", d["steady"][i, j], kind, f,
                         f"SteadyState | {f} {kind} | fade-in, 1 s presentation, measured at 1 s (settled)"))
        for cond, order in {"MooneyFirst": ("Mooney", "Original"),
                            "RGBFirst": ("Original", "Mooney")}.items():
            a, b = order
            jobs.append((cond, f"{f}_1_{a}_steady.png", d[f"snap_{cond}"][i, 0], a, f,
                         f"{cond} | {f} | 1st image: {a}, measured at the end of its 1 s (settled)"))
            jobs.append((cond, f"{f}_2_{b}_{ms}ms.png", d[f"snap_{cond}"][i, 1], b, f,
                         f"{cond} | {f} | 2nd image: {b}, measured {ms} ms after the switch from {a}"))
    if cond_filter:
        jobs = [j for j in jobs if j[0] == cond_filter]
    if only_first:
        jobs = jobs[:1] + [jobs[3]]
    for cond, name, act, kind, f, title in jobs:
        (RESULTS / cond).mkdir(parents=True, exist_ok=True)
        network_figure(act, r["hexes"][hexidx[(f, kind)]], title, ranges, RESULTS / cond / name)
        print(cond, name)


if __name__ == "__main__":
    conds = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(only_first="--test" in sys.argv, cond_filter=conds[0] if conds else None)

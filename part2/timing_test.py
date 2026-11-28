"""Task 3, timing: how fast does the fly network settle, and what happens at a switch?

Three runs on one face (best pretrained model, dt = 10 ms):
  A  grey (0.5)      -> image                (onset from a neutral grey steady state)
  B  Mooney (steady) -> original             (MooneyFirst switch)
  C  original (steady) -> Mooney             (RGBFirst switch)
For each run we plot
  - distance of the whole-network activity to its final value (how long until it settles)
  - responses of a few example cell types at the central column
Writes stimuli/timing_test.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

import flyvis
from flyvis import NetworkView
from flyvis.utils.activity_utils import LayerActivity

DT = 1 / 100
HERE = Path(__file__).resolve().parent
FACE = "face_053"
CELLS = ["R1", "L1", "Mi1", "Tm3", "T4c", "T5c"]

d = np.load(HERE / "stimuli/rendered.npz")
names, kinds, hexes = list(d["names"]), list(d["kinds"]), torch.tensor(d["hexes"])
orig = hexes[[i for i, (n, k) in enumerate(zip(names, kinds)) if n == FACE and k == "Original"][0]]
moon = hexes[[i for i, (n, k) in enumerate(zip(names, kinds)) if n == FACE and k == "Mooney"][0]]

net = NetworkView(flyvis.results_dir / "flow/0000/000").init_network(checkpoint="best")
T = 3.0                                   # seconds after onset / switch
n = int(T / DT)


def movie(frame, n_frames):
    return frame[None, None, None, :].repeat(1, n_frames, 1, 1)  # (1, frames, 1, 721)


def run(start_state, frame):
    with torch.no_grad():
        return net.simulate(movie(frame, n), DT, initial_state=start_state).cpu()


with torch.no_grad():
    grey = net.steady_state(t_pre=2.0, dt=DT, batch_size=1, value=0.5)
    st_moon = net.fade_in_state(2.0, DT, moon[None, None])
    st_orig = net.fade_in_state(2.0, DT, orig[None, None])

runs = {"A  grey → original (onset)": run(grey, orig),
        "B  Mooney → original (MooneyFirst)": run(st_moon, orig),
        "C  original → Mooney (RGBFirst)": run(st_orig, moon)}

t = np.arange(n) * DT
fig, axes = plt.subplots(2, 3, figsize=(15, 7.5))
for col, (title, act) in enumerate(runs.items()):
    a = act[0].numpy()                                   # (frames, neurons)
    dist = np.linalg.norm(a - a[-1], axis=1) / np.linalg.norm(a[-1])
    ax = axes[0, col]
    ax.semilogy(t, np.maximum(dist, 1e-6), color="#155EEF")
    for thr in (0.1, 0.01):
        hit = t[np.argmax(dist < thr)] if (dist < thr).any() else np.nan
        ax.axhline(thr, color="grey", lw=0.6, ls="--")
        ax.text(T * 0.98, thr * 1.15, f"<{thr:g} after {hit:.2f} s", ha="right", fontsize=8)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("time after onset / switch (s)")
    ax.set_ylabel("relative distance to final state")

    la = LayerActivity(act, net.connectome, keepref=True)
    ax = axes[1, col]
    for c in CELLS:
        ax.plot(t, la.central[c].squeeze(), label=c, lw=1.2)
    ax.set_xlim(0, 1.5)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("central column response (a.u.)")
    if col == 0:
        ax.legend(fontsize=8, ncol=2)

fig.suptitle(f"Timing test on {FACE}: settling of the whole network (top) and example cell types (bottom)")
fig.tight_layout()
fig.savefig(HERE / "stimuli/timing_test.png", dpi=130)
for title, act in runs.items():
    a = act[0].numpy(); dist = np.linalg.norm(a - a[-1], axis=1) / np.linalg.norm(a[-1])
    peak = t[np.argmax(np.abs(a - a[-1]).mean(axis=1))]
    print(f"{title}: <10% at {t[np.argmax(dist < 0.1)]:.2f}s, <1% at {t[np.argmax(dist < 0.01)]:.2f}s, largest deviation at {peak:.2f}s")

# clean single-panel version for the video: settling of the whole network, all three runs
fig, ax = plt.subplots(figsize=(10, 4.2))
for (title, act), col in zip(runs.items(), ("#8a8a85", "#2a78d6", "#eb6834")):
    a = act[0].numpy()
    dist = np.linalg.norm(a - a[-1], axis=1) / np.linalg.norm(a[-1])
    ax.semilogy(t * 1000, np.maximum(dist, 1e-4), color=col, lw=2.2, label=title.split("  ", 1)[1])
ax.axhline(0.01, color="#6b6b66", lw=0.8, ls="--")
ax.text(1480, 0.012, "1 % of the final state", ha="right", fontsize=11, color="#6b6b66")
ax.axvline(70, color="#1f1f1e", lw=1)
ax.text(78, 2e-4, "70 ms: measurement after a switch", fontsize=11, color="#1f1f1e")
ax.set_xlim(0, 1500)
ax.set_ylim(1e-4, 3)
ax.set_xlabel("time after onset / switch (ms)", fontsize=12)
ax.set_ylabel("distance to final state", fontsize=12)
ax.tick_params(labelsize=11)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(fontsize=11, frameon=False)
ax.set_title(f"Whole network settles within ~0.5 s ({FACE})", fontsize=13, loc="left")
fig.tight_layout()
fig.savefig(HERE / "stimuli/timing_settle.png", dpi=150)

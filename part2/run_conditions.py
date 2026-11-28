"""Task 3, step 3: simulate the three presentation conditions for all 10 faces.

Timing (chosen from timing_test.py, dt = 10 ms, best pretrained model flow/0000/000):
  SteadyState  fade-in to the image (2 s, as in tutorial 7), then the image for 1 s;
               measured at the end of the 1 s (network fully settled).
  MooneyFirst  fade-in to the Mooney, Mooney 1 s, then the original 1 s.
  RGBFirst     fade-in to the original, original 1 s, then the Mooney 1 s.
               In both switch conditions the first image is measured at the end of its
               1 s (settled) and the second image 70 ms after the switch, when T5 and the
               medulla peak and the influence of the preceding image is largest.

Writes outputs/activations.npz
  snap_<condition>   (10 faces, 2 images [first, second], 45669 neurons)  measured snapshots
  steady             (10 faces, 2 kinds [Original, Mooney], 45669)        SteadyState snapshots
  trace_<condition>  (10, 2, frames, n_cell_types)  central-column responses over the full 2 s
  switch_<condition> (10, 40, 45669) float16  whole network from -100 ms to +300 ms around the switch
"""
from pathlib import Path

import numpy as np
import torch

import flyvis
from flyvis import NetworkView
from flyvis.utils.activity_utils import LayerActivity

DT = 1 / 100
T_FADE = 2.0          # fade-in before the first image (s)
T_STIM = 1.0          # presentation time of every image (s)
MEASURE_MS = 70       # measurement after the switch (ms)
HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"


N_STIM = int(round(T_STIM / DT))                          # frames per image
K_MEAS = N_STIM + int(round(MEASURE_MS / 1000 / DT))      # frame index 70 ms after the switch


def load_stimuli():
    """(faces, original hexes (10, 721), Mooney hexes (10, 721)) from stimuli/rendered.npz."""
    d = np.load(HERE / "stimuli/rendered.npz")
    names, kinds = list(d["names"]), list(d["kinds"])
    faces = sorted(set(names))
    hexes = torch.tensor(d["hexes"], device=flyvis.device)
    idx = {(n, k): i for i, (n, k) in enumerate(zip(names, kinds))}
    orig = hexes[[idx[(f, "Original")] for f in faces]]
    moon = hexes[[idx[(f, "Mooney")] for f in faces]]
    return faces, orig, moon


def load_network(model="000"):
    return NetworkView(flyvis.results_dir / f"flow/0000/{model}").init_network(checkpoint="best")


def present(net, first, second=None):
    """Fade in to `first`, show it for 1 s, then (optionally) `second` for 1 s -> (batch, frames, neurons)."""
    frames = [first[:, None, None, :].repeat(1, N_STIM, 1, 1)]
    if second is not None:
        frames.append(second[:, None, None, :].repeat(1, N_STIM, 1, 1))
    movie = torch.cat(frames, dim=1)                         # (10, frames, 1, 721)
    with torch.no_grad():
        start = net.fade_in_state(T_FADE, DT, first[:, None])
        return net.simulate(movie, DT, initial_state=start).cpu().numpy()


def main():
    OUT.mkdir(exist_ok=True)
    faces, orig, moon = load_stimuli()
    net = load_network("000")
    n_stim, k_meas = N_STIM, K_MEAS

    cell_types = [c.decode() for c in net.connectome.unique_cell_types[:]]
    result = {"faces": np.array(faces), "dt": DT, "measure_ms": MEASURE_MS, "t_stim": T_STIM}

    steady_o, steady_m = present(net, orig), present(net, moon)
    result["steady"] = np.stack([steady_o[:, -1], steady_m[:, -1]], axis=1)

    for cond, (a, b) in {"MooneyFirst": (moon, orig), "RGBFirst": (orig, moon)}.items():
        act = present(net, a, b)                                    # (10, 200, 45669)
        result[f"snap_{cond}"] = np.stack([act[:, n_stim - 1], act[:, k_meas]], axis=1)
        result[f"switch_{cond}"] = act[:, n_stim - 10:n_stim + 30].astype(np.float16)
        la = LayerActivity(torch.tensor(act), net.connectome, keepref=True)
        result[f"trace_{cond}"] = np.stack([la.central[c].numpy() for c in cell_types], axis=-1)
        print(cond, "done:", act.shape)

    result["cell_types"] = np.array(cell_types)
    np.savez_compressed(OUT / "activations.npz", **result)
    print("saved", OUT / "activations.npz", "| measured frame after switch:", k_meas - n_stim, "x dt")


if __name__ == "__main__":
    main()

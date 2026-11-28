"""Robustness check: do the main findings hold across the 10 best models of the ensemble?

The paper stresses that single models differ, so all results of model 000 are repeated with the
10 best models of ensemble flow/0000 (000-009; the models are numbered by validation loss).
Same stimuli, timing and similarity measure as run_conditions.py / summary_figures.py.

Per model:
  steady    region similarity Original vs Mooney (SteadyState)
  mf70/rf70 region similarity of the 2nd image 70 ms after the switch vs its own SteadyState
            (MooneyFirst / RGBFirst)
  mf_curve/rf_curve  whole-network similarity to the 2nd image's SteadyState, -100..+990 ms

  drift     relative change of the network over the last 0.5 s of a static image; models that never
            become stationary (drift >= 1e-3) are left out of the recovery-time estimate

Writes outputs/ensemble_check.npz and prints a table.
"""
import numpy as np

from run_conditions import HERE, K_MEAS, N_STIM, DT, load_network, load_stimuli, present
from summary_figures import REGIONS, by_region, corr_per_type

MODELS = [f"{i:03d}" for i in range(10)]
WINDOW = range(N_STIM - 10, 2 * N_STIM)             # -100 ms .. +990 ms around the switch


def whole_network_similarity(act, target):
    """Mean over cell types and faces of the per-type correlation, for each frame in WINDOW."""
    c = corr_per_type(act[:, list(WINDOW)], target[:, None])
    return np.mean([c[ct] for ct in c], axis=0).mean(0)


def main():
    _, orig, moon = load_stimuli()
    t = np.round((np.array(list(WINDOW)) - N_STIM) * DT * 1000)
    res = {k: [] for k in ("steady", "mf70", "rf70", "mf_curve", "rf_curve", "drift")}
    for m in MODELS:
        net = load_network(m)
        run_o = present(net, orig)
        st_o, st_m = run_o[:, -1], present(net, moon)[:, -1]
        # stationarity: relative change of the whole network over the last 0.5 s of a static image
        res["drift"].append(float(np.linalg.norm(run_o[:, -1] - run_o[:, -51]) / np.linalg.norm(run_o[:, -1])))
        mf, rf = present(net, moon, orig), present(net, orig, moon)
        res["steady"].append(by_region(corr_per_type(st_o, st_m)))
        res["mf70"].append(by_region(corr_per_type(mf[:, K_MEAS], st_o)))
        res["rf70"].append(by_region(corr_per_type(rf[:, K_MEAS], st_m)))
        res["mf_curve"].append(whole_network_similarity(mf, st_o))
        res["rf_curve"].append(whole_network_similarity(rf, st_m))
        print(f"model {m}: MooneyFirst min {res['mf_curve'][-1][t > 0].min():.2f} "
              f"| RGBFirst min {res['rf_curve'][-1][t > 0].min():.2f}", flush=True)
    res = {k: np.array(v) for k, v in res.items()}
    np.savez(HERE / "outputs/ensemble_check.npz", t_ms=t, models=np.array(MODELS),
             regions=np.array(REGIONS), **res)

    names = [r.split("\n")[0] for r in REGIONS]
    print("\nmean ± sd over 10 models (similarity r):")
    print(f"{'region':16s} {'SteadyState':>14s} {'MooneyFirst70':>14s} {'RGBFirst70':>14s}")
    for i, r in enumerate(names):
        cells = [f"{res[k][:, i].mean():.2f} ± {res[k][:, i].std():.2f}" for k in ("steady", "mf70", "rf70")]
        print(f"{r:16s} " + " ".join(f"{c:>14s}" for c in cells))
    after = t > 0
    mf_min, rf_min = res["mf_curve"][:, after].min(1), res["rf_curve"][:, after].min(1)
    mf_tmin = t[after][res["mf_curve"][:, after].argmin(1)]
    deep = slice(1, None)                                  # all regions except the retina
    asym = res["rf70"][:, deep].mean(1) - res["mf70"][:, deep].mean(1)
    print(f"\nMooneyFirst dip: min r {mf_min.mean():.2f} (range {mf_min.min():.2f}-{mf_min.max():.2f}) "
          f"at {mf_tmin.min():.0f}-{mf_tmin.max():.0f} ms")
    print(f"RGBFirst dip:    min r {rf_min.mean():.2f} (range {rf_min.min():.2f}-{rf_min.max():.2f})")
    print(f"asymmetry (RGBFirst - MooneyFirst at 70 ms, non-retina): {asym.mean():.2f} "
          f"(range {asym.min():.2f}-{asym.max():.2f}); MooneyFirst lower in {int((asym > 0).sum())}/10 models")
    stable = res["drift"] < 1e-3
    print("drift per 0.5 s:", dict(zip(MODELS, np.round(res["drift"], 4))),
          f"-> stationary models: {int(stable.sum())}/10")
    for name, key in (("MooneyFirst", "mf_curve"), ("RGBFirst", "rf_curve")):
        rec = []
        for ci in res[key][stable]:                      # time after which r stays >= 0.95
            below = np.where(ci[after] < 0.95)[0]
            rec.append(0 if not len(below) else t[after][below[-1] + 1] if below[-1] + 1 < after.sum() else np.nan)
        print(f"{name} (stationary models): r stays >= 0.95 from {np.nanmin(rec):.0f}-{np.nanmax(rec):.0f} ms "
              f"(median {np.nanmedian(rec):.0f})")
    print("per-model asymmetry:", dict(zip(MODELS, np.round(asym, 2))))


if __name__ == "__main__":
    main()

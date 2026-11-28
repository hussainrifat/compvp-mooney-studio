"""Quick check that flyvis works: load the best pretrained network and simulate a flash."""
import time

import torch
import flyvis
from flyvis import NetworkView

nv = NetworkView(flyvis.results_dir / "flow/0000/000")
net = nv.init_network(checkpoint="best")

# 0.5 s grey, then 0.5 s full-field bright flash; dt = 1/200 s; 721 hexagonal photoreceptor columns
dt, n_frames, n_hexals = 1 / 200, 200, 721
movie = torch.full((1, n_frames, 1, n_hexals), 0.5)
movie[:, n_frames // 2:] = 1.0

t0 = time.time()
with torch.no_grad():
    act = net.simulate(movie, dt)
print("flyvis root:", flyvis.root_dir)
print("activity tensor:", tuple(act.shape), f"| {time.time() - t0:.2f} s")
print("finite:", bool(torch.isfinite(act).all()))

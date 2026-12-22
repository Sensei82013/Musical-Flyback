"""Renders assembly-stand.stl standing up (-y down) -> assembly-stand.png, and stand.stl -> stand.png."""
import os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "heatsink"))
from make_report import read_stl, render


def upright(tri, scale=0.72, lift=12.0):
    """heatsink frame (y north) -> render frame with the table at the bottom: (x, y, z) -> (x, -z, y)."""
    t = tri.copy()
    out = np.stack([t[..., 0], -t[..., 2], t[..., 1] + lift], axis=-1)
    return out * scale


views = ((15, -55, "front three-quarter"), (15, 125, "back three-quarter (fan side)"), (0, 0, "side, from the east"))
for name, title in (("assembly-stand", "Board + HS-J-mid-fan + fan on the printed stand"), ("stand", "Stand alone")):
    tri = upright(read_stl(os.path.join(HERE, name + ".stl")))
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.4))
    for ax, (elev, azim, t) in zip(axs, views):
        ax.imshow(render(tri, elev, azim, size=600)); ax.set_axis_off(); ax.set_title(t, fontsize=9)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, name + ".png"), dpi=100); plt.close(fig)
print("ok")

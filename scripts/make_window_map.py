"""Map of the nine named windows (Figure fig:exp-windows) -> Images/exp_windows_map.pdf.

Oblique Mercator along the Norwegian coast, so the map is wider than tall (north is not up: north arrow). Circles are geodesic, to scale.
Window centers and radii: Table tab:exp-windows (from scenario.SCENARIOS in the code repo).
Coastline: Natural Earth 10 m land (cartopy cache).

Run with the code repo's venv (it has cartopy):
    ../../Prosjektoppgave/venv/bin/python scripts/make_window_map.py
"""
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import numpy as np
from cartopy.geodesic import Geodesic
from matplotlib.lines import Line2D
from shapely.geometry import box

OUT = Path(__file__).resolve().parent.parent / "Images" / "exp_windows_map.pdf"

KINDS = {  # kind: (color, alpha)
    "harbor": ("#2a7de1", 0.95),
    "shipping lane": ("#eb6834", 0.95),
    "open sea": ("#1fae7a", 0.95),
    "coast and sea": ("#f2b544", 0.45),
}
# name, lat, lon, radius km, kind, label offset (points), label alignment
WINDOWS = [
    ("Bergen", 60.40, 5.22, 20, "harbor", (6, -8), "left"),
    ("Ålesund", 62.47, 6.25, 20, "harbor", (6, 2), "left"),
    ("Tromsø", 69.65, 18.95, 20, "harbor", (6, -8), "left"),
    ("Skagerrak", 57.95, 8.60, 35, "shipping lane", (9, -4), "left"),
    ("Fedje", 60.60, 4.20, 40, "shipping lane", (-9, 4), "right"),
    ("Stad", 62.10, 4.60, 40, "shipping lane", (-9, -4), "right"),
    ("North Sea", 59.00, 2.00, 50, "open sea", (0, -16), "center"),
    ("Finnmark", 71.35, 23.00, 50, "open sea", (0, 10), "center"),
    ("Mid-coast", 62.50, 5.50, 250, "coast and sea", (-30, 42), "center"),
]

# gamma = 90: the center line (azimuth 38 deg, along the coast) is horizontal, so north is not up
proj = ccrs.ObliqueMercator(central_longitude=12.0, central_latitude=64.5, azimuth=38.0, gamma=90.0)
geod = Geodesic()

fig = plt.figure(figsize=(6.3, 2.7))
ax = fig.add_axes([0.01, 0.01, 0.98, 0.98], projection=proj)
ax.set_extent([-920e3, 990e3, -385e3, 420e3], crs=proj)
# The global land polygons break in this projection: clip them to the region first.
region = box(-5.0, 53.0, 35.0, 74.0)
land = [g.intersection(region) for g in
        cfeature.NaturalEarthFeature("physical", "land", "10m").intersecting_geometries((-5, 35, 53, 74))]
ax.add_geometries([g for g in land if not g.is_empty], crs=ccrs.PlateCarree(),
                  facecolor="#e4e4e4", edgecolor="#7a7a7a", linewidth=0.25)
ax.gridlines(draw_labels=False, linewidth=0.3, color="#c8c8c8", linestyle=":",
             xlocs=range(0, 35, 5), ylocs=range(54, 76, 2))

# North arrow and scale bar, since north is not up and the grid is not labeled.
x0, y0 = 120e3, 300e3
lon0, lat0 = ccrs.PlateCarree().transform_point(x0, y0, proj)
x1, y1 = proj.transform_point(lon0, lat0 + 1.0, ccrs.PlateCarree())
d = np.array([x1 - x0, y1 - y0]); d *= 70e3 / np.linalg.norm(d)
ax.annotate("", xy=(x0 + d[0], y0 + d[1]), xytext=(x0, y0), xycoords="data",
            arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.8))
ax.text(x0 + 1.35 * d[0], y0 + 1.35 * d[1], "N", ha="center", va="center", fontsize=7)
sx, sy = 260e3, 340e3
ax.plot([sx, sx + 200e3], [sy, sy], color="#333333", lw=1.2, transform=proj, zorder=5)
ax.text(sx + 100e3, sy + 18e3, "200 km", ha="center", va="bottom", fontsize=6.5)

for name, lat, lon, r_km, kind, off, ha in sorted(WINDOWS, key=lambda w: -w[3]):
    color, alpha = KINDS[kind]
    ring = np.asarray(geod.circle(lon=lon, lat=lat, radius=r_km * 1e3, n_samples=180))
    ax.fill(ring[:, 0], ring[:, 1], transform=ccrs.Geodetic(), facecolor=color, alpha=alpha,
            edgecolor="none", zorder=3)
    ax.annotate(name, xy=(lon, lat), xycoords=ccrs.PlateCarree()._as_mpl_transform(ax),
                xytext=off, textcoords="offset points", ha=ha, va="center", fontsize=7, zorder=4)

handles = [Line2D([], [], marker="o", linestyle="", markersize=6, markerfacecolor=c, alpha=a,
                  markeredgecolor="none", label=k) for k, (c, a) in KINDS.items()]
ax.legend(handles=handles, loc="lower right", fontsize=7, frameon=True, framealpha=0.9)

fig.savefig(OUT, bbox_inches="tight", pad_inches=0.02)
fig.savefig(Path("/private/tmp/claude-501/-Users-bjornmagnussaetrom-Desktop-LaTeX-Prosjektoppgave/"
                 "001d9fe0-1601-4b91-b1ad-4e2e7db6078a/scratchpad/new_map.png"),
            dpi=150, bbox_inches="tight", pad_inches=0.02)
print(OUT)

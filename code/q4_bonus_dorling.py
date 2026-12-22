"""
q4_bonus_dorling.py - Bonus: Dorling cartogram of 2023 remittances (circle size = population 2023).
Python has no cartogram_dorling(), so the algorithm is written by hand (it is short):
  1. put one circle at each country's centroid, radius proportional to sqrt(population)
  2. repeat many times: if two circles overlap, push them apart; pull each circle gently
     back toward its true centroid so the map stays recognisable
Run from the code/ folder:  python q4_bonus_dorling.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
from matplotlib.patches import Patch, Circle
from load_data import *

# ---------- Data: remittances 2023 + population 2023, joined to the map ----------
long = get_remittances_long()
d23 = long[(long["year"] == 2023) & long["remit"].notna()][["Country Code", "remit"]]

wdi = pd.read_csv(WDI_URL)
pop = wdi[wdi["year"] == 2023][["iso3", "pop"]].dropna()
print("Countries with population in 2023:", len(pop))

world = get_world_map()
world["key"] = world["ISO_A3_EH"]
world.loc[world["ADMIN"] == "Kosovo", "key"] = "XKX"
world = world.merge(d23, left_on="key", right_on="Country Code", how="left")
world = world.merge(pop, left_on="key", right_on="iso3", how="left")
world = world[world["pop"].notna()].to_crs("EPSG:8857").copy()   # need population to draw a circle
print("Map units drawn as circles:", len(world),
      "| with a remittance value:", world["remit"].notna().sum(),
      "| gray (no remittance data):", world["remit"].isna().sum())

# ---------- Dorling algorithm ----------
xy = np.array([[p.x, p.y] for p in world.geometry.centroid])     # true centroids (metres)
home = xy.copy()
radius = np.sqrt(world["pop"].values)
radius = radius / radius.max() * 1_000_000                       # biggest circle = 1,000 km radius
for step in range(400):
    for i in range(len(xy)):
        d = xy - xy[i]                                           # vectors from circle i to all others
        dist = np.sqrt((d ** 2).sum(axis=1))
        overlap = radius[i] + radius - dist                      # > 0 means the circles overlap
        overlap[i] = 0
        for j in np.where(overlap > 0)[0]:
            direction = d[j] / (dist[j] + 1e-9)
            xy[j] += direction * overlap[j] / 2                  # push j away
            xy[i] -= direction * overlap[j] / 2                  # push i away
    xy += (home - xy) * 0.02                                     # gentle pull back home

# ---------- Draw ----------
cmap = plt.get_cmap("YlGnBu", len(BREAKS) - 1)
norm = BoundaryNorm(BREAKS, cmap.N)
fig, ax = plt.subplots(figsize=(12, 6.5))
for (x, y), r, v in zip(xy, radius, world["remit"].values):
    color = "lightgray" if np.isnan(v) else cmap(norm(v))
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor="white", linewidth=0.4))
ax.autoscale_view()
ax.set_aspect("equal")
ax.set_axis_off()
ax.set_title("Personal remittances received, 2023 (% of GDP), Dorling cartogram: circle area = population 2023\n"
             "Source: World Bank WDI (remittances; population from wdi_multi.csv); "
             "Projection: Equal Earth (EPSG:8857)", fontsize=10)
labels = [f"{BREAKS[i]}-{BREAKS[i+1]}" for i in range(len(BREAKS) - 1)]
handles = [Patch(facecolor=cmap(i), label=l) for i, l in enumerate(labels)]
handles.append(Patch(facecolor="lightgray", label="No data"))
ax.legend(handles=handles, title="% of GDP", loc="lower left", frameon=False, fontsize=9)
plt.savefig("../figures/fig4_dorling_cartogram.svg", format="svg", bbox_inches="tight")
print("Saved figures/fig4_dorling_cartogram.svg")

# A few numbers to quote: population-weighted view
big = world.assign(pop_m=world["pop"] / 1e6).nlargest(6, "pop_m")[["ADMIN", "pop_m", "remit"]]
print(big.round(2).to_string(index=False))

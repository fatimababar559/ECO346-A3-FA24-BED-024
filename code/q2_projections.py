"""
q2_projections.py - Question 2: projections change what a map says.
Run from the code/ folder:  python q2_projections.py
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
from matplotlib.patches import Patch
from load_data import *

# ---------- Rebuild the Q1 joined map (same steps as q1_world_map.py) ----------
long = get_remittances_long()
d23 = long[(long["year"] == 2023) & long["remit"].notna()][["Country Code", "remit"]]
world = get_world_map()                                   # no Antarctica
world["key"] = world["ISO_A3_EH"]
world.loc[world["ADMIN"] == "Kosovo", "key"] = "XKX"      # the one recode
world = world.merge(d23, left_on="key", right_on="Country Code", how="left")

# ---------- Q2.1 Continent shares of total area in two projections ----------
merc = world.to_crs("EPSG:3857")     # Web Mercator
eqe = world.to_crs("EPSG:8857")      # Equal Earth
tab = pd.DataFrame({
    "Web Mercator (%)": merc.groupby("CONTINENT").apply(lambda g: g.area.sum(), include_groups=False),
    "Equal Earth (%)": eqe.groupby("CONTINENT").apply(lambda g: g.area.sum(), include_groups=False),
})
tab = tab / tab.sum() * 100          # turn areas into shares of the total
tab["Difference (pp)"] = tab["Web Mercator (%)"] - tab["Equal Earth (%)"]
print("Q2.1 share of total area by continent (excluding Antarctica):")
print(tab.round(1).to_string())
print("Shares sum to:", tab[["Web Mercator (%)", "Equal Earth (%)"]].sum().round(1).tolist())

# ---------- Q2.2 Same map in both projections, side by side ----------
cmap = plt.get_cmap("YlGnBu", len(BREAKS) - 1)
norm = BoundaryNorm(BREAKS, cmap.N)
fig, axes = plt.subplots(1, 2, figsize=(16, 5.5))
for ax, data, name in [(axes[0], merc, "Web Mercator (EPSG:3857)"),
                       (axes[1], eqe, "Equal Earth (EPSG:8857)")]:
    data[data["remit"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.3)
    data[data["remit"].notna()].plot(ax=ax, column="remit", cmap=cmap, norm=norm,
                                     edgecolor="white", linewidth=0.3)
    ax.set_axis_off()
    ax.set_title(f"Projection: {name}", fontsize=11)
fig.suptitle("Personal remittances received, 2023 (% of GDP) - Source: " + SOURCE, fontsize=12)
labels = [f"{BREAKS[i]}-{BREAKS[i+1]}" for i in range(len(BREAKS) - 1)]
handles = [Patch(facecolor=cmap(i), label=l) for i, l in enumerate(labels)]
handles.append(Patch(facecolor="lightgray", label="No data"))
fig.legend(handles=handles, title="% of GDP", loc="lower center", ncol=7, frameon=False)
plt.savefig("../figures/fig2_mercator_vs_equal_earth.svg", format="svg", bbox_inches="tight")
print("\nSaved figures/fig2_mercator_vs_equal_earth.svg")

"""
q3_change.py - Question 3: mapping change in remittances, 2013 to 2023.
Run from the code/ folder:  python q3_change.py
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Patch
from load_data import *

k, focus_iso, focus_name = get_focus_country(24)

# ---------- Q3.1 Change = value in 2023 minus value in 2013 (percentage points of GDP) ----------
long = get_remittances_long()
wide = long[long["year"].isin([2013, 2023])].pivot(index="Country Code", columns="year", values="remit")
wide["change"] = wide[2023] - wide[2013]          # NaN if either year is missing
chg = wide.dropna(subset=["change"]).reset_index()[["Country Code", 2013, 2023, "change"]]
print("Economies with a value in both years (World Bank data):", len(chg))

# Join to the map (same key and Kosovo recode as Q1) - "countries on the map" means map units
world = get_world_map()
world["key"] = world["ISO_A3_EH"]
world.loc[world["ADMIN"] == "Kosovo", "key"] = "XKX"
world = world.merge(chg, left_on="key", right_on="Country Code", how="left")

on_map = world[world["change"].notna()]
print("Map units with a change:", len(on_map))
print("  of which a FALL (change < 0):", (on_map["change"] < 0).sum())
print("  of which a RISE (change > 0):", (on_map["change"] > 0).sum())
print("  unchanged (== 0):", (on_map["change"] == 0).sum())
top = on_map.loc[on_map["change"].idxmax()]
low = on_map.loc[on_map["change"].idxmin()]
print(f"Largest rise: {top['ADMIN']} {top['change']:+.2f} pp  ({top[2013]:.2f} -> {top[2023]:.2f})")
print(f"Largest fall: {low['ADMIN']} {low['change']:+.2f} pp  ({low[2013]:.2f} -> {low[2023]:.2f})")
print("Top 5 rises:\n", on_map.nlargest(5, "change")[["ADMIN", "change"]].round(2).to_string(index=False))
print("Top 5 falls:\n", on_map.nsmallest(5, "change")[["ADMIN", "change"]].round(2).to_string(index=False))

fc = world[world["key"] == focus_iso]
if len(fc) and pd.notna(fc["change"].iloc[0]):
    print(f"{focus_name} ({focus_iso}): 2013 = {fc[2013].iloc[0]:.2f}, 2023 = {fc[2023].iloc[0]:.2f}, "
          f"change = {fc['change'].iloc[0]:+.2f} pp")
else:
    print(f"{focus_name}: no change can be computed")

# ---------- Q3.2 Diverging map, midpoint 0, both sides the same length ----------
m = on_map["change"].abs().max()                   # biggest absolute change
print(f"\nColour scale runs from -{m:.2f} to +{m:.2f} (same length on both sides)")
cmap = plt.get_cmap("RdBu")                        # red = fall, blue = rise
norm = Normalize(vmin=-m, vmax=m)                  # symmetric limits -> white sits exactly at 0

world = world.to_crs("EPSG:8857")                  # Equal Earth
fig, ax = plt.subplots(figsize=(11, 6.3))
world[world["change"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.3)
world[world["change"].notna()].plot(ax=ax, column="change", cmap=cmap, norm=norm,
                                    edgecolor="gray", linewidth=0.2)
ax.set_axis_off()
ax.set_title("Change in personal remittances received, 2013 to 2023 (percentage points of GDP)\n"
             f"Source: {SOURCE}. Projection: Equal Earth (EPSG:8857)", fontsize=11)
sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.5)
cb.set_label("Change, 2023 minus 2013 (percentage points of GDP); 0 = no change")
ax.legend(handles=[Patch(facecolor="lightgray", label="No data (no value in 2013 or 2023)")],
          loc="lower left", frameon=False, fontsize=9)
plt.savefig("../figures/fig3_change_2013_2023_diverging.svg", format="svg", bbox_inches="tight")
print("Saved figures/fig3_change_2013_2023_diverging.svg")

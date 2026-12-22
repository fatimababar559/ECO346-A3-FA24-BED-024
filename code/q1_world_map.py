"""
q1_world_map.py - Question 1: from a raw World Bank file to a world map.
Run from the code/ folder:  python q1_world_map.py
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
from matplotlib.patches import Patch
from load_data import *

# ---------- Focus country (Rule 3) ----------
k, focus_iso, focus_name = get_focus_country(24)   # FA24-BED-024 -> N = 24
print("Focus country: k =", k, "|", focus_iso, "|", focus_name)

# ---------- Q1.1 Read, reshape, remove aggregates ----------
raw = pd.read_csv(REMIT_URL, skiprows=4)
meta = pd.read_csv(META_URL)
print("\nQ1.1 raw rows:", len(raw), "| metadata rows:", len(meta))

# Check the join: indicator=True adds a column telling us where each row came from
check = raw.merge(meta, on="Country Code", how="left", indicator=True)
print(check["_merge"].value_counts().to_string())
print("Raw rows with NO metadata match:", check.loc[check["_merge"] == "left_only", "Country Code"].tolist())

long = get_remittances_long()
n_economies = long["Country Code"].nunique()
v2023 = long[(long["year"] == 2023) & long["remit"].notna()]
print("Economies remaining after removing aggregates:", n_economies)
print("Economies with a 2023 value:", len(v2023))

# ---------- Q1.2 Join 2023 values to the map on three different keys ----------
world_full = gpd.read_file(MAP_URL)                 # all 177 units, incl. Antarctica
d23 = v2023[["Country Code", "Country Name", "remit"]]
print("\nQ1.2 map units:", len(world_full))
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    j = world_full.merge(d23, left_on=key, right_on="Country Code", how="left")
    print(f"  key {key:10s} -> map units with a value: {j['remit'].notna().sum()}"
          f"   (units whose key is -99: {(world_full[key] == '-99').sum()})")

# ---------- Q1.3 Anti-joins with the best key (ISO_A3_EH) ----------
best = "ISO_A3_EH"
j = world_full.merge(d23, left_on=best, right_on="Country Code", how="left")
print("\nQ1.3 anti-join 1: map units WITHOUT a value:", j["remit"].isna().sum())
print(j.loc[j["remit"].isna(), ["ADMIN", "ISO_A3_EH", "ADM0_A3"]].to_string(index=False))

anti2 = d23[~d23["Country Code"].isin(world_full[best])]
print("\nQ1.3 anti-join 2: WB economies WITH a 2023 value but no map unit:", len(anti2))
print(anti2[["Country Code", "Country Name"]].to_string(index=False))

# Recode: Kosovo is "-99" in ISO_A3_EH but its ADM0_A3 is KOS; the World Bank uses XKX
world_full["key"] = world_full[best]
world_full.loc[world_full["ADMIN"] == "Kosovo", "key"] = "XKX"
final = world_full.merge(d23, left_on="key", right_on="Country Code", how="left")
print("\nAfter recoding Kosovo -> XKX, map units with a value:", final["remit"].notna().sum())

# ---------- Q1.4 Focus country ----------
fc = final[final["key"] == focus_iso]
if len(fc) == 0:
    print(f"\nQ1.4 {focus_name}: no map unit after the join")
else:
    val = fc["remit"].iloc[0]
    print(f"\nQ1.4 {focus_name} ({focus_iso}): has a map unit: ADMIN = {fc['ADMIN'].iloc[0]}; 2023 value =",
          "no value" if pd.isna(val) else round(val, 2))
wb_row = long[(long["Country Code"] == focus_iso) & (long["year"] == 2023)]
print("   value in the cleaned World Bank data:", wb_row["remit"].iloc[0])

# ---------- Q1.5 Map in Equal Earth, no Antarctica, sequential palette ----------
final = final[final["ADMIN"] != "Antarctica"].to_crs("EPSG:8857")     # Equal Earth
cmap = plt.get_cmap("YlGnBu", len(BREAKS) - 1)                        # sequential palette
norm = BoundaryNorm(BREAKS, cmap.N)

fig, ax = plt.subplots(figsize=(11, 6))
final[final["remit"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.3)
final[final["remit"].notna()].plot(ax=ax, column="remit", cmap=cmap, norm=norm,
                                   edgecolor="white", linewidth=0.3)
ax.set_axis_off()
ax.set_title("Personal remittances received, 2023 (% of GDP)\n"
             f"Source: {SOURCE}. Projection: Equal Earth (EPSG:8857)", fontsize=11)

# Legend built by hand: one patch per class + one gray patch for "No data"
labels = [f"{BREAKS[i]}-{BREAKS[i+1]}" for i in range(len(BREAKS) - 1)]
handles = [Patch(facecolor=cmap(i), label=l) for i, l in enumerate(labels)]
handles.append(Patch(facecolor="lightgray", label="No data"))
ax.legend(handles=handles, title="% of GDP", loc="lower left", frameon=False, fontsize=9)

plt.savefig("../figures/fig1_remittances_2023_equal_earth.svg", format="svg", bbox_inches="tight")
print("\nSaved figures/fig1_remittances_2023_equal_earth.svg")

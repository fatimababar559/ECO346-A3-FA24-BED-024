# ECO346 Assignment 3 (Fall 2026, Section B)

**Student:** Fatima Babar | **Registration number:** FA24-BED-024
**Language:** Python (pandas, geopandas, matplotlib)
**Focus country:** k = ((24 − 1) mod 217) + 1 = 24 → 24th row of `countries.csv` = **Belize (BLZ)**

All data is read directly from the course repository (`https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/...`). There are no local copies.

## How to run

```
pip install pandas geopandas matplotlib pyogrio
cd code
python q1_world_map.py
python q2_projections.py
python q3_change.py
python q4_bonus_dorling.py
```

| File | What it does |
|---|---|
| `code/load_data.py` | Shared helpers: repo links, focus country, cleaned remittance data, world map |
| `code/q1_world_map.py` | Q1: clean the World Bank file, three joins, anti-joins, Kosovo recode, focus country, Equal Earth map |
| `code/q2_projections.py` | Q2: continent area shares in two projections, side-by-side map |
| `code/q3_change.py` | Q3: change 2013 to 2023, diverging map |
| `code/q4_bonus_dorling.py` | Bonus: Dorling cartogram (algorithm written by hand) |
| `figures/*.svg` | The four figures |

---

## Question 1: From a raw World Bank file to a world map

![Figure 1](figures/fig1_remittances_2023_equal_earth.svg)

*Figure 1. Class breaks are left-inclusive, so "0-1" means 0 ≤ x < 1.*

### Q1.1 Numbers

| Item | Value |
|---|---|
| Rows in raw remittance file | 266 |
| Rows in metadata file | 265 |
| Raw rows matched to metadata | 265 (the one unmatched row is `INX`, "Not classified", which has no Region) |
| **Economies remaining after removing aggregates** | **217** |
| **Economies with a 2023 value** | **174** |

### Q1.2 Joining 2023 values to the 177 map units

| Key | Map units that receive a value | Map units whose key is "-99" |
|---|---|---|
| `ISO_A3` | **141** | 5 |
| `ISO_A3_EH` (best) | **143** | 3 |
| `ADM0_A3` | **142** | 0 |

### Q1.3 Anti-joins (key `ISO_A3_EH`)

- Anti-join 1: 34 map units have no value (this count includes Antarctica and Kosovo).
- Anti-join 2: 31 World Bank economies with a 2023 value have no map unit. Most are small (Aruba, Malta, Tonga, Maldives and so on). One is **Kosovo (XKX)**.
- **The recoded unit is Kosovo.** Its `ISO_A3_EH` is "-99", its `ADM0_A3` is "KOS", and the World Bank code is "XKX". I set its key to "XKX".
- **Final number of map units with a value: 144.**
- Of the 32 map units (Antarctica left out) that are still without a value, 26 have a World Bank code but a blank 2023 value (for example Cuba, Iran, Syria, Myanmar), and 6 have no World Bank economy at all (Western Sahara, Falkland Islands, French Southern and Antarctic Lands, Taiwan, Northern Cyprus, Somaliland).

**Written answer, max 80 words: why ISO_A3 misses two large countries, and why many map units still have no value.**

*Idea:* ISO_A3 holds "-99" for France and Norway, so they cannot match. ISO_A3_EH holds their real codes. Key numbers: 141 vs 143, the two units are France and Norway. Remaining gaps: the World Bank has a blank 2023 value for 26 units, and 6 units are not World Bank economies. 30 of the 31 World Bank economies without a map unit are too small to appear on a 1:110m map (the 31st is Kosovo, which the recode fixes).

*Your answer (own words, max 80 words):*

> 

### Q1.4 Focus country: Belize

- Belize has a map unit after the join (`ADMIN` = Belize, key BLZ).
- Its 2023 value is **3.88 % of GDP** (3.8765 before rounding).

### Q1.5 Map

Figure 1 above: Equal Earth (EPSG:8857), Antarctica left out, sequential YlGnBu palette in six classes, gray "No data".

---

## Question 2: Projections change what a map says

### Q2.1 Continent share of total area (Antarctica left out), one decimal place

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) | Difference (pp) |
|---|---|---|---|
| Africa | 10.2 % | 22.2 % | −11.9 |
| Asia | 14.4 % | 23.1 % | −8.8 |
| Europe | 31.1 % | 17.1 % | +14.0 |
| North America | 34.6 % | 18.1 % | +16.5 |
| Oceania | 3.3 % | 6.3 % | −3.0 |
| Seven seas (open ocean) | 0.0 % | 0.0 % | 0.0 |
| South America | 6.4 % | 13.2 % | −6.8 |
| **Total** | 100.0 % | 100.0 % | |

### Q2.2 Both projections side by side

![Figure 2](figures/fig2_mercator_vs_equal_earth.svg)

### Q2.3 Written answer (max 100 words): which projection should a choropleth use, and why?

*Idea:* A choropleth makes the reader judge how much of the map a colour covers, so area must be honest. Web Mercator stretches land far from the equator. Key numbers: Africa 10.2 % (Mercator) vs 22.2 % (Equal Earth); Europe 31.1 % vs 17.1 %. In Mercator, Europe looks bigger than Africa, which is false.

*Your answer (own words, max 100 words):*

> 

---

## Question 3: Mapping change

![Figure 3](figures/fig3_change_2013_2023_diverging.svg)

### Q3.1 Numbers (change = 2023 value minus 2013 value, percentage points of GDP)

| Item | Value |
|---|---|
| Economies with a value in both years (World Bank data) | 167 |
| **Map units with a change** | **141** |
| **Map units with a fall (change < 0)** | **57** |
| Map units with a rise | 84 |
| **Largest rise** | **Nicaragua, +16.34 pp** (9.85 → 26.18) |
| **Largest fall** | **Armenia, −13.32 pp** (19.71 → 6.40) |
| **Belize (focus country)** | 3.66 → 3.88, change **+0.22 pp** |

Next largest rises: Gambia +13.63, Honduras +9.36, Guatemala +9.15, Lebanon +8.92. Next largest falls: Kyrgyzstan −12.20, Moldova −11.04, Tajikistan −5.92, Jordan −5.08.

### Q3.2 Map

Figure 3 above: RdBu diverging palette (red = fall, blue = rise), limits set to −16.34 … +16.34 so the white midpoint is exactly 0 and both sides have the same length. Gray = no value in 2013 or 2023.

### Q3.3 Written answer (max 80 words): why the midpoint must be zero, and what happens if the two sides are not the same length

*Idea:* Zero is the dividing line between a rise and a fall, so the neutral colour must mean "no change". If one side of the scale is longer, the same size of change gets a different colour depending on its sign, and the white point moves away from zero. Key numbers: the scale here runs ±16.34 (Nicaragua is the largest absolute change).

*Your answer (own words, max 80 words):*

> 

---

## Bonus: Dorling cartogram

![Figure 4](figures/fig4_dorling_cartogram.svg)

- 170 map units have a 2023 population and are drawn as circles. 144 have a remittance value and 26 are gray.
- Circle area is proportional to 2023 population.
- Largest circles: India (1,438 m people, 3.40 % of GDP), China (1,411 m, 0.12 %), United States (337 m, 0.03 %), Indonesia (281 m, 1.06 %), Pakistan (248 m, 7.88 %), Nigeria (228 m, 4.01 %).

**Written answer, max 80 words: what the cartogram shows that the Question 1 map hides.**

*Idea:* On the Q1 map large land areas with low remittances dominate, and tiny high-remittance countries are almost invisible. A population-sized circle shows how many people live in each colour class.

*Your answer (own words, max 80 words):*

> 

---

## Data sources

- World Bank, World Development Indicators: Personal remittances received (% of GDP), `BX.TRF.PWKR.DT.GD.ZS` (raw file and metadata file from the course repository)
- Natural Earth 1:110m country boundaries (`world_ne110.gpkg`, course repository)
- `countries.csv` and `wdi_multi.csv` (course repository)
# ECO346-A3-FA24-BED-024

"""
load_data.py - shared helpers used by every script in this project.
All data is read straight from the course repository URLs (no local copies).
"""
import pandas as pd
import geopandas as gpd

# Base link of the course repository (Rule 2 of the assignment)
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
WB = BASE + "external/wb_remittances_raw/"
REMIT_URL = WB + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
META_URL = WB + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
MAP_URL = BASE + "geo/world_ne110.gpkg"
COUNTRIES_URL = BASE + "countries.csv"
WDI_URL = BASE + "wdi_multi.csv"

# Source text used in every map title
SOURCE = "World Bank WDI (BX.TRF.PWKR.DT.GD.ZS); map: Natural Earth 1:110m"

# Class breaks (% of GDP) for the remittance maps
BREAKS = [0, 1, 2, 5, 10, 20, 50]


def get_focus_country(reg_last3=24):
    """Focus country: k = ((N - 1) mod 217) + 1, then take the k-th row of countries.csv."""
    countries = pd.read_csv(COUNTRIES_URL)
    k = ((reg_last3 - 1) % 217) + 1
    row = countries.iloc[k - 1]          # k is 1-based, pandas rows are 0-based
    return k, row["iso3"], row["country"]


def get_remittances_long():
    """Read the raw World Bank file and return one row per country-year (no aggregates)."""
    # The file has 4 lines of notes above the column names -> skiprows=4
    raw = pd.read_csv(REMIT_URL, skiprows=4)
    raw = raw.drop(columns=["Unnamed: 70"])      # empty column made by the trailing comma

    # Reshape: one column per year -> one row per country-year
    year_cols = [c for c in raw.columns if c.isdigit()]
    long = raw.melt(
        id_vars=["Country Name", "Country Code"],
        value_vars=year_cols,
        var_name="year",
        value_name="remit",
    )
    long["year"] = long["year"].astype(int)

    # Join the metadata (region, income group). Aggregates have no Region.
    meta = pd.read_csv(META_URL)[["Country Code", "Region", "IncomeGroup"]]
    long = long.merge(meta, on="Country Code", how="left")
    long = long[long["Region"].notna()].copy()    # keep real economies only
    return long


def get_world_map():
    """Read the world map (177 map units) and drop Antarctica."""
    world = gpd.read_file(MAP_URL)
    return world[world["ADMIN"] != "Antarctica"].copy()

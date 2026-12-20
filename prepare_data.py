"""Download Our World in Data's energy dataset and save the small subsets used in this analysis.

Run:  python prepare_data.py
Source: https://github.com/owid/energy-data (CC BY 4.0)
"""

from pathlib import Path

import pandas as pd

SOURCE_URL = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"
START_YEAR, END_YEAR, COMPARE_YEAR = 2000, 2024, 2014
TOP_N = 20
SOUTH_ASIA = ["Bangladesh", "India", "Pakistan", "Sri Lanka", "Nepal"]

COLUMNS = [
    "country", "iso_code", "year", "electricity_generation",
    "renewables_share_elec", "solar_share_elec", "wind_share_elec", "hydro_share_elec",
    "nuclear_share_elec", "coal_share_elec", "gas_share_elec", "oil_share_elec",
    "fossil_share_elec", "low_carbon_share_elec",
]


def main(source=SOURCE_URL):
    raw = pd.read_csv(source, usecols=COLUMNS)
    Path("data").mkdir(exist_ok=True)

    world = raw[(raw.country == "World") & raw.year.between(START_YEAR, END_YEAR)]
    world = world.drop(columns=["iso_code"]).sort_values("year")
    world.to_csv("data/world_2000_2024.csv", index=False)

    # Real countries only (OWID aggregates have codes starting with OWID_ or no code)
    countries = raw[raw.iso_code.notna() & ~raw.iso_code.str.startswith("OWID")]
    latest = countries[countries.year == END_YEAR].dropna(subset=["electricity_generation"])
    top = latest.nlargest(TOP_N, "electricity_generation").country.tolist()
    selected = top + [c for c in SOUTH_ASIA if c not in top]

    subset = countries[countries.country.isin(selected) & countries.year.isin([COMPARE_YEAR, END_YEAR])]
    subset = subset.assign(top_generator=subset.country.isin(top))
    subset.sort_values(["country", "year"]).to_csv("data/countries_2014_2024.csv", index=False)

    print(f"World rows: {len(world)}")
    print(f"Countries: {len(selected)} ({TOP_N} largest generators + South Asia)")


if __name__ == "__main__":
    main()

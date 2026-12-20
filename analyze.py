"""Analyze the electricity subsets in data/ and write REPORT.md.

Run:  python analyze.py
Needs pandas.  Charts use Mermaid, which GitHub renders directly.
"""

from pathlib import Path

import pandas as pd

START, COMPARE, END = 2000, 2014, 2024


def fmt(x, digits=1):
    return f"{x:.{digits}f}"


def mermaid(kind, title, x_labels, values, y_max, y_label):
    return "\n".join([
        "```mermaid",
        "xychart-beta",
        f'    title "{title}"',
        "    x-axis [" + ", ".join(f'"{l}"' for l in x_labels) + "]",
        f'    y-axis "{y_label}" 0 --> {y_max}',
        f"    {kind} [" + ", ".join(fmt(v) for v in values) + "]",
        "```",
    ])


def world_section(world):
    w = world.set_index("year")
    w["solar_wind_share"] = w.solar_share_elec + w.wind_share_elec
    years = list(range(START, END + 1, 4)) + ([END] if END % 4 else [])
    years = sorted(set(years))

    first, last = w.loc[START], w.loc[END]
    growth = last.electricity_generation / first.electricity_generation - 1

    findings = [
        f"World renewable share of electricity rose from **{fmt(first.renewables_share_elec)}% in {START} "
        f"to {fmt(last.renewables_share_elec)}% in {END}**, while total generation grew {growth:.0%}.",
        f"Almost all of that rise came from **solar and wind**, which went from {fmt(first.solar_wind_share)}% "
        f"to {fmt(last.solar_wind_share)}% of global electricity. Hydro's share actually fell "
        f"({fmt(first.hydro_share_elec)}% to {fmt(last.hydro_share_elec)}%).",
        f"**Coal is still the largest single source** at {fmt(last.coal_share_elec)}% "
        f"(down from {fmt(first.coal_share_elec)}%), and fossil fuels together still made "
        f"{fmt(last.fossil_share_elec)}% of the world's electricity in {END}.",
    ]

    lines = ["## 1. The global picture", ""]
    lines += ["| Year | Renewables % | Solar + wind % | Hydro % | Coal % | All fossil % |",
              "|------|--------------|----------------|---------|--------|--------------|"]
    for y in years:
        r = w.loc[y]
        lines.append(f"| {y} | {fmt(r.renewables_share_elec)} | {fmt(r.solar_wind_share)} | "
                     f"{fmt(r.hydro_share_elec)} | {fmt(r.coal_share_elec)} | {fmt(r.fossil_share_elec)} |")
    lines.append("")
    all_years = list(range(START, END + 1))
    lines.append(mermaid("line", "World: solar + wind share of electricity (%)",
                         [str(y) for y in all_years], [w.loc[y].solar_wind_share for y in all_years], 20, "%"))
    lines.append("")
    lines.append(mermaid("line", "World: coal share of electricity (%)",
                         [str(y) for y in all_years], [w.loc[y].coal_share_elec for y in all_years], 50, "%"))
    lines.append("")
    return findings, lines


def country_change(countries):
    early = countries[countries.year == COMPARE].set_index("country")
    late = countries[countries.year == END].set_index("country")
    df = pd.DataFrame({
        "generation_twh": late.electricity_generation,
        "renew_early": early.renewables_share_elec,
        "renew_late": late.renewables_share_elec,
        "sw_early": early.solar_share_elec + early.wind_share_elec,
        "sw_late": late.solar_share_elec + late.wind_share_elec,
        "coal_early": early.coal_share_elec,
        "coal_late": late.coal_share_elec,
        "gas_late": late.gas_share_elec,
        "top": late.top_generator,
    })
    df["renew_change"] = df.renew_late - df.renew_early
    df["sw_change"] = df.sw_late - df.sw_early
    df["coal_change"] = df.coal_late - df.coal_early
    return df


def top_generators_section(df):
    top = df[df.top].sort_values("sw_change", ascending=False)
    fastest = top.head(3)
    slowest = top.tail(3)
    coal_heavy = top[top.coal_late > 50].sort_values("coal_late", ascending=False)

    findings = [
        "Among the 20 largest electricity producers, the **fastest solar and wind growth** from "
        f"{COMPARE} to {END} was in "
        + ", ".join(f"**{c}** (+{fmt(r.sw_change)} points)" for c, r in fastest.iterrows()) + ".",
        "The **slowest** were "
        + ", ".join(f"{c} (+{fmt(r.sw_change)})" for c, r in slowest.iterrows())
        + ". All three still rely mainly on fossil fuels (Russia also on hydro and nuclear).",
        f"{len(coal_heavy)} of the 20 still got more than half their electricity from coal in {END}: "
        + ", ".join(f"{c} ({fmt(r.coal_late, 0)}%)" for c, r in coal_heavy.iterrows()) + ".",
    ]

    lines = [f"## 2. The 20 largest electricity producers, {COMPARE} vs {END}", "",
             "Ranked by the change in solar + wind share (percentage points).", "",
             "| Country | Generation (TWh) | Solar + wind % | Change | Renewables % | Coal % |",
             "|---------|------------------|----------------|--------|--------------|--------|"]
    for c, r in top.iterrows():
        lines.append(f"| {c} | {r.generation_twh:,.0f} | {fmt(r.sw_early)} → {fmt(r.sw_late)} | "
                     f"+{fmt(r.sw_change)} | {fmt(r.renew_late)} | {fmt(r.coal_late)} |")
    lines.append("")
    lines.append(mermaid("bar", f"Change in solar + wind share, {COMPARE}-{END} (points)",
                         top.index.tolist(), top.sw_change.tolist(), 40, "Points"))
    lines.append("")
    return findings, lines


def south_asia_section(df):
    sa = df.loc[["Bangladesh", "India", "Pakistan", "Sri Lanka", "Nepal"]]
    bd = sa.loc["Bangladesh"]
    findings = [
        f"In South Asia, **Bangladesh has the lowest renewable share** ({fmt(bd.renew_late)}% in {END}, "
        f"from {fmt(bd.renew_early)}% in {COMPARE}). About {fmt(bd.gas_late, 0)}% of its electricity comes from gas "
        f"and its coal share rose from {fmt(bd.coal_early)}% to {fmt(bd.coal_late)}%.",
        f"**Pakistan** grew solar and wind from {fmt(sa.loc['Pakistan'].sw_early)}% to "
        f"{fmt(sa.loc['Pakistan'].sw_late)}%, a bigger jump than the world as a whole, while **Nepal** runs almost entirely on hydropower.",
    ]
    lines = ["## 3. South Asia", "",
             "| Country | Renewables % | Solar + wind % | Coal % | Gas % |",
             "|---------|--------------|----------------|--------|-------|"]
    for c, r in sa.iterrows():
        gas = "n/a" if pd.isna(r.gas_late) else fmt(r.gas_late)
        lines.append(f"| {c} | {fmt(r.renew_early)} → {fmt(r.renew_late)} | {fmt(r.sw_early)} → {fmt(r.sw_late)} | "
                     f"{fmt(r.coal_early)} → {fmt(r.coal_late)} | {gas} |")
    lines.append("")
    lines.append(f"Values show {COMPARE} → {END}; gas share is for {END}.")
    lines.append("")
    return findings, lines


def main():
    world = pd.read_csv("data/world_2000_2024.csv")
    countries = pd.read_csv("data/countries_2014_2024.csv")
    df = country_change(countries)

    f1, s1 = world_section(world)
    f2, s2 = top_generators_section(df)
    f3, s3 = south_asia_section(df)

    lines = ["# Report: The Global Electricity Transition, 2000-2024", "",
             "Generated by `analyze.py`. Data: Our World in Data energy dataset (based on Ember and the Energy Institute), CC BY 4.0.", "",
             "## Key findings", ""]
    lines += [f"- {f}" for f in f1 + f2 + f3]
    lines += [""] + s1 + s2 + s3
    lines += ["## Notes", "",
              f"- Shares are percentages of each country's electricity generation, not total energy use.",
              f"- {END} is used as the end year because it is the latest year with data for nearly all countries.",
              "- \"Renewables\" includes hydro, solar, wind, bioenergy and other renewables; nuclear is low-carbon but not renewable.", ""]
    report = "\n".join(lines)
    Path("REPORT.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()

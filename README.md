# The Global Electricity Transition, 2000-2024

A data analysis project looking at how the world's electricity mix has changed over 25 years: how fast solar and wind are growing, which large economies are moving fastest, who still depends on coal, and where South Asia stands.

Built in Python with pandas, using Our World in Data's public energy dataset.

## Questions

1. How much has the world's electricity mix actually changed since 2000?
2. Among the 20 largest electricity producers, who has added solar and wind the fastest in the last ten years?
3. Which major economies still depend most on coal?
4. How does South Asia compare, and where is Bangladesh?

## Key findings

- The world's renewable share of electricity rose from **18.7% (2000) to 31.9% (2024)**, while total generation roughly doubled.
- **Solar and wind drove almost all of the growth**, from 0.2% to 15.0% of global electricity. Hydro's share actually dropped.
- **Coal is still the single largest source** of the world's electricity (34.1%), and fossil fuels together still supply 59%.
- **Germany, the UK and Australia** added solar and wind the fastest among the top 20 producers (+28, +24 and +24 percentage points since 2014).
- **India, Indonesia, China and Vietnam** still get more than half their electricity from coal.
- **Bangladesh has the lowest renewable share in South Asia (1.9%)**. It relies on gas for about two thirds of its power, and its coal share grew from 2% to 20% in ten years. Pakistan, by contrast, went from 1% to 14% solar and wind.

Full tables and charts: **[REPORT.md](REPORT.md)**

## Files

| File | Description |
|------|-------------|
| [prepare_data.py](prepare_data.py) | Downloads the source dataset and saves the subsets used here |
| [analyze.py](analyze.py) | Calculates the results and writes REPORT.md |
| [REPORT.md](REPORT.md) | Findings, tables and charts |
| [data/world_2000_2024.csv](data/world_2000_2024.csv) | World electricity mix by year |
| [data/countries_2014_2024.csv](data/countries_2014_2024.csv) | 20 largest producers plus South Asia, 2014 and 2024 |

## How to run

```bash
pip install pandas
python prepare_data.py   # optional: re-downloads the latest data
python analyze.py        # writes REPORT.md
```

A GitHub Actions workflow re-runs the analysis whenever the code or data changes, so REPORT.md always matches the data.

## Method

- **Source:** [Our World in Data energy dataset](https://github.com/owid/energy-data), which compiles Ember and Energy Institute data. CC BY 4.0.
- **Measure:** share of each country's electricity generation by source. This is electricity only, not total energy use (transport and heating are not included).
- **Time frame:** 2000-2024 for the world trend; 2014 vs 2024 for country comparisons. 2024 is the latest year with data for nearly every country.
- **Country selection:** the 20 largest electricity producers in 2024, plus Bangladesh, India, Pakistan, Sri Lanka and Nepal for the South Asia section.
- **Definitions:** "renewables" covers hydro, solar, wind, bioenergy and other renewables. Nuclear is counted as low-carbon but not renewable.

## Limitations

- Percentage-point changes favor countries that started low; a country already at 40% solar and wind has less room to grow.
- Share of generation does not show total emissions or cost.
- Recent years may be revised as source data is updated.

---

Bipon Barua · Data Analytics · [GitHub](https://github.com/biponbarua)

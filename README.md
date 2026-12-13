# solarcurve

Probabilistic forecasts of solar module and lithium-ion battery cell prices with Wright's law, tested by hindcasting from every past year and compared with Moore's law.

The method follows Way, Ives, Mealy & Farmer (2022), "Empirically grounded technology forecasts and the energy transition" (Joule 6(9)), which forecasts energy technology costs with a stochastic version of Wright's law, and the forecast error model of Lafond et al. (2018). The question here is simple: how well would those forecasts have done on the data we have today, including the 2022 battery price rise and the 2023-2024 module price crash?

Background reading and the scope of the project are in [notes/literature.md](notes/literature.md). Data checks are in [notes/data.md](notes/data.md).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python scripts/download_data.py     # fetch and cache the OWID files in data/raw
python scripts/run_hindcast.py      # hindcast tables and figures
python scripts/run_start_year.py    # learning rate by start year
python scripts/run_outlook.py       # fan charts to 2035
pytest
```

Everything is written in Python (pandas, numpy, scipy, matplotlib). The work is reading a few csv files, small regressions and charts, and these libraries keep the code short and easy to read.

## Model

Wright's law says cost falls by a fixed share every time cumulative production Q doubles:

    ln C_t = ln C_0 - b ln Q_t + e_t,     learning rate = 1 - 2^(-b)

Moore's law says cost falls at a fixed rate per year:

    ln C_t - ln C_{t-1} = mu + n_t

**Learning rates** are reported from the levels regression above, because that is the number most papers quote.

**Forecasts** use Wright's law in yearly changes, as in Lafond et al. (2018) and Way et al. (2022):

    dlnC_t = -b dlnQ_t + u_t + rho u_{t-1}

fitted by least squares through the origin. Fitting in levels gives strongly autocorrelated residuals (a spurious regression), which is why the forecasts use changes.

**Forecast intervals** come from the Lafond et al. (2018) error variance for this model (their eq. 20). It adds the noise that builds up over the horizon to the error from estimating b, and uses a Student t with m - 1 degrees of freedom. rho = 0.19 for every technology, as in Way et al. Moore's law is the same formula with every dlnQ equal to 1, and the tests check that it reproduces the Farmer & Lafond (2016) closed form exactly.

**Hindcast.** From every origin year, fit on the data up to that year and forecast every later year we have. Three forecasts per origin:

- *Wright, actual production*: uses the cumulative production that really happened. This is the usual hindcast, and it gives Wright information a forecaster would not have had.
- *Wright, trend production*: continues the average growth of Q over the fit window. This is the fair comparison with Moore.
- *Moore*: the time trend.

The main run fits on every year up to the origin ("expanding"). A rolling window of 6 years (5 yearly changes, the Lafond et al. default) is run as a check.

## Data

| Series | OWID chart | Years used | Units |
|---|---|---|---|
| Solar module price | `solar-pv-prices` | 2001-2025 | US$ per W, constant 2025 dollars |
| Installed solar capacity, World | `installed-solar-pv-capacity` | 2000-2024 | GW, cumulative |
| Lithium-ion cell price | `price-of-lithium-ion-battery-cells` | 1995-2024 | US$ per kWh, constant 2024 dollars |
| Cumulative lithium-ion production | `battery-price-vs-cumulative-production` | 1994-2023 | GWh |

- Q for year t is the cumulative stock at the end of year t-1.
- Solar Q is cumulative installed capacity, a proxy for cumulative module production. It starts in 2000, so the solar analysis starts in 2001.
- **Batteries are cells, not packs.** OWID has no pack price series and BloombergNEF pack data are proprietary. Way et al. also based their battery forecasts on consumer cells.
- The battery analysis starts in 1995. In 1992-1994 cumulative production grows 9 to 13 times a year from almost nothing, and those three years drag the first-difference learning rate down to 8%. See [notes/data.md](notes/data.md).
- Data were downloaded on 2026-12-13. OWID revises and re-deflates these series every year, so the download date is saved in `data/raw/*.meta.json`.

## Results

### Learning rates

| | Solar 2001-2025 | Battery 1995-2024 |
|---|---|---|
| Learning rate, levels fit | 29.9% | 26.0% |
| Learning rate, first differences | 31.9% | 18.2% |
| Moore's law, change per year | -15.2% | -14.1% |

The learning rate depends a lot on the first year of the sample ([table](results/tables/solar_learning_rate_by_start.csv), [figure](results/figures/solar_learning_rate_by_start.png)). For solar it rises from 30% (start 2001) to 36% (2010) and 48% (2018), because the 2023-2024 crash weighs more in short samples. For batteries the levels fit gives 19.5% from 1992, close to the 20% of Ziegler & Trancik (2021), then 26% from 1995, a peak of 34% for starts around 2012, and 21% from 2017.

For solar, b times the average growth of ln Q (0.170 a year) almost equals the Moore drift (0.165 a year): Sahal's identity holds and the two laws say nearly the same thing. For batteries it does not (0.111 against 0.151), because production growth slowed a lot after the 1990s while the price kept falling at a steady rate.

### How forecast error grows with horizon

RMSE of the log price forecast, expanding window ([solar figure](results/figures/solar_expanding_error.png), [battery figure](results/figures/battery_expanding_error.png)):

| Horizon | Solar Moore | Solar Wright actual Q | Solar Wright trend Q | Battery Moore | Battery Wright actual Q | Battery Wright trend Q |
|---|---|---|---|---|---|---|
| 1 year | 0.23 | 0.21 | 0.22 | 0.13 | 0.14 | 0.13 |
| 5 years | 0.69 | 0.66 | 0.71 | 0.47 | 0.47 | 0.37 |
| 10 years | 1.14 | 1.15 | 1.19 | 0.79 | 0.75 | 0.48 |

An error of 0.69 in log price means the forecast was off by a factor of about 2.

- **Wright and Moore are close.** For solar the three forecasts are within a few percent of each other at every horizon, as Nagy et al. (2013) and Lafond et al. (2018) found for most technologies. For batteries, Wright with trend production is the most accurate with the expanding window. With the 6-year rolling window the three are close up to 5 years, and Wright with actual production is best at 10 years (0.75 against 1.00 to 1.05).
- **Solar errors grow faster than the error model expects.** At 5 and 10 years the actual RMSE is about 1.5 to 1.8 times the predicted standard deviation. Battery errors are closer to the predicted spread.

### Do the intervals hold?

Share of outcomes inside the interval, expanding window ([solar figure](results/figures/solar_expanding_coverage.png), [battery figure](results/figures/battery_expanding_coverage.png)):

| Horizon | Interval | Solar Moore | Solar Wright actual Q | Battery Moore | Battery Wright actual Q | Battery Wright trend Q |
|---|---|---|---|---|---|---|
| 5 years | 80% | 0.67 | 0.60 | 0.50 | 0.70 | 0.85 |
| 5 years | 95% | 0.87 | 0.87 | 0.90 | 0.80 | 1.00 |
| 10 years | 80% | 0.70 | 0.50 | 0.67 | 0.47 | 1.00 |
| 10 years | 95% | 0.70 | 0.80 | 0.87 | 0.93 | 1.00 |

- **Solar intervals are too narrow, and the large misses are on the cheap side.** No solar outcome ever fell above a 95% interval; the misses outside it were all prices lower than forecast. (A few outcomes did land above the narrower 80% interval.) Module prices fell faster than any of the models expected, the opposite of the "slightly slower than predicted" pattern Farmer & Lafond (2016) found on older data.
- **Battery misses go both ways.** Moore's misses are mostly too low: 10-13% of outcomes at 5-10 years were above its 95% interval, because early fits saw a faster decline than came later. Wright with actual production misses on the cheap side, like solar.
- **Wright with trend production over-covers for batteries.** Fitting on the whole history carries the very fast production growth of the late 1990s into the forecast, which inflates its interval. Its median is still the best of the three.

### Forecasts to 2035

Fitted on all the data, with three paths ([solar](results/figures/solar_outlook_2035.png), [battery](results/figures/battery_outlook_2035.png), [tables](results/tables/)): Wright with Q growing at its average rate of the last five years (26% a year for solar, 35% for batteries), Wright with half that growth, and Moore. For solar the first step uses the end-2025 capacity OWID already reports (Q up 24% in 2025).

| | 2030 median | 2035 median | 2035, 80% interval |
|---|---|---|---|
| Solar, Wright, Q +26%/yr | $0.063/W | $0.033/W | $0.012 to $0.087 |
| Solar, Wright, Q +13%/yr | $0.081/W | $0.059/W | $0.024 to $0.147 |
| Solar, Moore | $0.053/W | $0.023/W | $0.007 to $0.073 |
| Battery cells, Wright, Q +35%/yr | $46/kWh | $30/kWh | $14 to $64 |
| Battery cells, Wright, Q +17%/yr | $60/kWh | $48/kWh | $24 to $99 |
| Battery cells, Moore | $31/kWh | $15/kWh | $7 to $30 |

The last observed prices are $0.120/W (2025) and $78/kWh (2024). Read these as what the fitted models imply, not as predictions: the hindcast shows the solar intervals have been too narrow at long horizons, and the 2024-2025 module price is widely seen as an oversupply price rather than a cost.

## Caveats

- Hindcasts use today's revised data, not the data a forecaster had at each origin.
- Forecasts from neighbouring origins overlap, so the number of independent outcomes is much smaller than the number of forecasts. Long horizons rest on few origins (10 for solar at 10 years).
- Price is not cost. The two recent shocks, the 2022 cell price rise and the 2024 module crash, are widely attributed to raw material prices and to manufacturing overcapacity rather than to changes in production cost. A learning curve fitted to prices absorbs them as noise.
- rho = 0.19 is a pooled value from Lafond et al. (2018), not an estimate for these two series.
- Module prices since 2010 are European market benchmarks, and the source changes in 2004, 2010 and 2020 (see [notes/data.md](notes/data.md)).

## Layout

```
scripts/download_data.py   fetch and cache the OWID files
scripts/run_hindcast.py    hindcast tables and figures
scripts/run_start_year.py  learning rate by start year
scripts/run_outlook.py     fan charts to 2035
solarcurve/data.py         load OWID files, join price with Q
solarcurve/models.py       Wright (levels and first differences) and Moore fits
solarcurve/forecast.py     forecast error variance and intervals
solarcurve/hindcast.py     forecasts from every origin year
solarcurve/evaluate.py     error and coverage by horizon
solarcurve/start_year.py   learning rate by start year
solarcurve/outlook.py      forecast fans to a future year
solarcurve/plots.py        figures
```

## Sources and licences

Code: MIT, see [LICENSE](LICENSE).

Data: Our World in Data, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The cached files in `data/raw/` and every table and figure derived from them keep that licence. Underlying sources:

- Solar module prices: IRENA Renewable Power Generation Costs (2024 and 2025 reports), Nemet (2009), Farmer & Lafond (2016), compiled by Our World in Data.
- Installed solar capacity: IRENA Renewable Energy Statistics (2026), processed by Our World in Data.
- Lithium-ion cell prices and cumulative production: Rupert Way (2026), based on Ziegler & Trancik (2021), BloombergNEF and Avicenne Energy, processed by Our World in Data.

## References

- Farmer, J. D. & Lafond, F. (2016). How predictable is technological progress? Research Policy 45(3), 647-665.
- Kavlak, G., McNerney, J. & Trancik, J. E. (2018). Evaluating the causes of cost reduction in photovoltaic modules. Energy Policy 123, 700-710.
- Lafond, F., Bailey, A. G., Bakker, J. D., Rebois, D., Zadourian, R., McSharry, P. & Farmer, J. D. (2018). How well do experience curves predict technological progress? A method for making distributional forecasts. Technological Forecasting and Social Change 128, 104-117.
- Meng, J., Way, R., Verdolini, E. & Diaz Anadon, L. (2021). Comparing expert elicitation and model-based probabilistic technology cost forecasts for the energy transition. PNAS 118(27), e1917165118.
- Nagy, B., Farmer, J. D., Bui, Q. M. & Trancik, J. E. (2013). Statistical basis for predicting technological progress. PLOS ONE 8(2), e52669.
- Way, R., Ives, M. C., Mealy, P. & Farmer, J. D. (2022). Empirically grounded technology forecasts and the energy transition. Joule 6(9), 2057-2082.
- Wright, T. P. (1936). Factors affecting the cost of airplanes. Journal of the Aeronautical Sciences 3(4), 122-128.
- Ziegler, M. S. & Trancik, J. E. (2021). Re-examining rates of lithium-ion battery technology improvement and cost decline. Energy & Environmental Science 14, 1635-1651.

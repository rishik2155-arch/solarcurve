# Data notes

Checks on the raw OWID files downloaded on 2026-12-13 (see `data/raw/*.meta.json`).

## Solar module price (`solar-pv-prices`)

- World series, 1975 to 2025, constant 2025 US$ per watt. Module only, no installation or system costs.
- Four sources stitched together: Nemet (2009) for 1975-2003, Farmer & Lafond (2016) for 2004-2009, IRENA for 2010-2019 and IRENA's newer report from 2020.
- From 2010 the prices are European market benchmarks (pvXchange), not global averages. They are thin-film module prices until late 2013, a global index after that, and mainstream crystalline silicon modules from 2020.
- Big one-year moves (change in log price): 2024 -0.72 (a 51% drop, the oversupply crash), 2012 -0.62, 2009 -0.40, 2020 -0.36, 1978 -0.35. The 2020 drop coincides with the switch to the mainstream crystalline price, so part of it may be a change of source rather than a change in price.
- Average absolute log change per year: 0.15.

## Installed solar capacity (`installed-solar-pv-capacity`)

- IRENA, total installed solar capacity in GW, 2000 to 2025, by country and World. Includes concentrated solar power as well as PV; CSP is a small share.
- It is an end-of-year stock, so it is already cumulative. It is used as the proxy for cumulative production Q. Installations lag shipments, so this understates cumulative module production slightly.
- Additions grew from 131 GW in 2020 to 514 GW in 2025.

## Lithium-ion cell price and cumulative production

- `price-of-lithium-ion-battery-cells` and `battery-price-vs-cumulative-production`: Rupert Way (2026), based on Ziegler & Trancik (2021), BloombergNEF and Avicenne Energy. Prices in constant 2024 US$ per kWh, representative across chemistries.
- Price runs 1991-2024. Cumulative production (GWh) runs 1991-2023.
- Check against Ziegler & Trancik (2021): this series falls 97.2% from 1991 to 2016 and 13.0% a year on average over 1992-2016. The paper reports about 97% and 13%, so the OWID series still has their data at its core.
- Cumulative production starts from almost nothing (0.00013 GWh in 1991) and grows 9 to 13 times a year until 1994. Those early years will need care in a regression on growth rates.

## Battery packs

OWID has no pack price series. BloombergNEF pack prices are proprietary apart from the headline numbers in its press releases. This project therefore uses cell prices for the battery side. Way et al. (2022) did the same: their battery forecasts are based on consumer cells, and they note that cell and EV pack prices are now almost identical.

## Battery start year

A fit on yearly changes weights each year by the size of its change in ln Q. From 1992 the first-difference learning rate is only 7.7%, because the 1992-1994 jumps in ln Q (from 0.0001 GWh to 0.05 GWh) dwarf everything after and barely moved the price. Starting later gives 15% (1994), 18% (1995), 21% (1996) and 31% (2000). The levels fit shows the same problem as a strong curve in the residuals.

The battery analysis starts in 1995, the first year after the launch jumps. This is a judgement call and the loader takes a `start` argument to change it. Solar starts in 2001 because capacity data begin in 2000.

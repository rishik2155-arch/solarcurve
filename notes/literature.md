# Literature notes

Reading notes for solarcurve, written before any code. Numbers are taken from the papers themselves (abstracts, full text or the authors' own repository copies) unless marked otherwise.

## The core idea

Wright's law says unit cost falls by a fixed share each time cumulative production doubles:

    ln C_t = ln C_0 - b ln Q_t + e_t,   learning rate = 1 - 2^(-b)

Moore's law says cost falls at a fixed rate per year:

    ln C_t = a + mu t + e_t

If cumulative production itself grows exponentially, the two are the same law (Sahal's identity: b = -mu / g, where g is the growth rate of ln Q). That is why it is hard to tell them apart in historical data.

## Papers

**Wright (1936), "Factors affecting the cost of airplanes", J. Aeronautical Sciences 3(4).**
Airframe labour time fell by about 20% each time cumulative output doubled. This is the original experience curve. Read through secondary sources only (Wikipedia, "Experience curve effect"); the 20% figure is for labour time, not total cost.

**Nagy, Farmer, Bui & Trancik (2013), PLOS ONE 8(2) e52669.**
Hindcasts six functional forms (Moore, Wright, lagged Wright, Goddard, Sinclair-Klepper-Cohen, Nordhaus) on 62 technologies. "Wright's law produces the best forecasts, but Moore's law is not far behind." Production tends to grow exponentially, so by Sahal's identity the two laws are close. The square root of the log forecast error grows at about 2.5% per year of horizon.

**Farmer & Lafond (2016), Research Policy 45(3).**
Models log cost as a random walk with drift, y_t = y_{t-1} + mu + n_t, then as an IMA(1,1) with noise v_t + theta v_{t-1}. With a window of m differences, the forecast error variance is K^2 (tau + tau^2/m) without autocorrelation and

    sigma_v^2 [ -2 theta + (1 + 2(m-1) theta/m + theta^2) (tau + tau^2/m) ]

with it. Normalised errors follow a Student t with m - 1 degrees of freedom. Tested on 53 technologies. The pooled theta they prefer is about 0.63 (from the paper's later sections, read via a summary).

**Lafond, Bailey, Bakker, Rebois, Zadourian, McSharry & Farmer (2018), TFSC 128.**
The method this project follows. Wright's law is estimated in first differences to avoid spurious regression:

    y_t - y_{t-1} = omega (x_t - x_{t-1}) + u_t + rho u_{t-1}

with x = ln Q. omega is fitted by OLS through the origin. The forecast error variance without autocorrelation is sigma_eta^2 (tau + (sum of future X)^2 / (sum of past X^2)); with the MA(1) term there is a longer exact formula (their eq. 20). They use an estimation window of m = 5 differences by default, test on 51 technologies, and find a pooled rho of 0.19. For solar PV they report omega of about -0.38 (a learning rate of about 23%) and sigma_eta of about 0.145 (from a summary of the later sections).

**Way, Ives, Mealy & Farmer (2022), Joule 6(9). Working paper version: INET Oxford WP 2021-01.**
Applies the Lafond et al. stochastic Wright's law to solar PV, wind, batteries and electrolysers, with rho = 0.19 for all technologies "to avoid overfitting". The method was backtested on about 6,000 forecasts for 50 technologies, at horizons up to 20 years. Energy-economy models projected PV system cost declines of 2.6% a year on average for 2010-2020 (all below 6%), while actual costs fell about 15% a year. Solar, wind and batteries have fallen roughly 10% a year for decades. The working paper reports an expected net present saving of about $14 trillion for the fast transition at a 1.4% discount rate (median about $26 trillion); the Joule version revised these figures, so quote the version you cite.

**Ziegler & Trancik (2021), Energy & Environmental Science 14.**
Rebuilds the lithium-ion cell price series from 1991. Cell prices fell about 97% since 1991. Between 1992 and 2016 real prices per kWh fell 13% a year on average, with learning rates of 20% for all cells and 24% for cylindrical cells. Counting energy density as part of the service raises the improvement rates considerably. This series is the backbone of the OWID battery data.

**Kavlak, McNerney & Trancik (2018), Energy Policy 123.**
Decomposes PV module cost decline for 1980-2012. Higher module efficiency was the largest low-level cause, almost 25% of the decline; materials costs (including silicon) mattered too. Government and private R&D was the main high-level mechanism, with scale economies growing in importance after 2001 and learning by doing playing a smaller role. Policy that grew the market drove much of the decline. Lesson for this project: Wright's law is a description, not a causal model.

**Meng, Way, Verdolini & Diaz Anadon (2021), PNAS 118(27).**
Compares expert elicitations with four model-based methods (two Wright, two Moore) on six technologies against 2019 outcomes. Model-based ranges contained the 2019 values more often and their medians were closer; all methods underestimated progress for almost every technology. Elicitations gave narrower 2030 ranges, which looks like overconfidence.

## What this project adds

Way et al. validated the method on data that ends before 2020. Since then two large shocks have hit the series this project uses: lithium-ion cell prices rose in 2022, and solar module prices fell very fast in 2023-2024 because of oversupply. solarcurve re-runs the Lafond et al. hindcast on the current Our World in Data series, from every possible origin year, and asks:

1. How does forecast error grow with the horizon, for Wright and for Moore?
2. Do the 50/80/95% intervals contain the outcomes as often as they should?
3. How much does the fitted learning rate depend on the start year?
4. What do the fitted models say about costs up to 2035?

It is also a small, open, tested reimplementation. Way et al. made their code available on request rather than in a public repository.

## What fits in one day

- Data: OWID solar module prices, OWID cumulative installed solar capacity, OWID lithium-ion cell prices and cumulative cell production. OWID has no battery pack price series, so the battery side uses cell prices.
- Models: Wright in levels (to report learning rates) and in first differences (to forecast), Moore, and the Lafond et al. error model with rho = 0.19.
- Evaluation: hindcasts from every origin, error and coverage by horizon.
- Output: fan charts to 2035 under a simple production scenario (recent growth continued).

Left out: Bayesian or hierarchical pooling, two-factor curves (R&D, scale), system-level costs, and a proper production scenario model.

## Language

Python. The work is reading csv files, a few small regressions and charts, and pandas, numpy, scipy and matplotlib cover all of it with code that is easy to read.

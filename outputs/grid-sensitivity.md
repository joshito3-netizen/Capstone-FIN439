# Archived ETF grid sensitivity

Reoptimized the same saved Project 2 full and 36-return estimates at each grid spacing. All solutions are feasible under the original net-return and reserve mandate. The figures are percentages of NAV. SCHR and USIG are zero in all six solves.

| Grid step | Full SGOV / SPGM | Latest 36 SGOV / SPGM | Largest change | 20-point gate |
| --- | --- | --- | --- | --- |
| 5 points | 60% / 40% | 85% / 15% | 25 points | Fails |
| 2.5 points | 62.5% / 37.5% | 85% / 15% | 22.5 points | Fails |
| 1 point | 63% / 37% | 86% / 14% | 23 points | Fails |

Finer grid spacing changes the allocation and reduces the observed swing. The archived mandate still breaches the stability gate at every tested resolution. This test identifies window sensitivity under the saved estimates. It does not establish the cause as a market regime change.

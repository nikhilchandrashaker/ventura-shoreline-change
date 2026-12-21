# Room to Move: Ventura living shoreline vs. groin field

**Working paper (December 2026).** Not peer reviewed. It does not yet rank the two strategies or estimate a Surfers Point project effect.

Satellite shoreline analysis design comparing Surfers Point (managed retreat, cobble berm, dunes) with the Pierpont groin field.

**Status:** USGS 1984-2022 shorelines have been analysed (`src/run_usgs.py`). They do not appear to cover the Phase 1 dunes, so there is no Surfers Point project effect yet.

```bash
python src/run_usgs.py path/to/usgs_ventura.csv
```

## Contents
| Path | What it is |
|---|---|
| `Room_to_Move_Ventura.pdf` | Working paper |
| `src/shoreline_model.py` | Tide correction, zoning, trend, recovery, BACI, forecast, power, sea-level screen |
| `src/make_paper.py` | Rebuilds all figures and the PDF |
| `data/` | Published values from Janda et al. (2026) and USGS transect locations |
| `figures/` | Figure images |

## Quick start
```bash
pip install -r requirements.txt
python src/shoreline_model.py --demo   # SIMULATED data
python src/make_paper.py               # needs DejaVu fonts (Linux path)
```

## Running on real shorelines
1. Pierpont: download the USGS data release (doi.org/10.5066/P14BIJDN) and reshape to the format below.
2. Surfers Point and Emma Wood: in CoastSeg or CoastSat (Google Earth Engine account required), draw an area of interest, a reference shoreline and 50 m transects, then extract 1999 onwards.
3. Tide-correct, using NOAA station 9411340 or a tide model, and a local beach slope. Skip the correction if your export is already corrected. `tide_correct()` does the arithmetic.
4. Make `zones.csv` (`transect,zone`; zones `surfers_p1`, `surfers_p2`, `pierpont`).
5. Optional `drivers.csv` (`date,wave_energy,river_q`, monthly, dated the 1st).
```bash
python src/shoreline_model.py --shorelines ts.csv --zones zones.csv --drivers drivers.csv
```
`ts.csv` has a `dates` column and one column per transect, in metres, positive seaward.

The USGS export has been run; a CoastSat export has not.

## Cautions
- Phase 1 BACI ends September 2024, before Phase 2 work starts in the control reach.
- Forecast results need at least several years of overlapping driver data.
- The sea-level figures are passive geometry, not erosion forecasts.

## Sources
- USGS shorelines: Janda et al. (2025), https://doi.org/10.5066/P14BIJDN
- Janda et al. (2026), Remote Sensing 18, 2608, https://doi.org/10.3390/rs18152608
- BEACON board packet, 23 January 2026 (ESA monitoring report and Battalio et al.), https://beacon.ca.gov/wp-content/uploads/2026/01/BEACON-Agenda-Packet-R-01-23-26.pdf
- Griggs et al. (2020), Shore & Beach 88(2)
- Surfrider Ventura, https://ventura.surfrider.org/campaigns/Rewild+Surfers+Point
- California Ocean Protection Council, https://opc.ca.gov/california-sea-level-rise-guidance/

---
title: "HYDRO-DATASET: A Multi-Modal Open-Source Pipeline for Nordic Hydrological Research and Foundation Model Benchmarking"
shortName: "HYDRO-DATASET"
summary: "A machine-learning-ready benchmark of Nordic snow hydrology. It harmonises 582 SMHI weather stations over nine hydrological winters (2015 to 2024) into self-contained NetCDF files with 1.8 million station-days, adds six derived snow parameters at every station, and ships ERA5-Land cross-validation scores. It is built as training and benchmarking infrastructure for hydrological foundation models."
creators:
  - name: "Getnet Demil"
    person: g-jenberia
  - name: "Md Moinul Islam"
    person: m-islam
  - name: "Mourad Oussalah"
    person: m-oussalah
released: 2026-05-19
version: "1.1"
repository:
  name: "Zenodo"
  url: "https://zenodo.org/records/20287300"
doi: "10.5281/zenodo.20287300"
conceptDoi: "10.5281/zenodo.20287299"
license:
  name: "CC BY 4.0"
  url: "https://creativecommons.org/licenses/by/4.0/"
access: "Open"
size: "About 206 MB"
coverage:
  region: "Sweden and the Nordic boreal domain"
  period: "Hydrological winters 2015 to 2024"
stats:
  - value: "582"
    label: "SMHI stations"
  - value: "1.8 M"
    label: "station-days"
  - value: "9"
    label: "winters"
  - value: "6"
    label: "derived snow parameters"
modalities:
  - "Snow depth"
  - "Air temperature"
  - "Precipitation"
  - "River discharge"
  - "Snow water equivalent"
  - "ERA5-Land reanalysis (validation)"
formats:
  - "NetCDF (CF-1.9)"
  - "CSV"
  - "JSON"
keywords: ["snow hydrology", "SWE", "Nordic", "SMHI", "machine learning", "NetCDF", "foundation models"]
papers:
  - demil-2026-hydro
illustration: "/illustrations/datasets/hydro-dataset.svg"
order: 1
---

- **Tier 0** (`nordic_tier0_2015_2024.nc`): harmonised daily observations of snow depth, air temperature, precipitation and discharge, reprojected to ETRS89/LAEA (EPSG:3035).
- **Tier 1** (`nordic_tier1_2015_2024.nc`): Tier 0 plus six derived snow parameters at each station: snow water equivalent (Sturm et al. 2010 taiga density model), snow phenology (onset, melt-out, duration, day of peak SWE), daily melt and accumulation rates, degree-day melt factor, a rain-on-snow flag and the freeze-thaw cycle count.
- **Benchmark tables**: per-station statistics over the nine seasons (peak SWE, degree-day factor, rain-on-snow frequency), ERA5-Land cross-validation scores (RMSE, bias, Pearson R, KGE) and baseline results.
- **Dalarna subset**: station data and gridded SWE for the 2023 to 2024 winter.

Raw observations come from the SMHI Open Data API (CC BY). ERA5-Land SWE is used only for cross-validation: at snow-present station-days it reaches Pearson R = 0.78 with a bias of −262 mm, so the station observations are the more reliable ground truth for training. Every file opens with `xarray.open_dataset()`.

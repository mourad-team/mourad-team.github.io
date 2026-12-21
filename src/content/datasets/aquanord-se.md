---
title: "AquaNord-SE: A Large-Scale Longitudinal Multimodal Benchmark for Swedish Inland Water Quality"
shortName: "AquaNord-SE"
summary: "A longitudinal, multimodal benchmark for predicting water quality in Swedish lakes and rivers from 2000 to 2025. It joins in-situ water chemistry, multi-sensor satellite observations, meteorological reanalysis and static catchment descriptors on a common station-date key: 883,325 observations from 18,743 monitoring stations across 1,308 km of latitude, with ready-made spatial, temporal, latitudinal and rolling-origin evaluation splits."
creators:
  - name: "Md Moinul Islam"
    person: m-islam
  - name: "Getnet Demil"
    person: g-jenberia
  - name: "Mourad Oussalah"
    person: m-oussalah
released: 2026-08-17
version: "1"
repository:
  name: "Fairdata (Etsin)"
  url: "https://etsin.fairdata.fi/dataset/30f31554-732b-4a66-b4ae-a02d4c14a99a"
doi: "10.23729/fd-b932bcb9-1705-379e-9f47-0c0af9cbaba9"
license:
  name: "CC BY 4.0"
  url: "https://creativecommons.org/licenses/by/4.0/"
access: "Open"
size: "About 280 GB (70 files)"
coverage:
  region: "Sweden, 55.3°N to 69.2°N"
  period: "2000 to 2025"
stats:
  - value: "883,325"
    label: "station-date observations"
  - value: "18,743"
    label: "monitoring stations"
  - value: "38"
    label: "water quality parameters"
  - value: "26"
    label: "years"
modalities:
  - "In-situ water chemistry"
  - "Satellite (MODIS, Landsat, Sentinel-1/2/3)"
  - "Meteorological reanalysis (ERA5-Land, MESAN)"
  - "Catchment descriptors (HydroATLAS)"
  - "Gridded water quality maps"
formats:
  - "Tabular"
  - "HDF5"
  - "NetCDF"
keywords: ["water quality", "lakes", "rivers", "remote sensing", "benchmark", "multimodal", "Sweden", "Water Framework Directive"]
papers:
  - islam-2026-aquanord-cikm
illustration: "/illustrations/datasets/aquanord-se.svg"
order: 2
---

- **In-situ water quality**: 38 physicochemical parameters from the SLU Miljödata MVM archive (quality code A only), among them total phosphorus, total nitrogen, chlorophyll-a, Secchi depth, pH, TOC, dissolved oxygen, turbidity, water colour and temperature.
- **Meteorological reanalysis**: daily ERA5-Land variables at 0.1°, MESAN regional reanalysis, and an HDF5 archive of 12 × 12 ERA5 patches over nine channels centred on each station.
- **Satellite observations**: station-point extractions from MODIS Terra/Aqua, Landsat 7/8/9, Sentinel-1 SAR, Sentinel-2 MSI and Sentinel-3 OLCI, with raw bands and derived retrievals (chlorophyll-a, turbidity, CDOM, C2RCC products, SAR backscatter, ice flags).
- **Catchment attributes**: 72 HydroATLAS descriptors joined by water-body type (LakeATLAS for lakes, RiverATLAS for rivers).
- **Derived indices**: thirteen parameters including Carlson Trophic State Index components, CDOM proxies, N:P stoichiometry and oxygen deficit.
- **Gridded maps**: annual national maps at 5 km for nine parameters, as inverse-distance-weighted and random-forest layers.

The release includes a five-tier modality ablation, split index files for four evaluation protocols (spatial, temporal, latitudinal at 61°N, rolling-origin), and per-record flags for eight documented measurement artifacts.

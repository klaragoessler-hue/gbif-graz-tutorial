# What animals are recorded in Graz

This is an exploration of animal sightings from the
[Global Biodiversity Information Facility (GBIF)](https://www.gbif.org/) for Graz:

1. What is inside the dataset?
2. Which species are reported most often, and why?
3. When do people observe?
4. Where do people observe?
5. How precise are the coordinates?

🎥 Video: *TODO: link*

## Data

- **Source:** GBIF Occurrence Search API, <https://api.gbif.org/v1/occurrence/search> (no account needed)
- **Area:** bounding box around Graz, lat 47.00–47.13, lon 15.35–15.53 (WGS84)
- **Filters:** records with coordinates and without geospatial issues
- **Point data:** animal records (`kingdomKey=1`) from 2024, downloaded month by month and cached in
  `data/gbif_graz_animals_2024.parquet` (about 24,000 records; the few records without a month are skipped)
- **City boundary:** Graz boundary from OpenStreetMap via `osmnx` (used only for the maps)

## What the notebook does

**0. Setup**
- Study area, base filter and three helper functions for the GBIF API:
  `gbif_facet` (let GBIF count records per value of a field), `gbif_count` (total number of records),
  `gbif_name` (look up the name of a species or dataset)

**1. What is inside?**
- Question: How many records, from which sources, and how were they collected?
- Data: all organisms, all years
- Code: `gbif_count()`, `gbif_facet("datasetKey")`, `gbif_facet("basisOfRecord")`

**2. Most reported animals**
- Question: Which animals are reported most often, and why?
- Data: all animals; tiger mosquito (`speciesKey=1651430`)
- Code: top 10 species with `gbif_facet("speciesKey")` + names; data sources of the tiger mosquito records

**3. Observations over time**
- Question: When do people record?
- Data: all organisms
- Code: records per year (2000–2025) and per month (2023–2025) as bar charts

**4. Where do people observe?**
- Where people record the most animals
- Data: animal records 2024 (cached)
- Code: point map; H3 hexagon map (resolution 8, log colour scale) with the Graz boundary;
  300 m buffers around the Botanical Garden and a residential area in Liebenau
  (reprojected to EPSG:31256), counted with a spatial join (`gpd.sjoin`)

**5. Coordinate precision**
- Precision of the recoreded pointssights
- Data: animal records 2024 (cached)
- Code: missing values, records less precise than 300 m, histogram of `coordinateUncertaintyInMeters`


## Python packages

Packages and what they are used for:

- `marimo` --> the notebook
- `requests` --> sending questions to the GBIF API
- `pandas` --> tables: counting, sorting, bar charts
- `geopandas` --> geodata: points, reprojection, buffers, spatial join, maps
- `h3` --> hexagon grid for the density map
- `shapely` --> turning hexagon corners into polygons (installed with geopandas)
- `matplotlib` --> charts and maps, log colour scale
- `osmnx` --> Graz city boundary from OpenStreetMap
- `pyarrow` --> reading and writing the cached `.parquet` file

## Data source & citation

### Where the data comes from

GBIF does not collect data itself. It aggregates records published by many institutions and
projects and makes them available through one API. The records in this tutorial come from
citizen-science apps (mainly iNaturalist), monitoring programmes, bird databases and museum collections.


### Data versions

Sections 1–3 query the GBIF API live, so the numbers change slightly every time the notebook runs.
Sections 4–5 use the cached file `data/gbif_graz_animals_2024.parquet` (accessed 23 November 2026, 24,114 records).

### How to cite

**GBIF occurrence data**
GBIF.org (2026). Animal occurrences (kingdom Animalia), year 2024, bounding box
47.00–47.13 N, 15.35–15.53 E, with coordinates and without geospatial issues.
GBIF Occurrence Search API, accessed 23 November 2026. https://www.gbif.org

**City boundary of Graz**
© OpenStreetMap contributors. Data available under the Open Database Licence (ODbL),
https://www.openstreetmap.org/copyright. Retrieved with OSMnx via the Nominatim geocoder.



## How to run

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone <https://github.com/klaragoessler-hue/gbif-graz-tutorial.git>
cd gbif-graz-tutorial
uv sync
uv run marimo edit notebook.py
```

An internet connection is needed: sections 1–3 query the GBIF API live, and the maps load the
Graz boundary from OpenStreetMap. If `data/gbif_graz_animals_2024.parquet` is missing, the notebook
downloads the 2024 animal records again (about 24,000 records, roughly 2 minutes); later runs use the cached file.

## Files

`ExploringScript.py` --> marimo notebook with the code
`data/` --> cached GBIF download (created on first run) 
`pyproject.toml`, `uv.lock` -->  environment 

## AI use

AI was used in accordance with the guidelines outlined in the AGENT.md file and the instructions provided during the course. It was mainly used to identify and correct errors in the code, revise existing code, and improve its functionality and readability.

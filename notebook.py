import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd #tables
    import geopandas as gpd #geodata
    import requests #requests to websites
    import h3 #for map visualization - grids
    import matplotlib.pyplot as plt #diagrams and maps
    from pathlib import Path #for paths

    return Path, gpd, h3, mo, pd, requests


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # What animals are recorded in Graz

    This is an exporing of animal sightings from the
    [Global Biodiversity Information Facility (GBIF)](https://www.gbif.org/) for Graz:

    1. What is inside the dataset?
    2. Which species are reported most often, and why?
    3. When do people observe?
    4. Where do people observe?
    5. How precise are the coordinates?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0. Setup: study area and helper functions

    We use the [GBIF Occurrence Search API](https://techdocs.gbif.org/en/openapi/v1/occurrence).
    No account is needed. With **facets**, GBIF counts for us,
    so we don't have to download every single record.
    """)
    return


@app.cell
def _():
    # Bounding box around Graz (WGS84, degrees)
    GRAZ_BBOX = {"decimalLatitude": "47.00,47.13", "decimalLongitude": "15.35,15.53"}
    #base filter = study area +  only records with valid coords.
    BASE_FILTER = {**GRAZ_BBOX, "hasCoordinate": "true", "hasGeospatialIssue": "false"}
    API = "https://api.gbif.org/v1" # api adresss for database
    ANIMALIA = 1  # GBIF key for the animal kingdom
    return ANIMALIA, API, BASE_FILTER


@app.cell
def _(API, BASE_FILTER, pd, requests):
    def gbif_facet(field, limit=20, **filters): #Let GBIF count: number of records per value of field
        params = {**BASE_FILTER, **filters, "limit": 0, "facet": field, "facetLimit": limit} #Graz filter + extra filter +count by this field
        data = requests.get(f"{API}/occurrence/search", params=params, timeout=60).json() #send request to GBIF and turn answer (JSON text) into python
        counts = data["facets"][0]["counts"] if data["facets"] else [] #list of counts of the answer - if nothing - empty list
        return pd.DataFrame(counts).rename(columns={"name": field}) #returns table

    def gbif_count(**filters): #total number of records for a specific filter
        params = {**BASE_FILTER, **filters, "limit": 0} #graz filter+ extra filters
        return requests.get(f"{API}/occurrence/search", params=params, timeout=60).json()["count"] #returns number - total number from the answer only

    def gbif_name(kind, key): #title of the dataset/name of species
        data = requests.get(f"{API}/{kind}/{key}", timeout=60).json()
        return data.get("title") or data.get("scientificName") #returns titel or scientific name

    return gbif_count, gbif_facet, gbif_name


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. What is inside?
    """)
    return


@app.cell
def _(gbif_count):
    total = gbif_count() #tital records
    print(f"Records with coordinates in the Graz bounding box: {total:,}")
    return


@app.cell
def _(occ):
    # show the first 10 records of the downloaded data
    occ.head(10)
    return


@app.cell
def _(gbif_facet, gbif_name):
    #where does the data come from?
    datasets = gbif_facet("datasetKey", limit=8) #8 biggest datasets
    datasets["title"] = [gbif_name("dataset", k) for k in datasets["datasetKey"]]
    datasets[["title", "count"]]
    return


@app.cell
def _(gbif_facet):
    # count records by how they were collected
    record_types = gbif_facet("basisOfRecord")
    record_types
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. The most reported animals
    """)
    return


@app.cell
def _(ANIMALIA, gbif_facet):
    #most recorded animal
    top_species = gbif_facet("speciesKey", limit=10, kingdomKey=ANIMALIA)
    top_species
    return (top_species,)


@app.cell
def _(gbif_name, top_species):
    # add the scientific name for each species number - list of key with count and their name
    names = []                                   # empty list
    for k in top_species["speciesKey"]:          # for each number ...
        names.append(gbif_name("species", k))    # ... ask GBIF for the name and add it
    top_species["name"] = names                  # save the list as a new column
    top_species
    return


@app.cell
def _(gbif_facet, gbif_name):
    # which datasets do the tiger mosquito records come from?
    mosquito_sources = gbif_facet("datasetKey", limit=5, speciesKey=1651430)
    # look up the dataset names 
    mosquito_sources["title"] = [gbif_name("dataset", k) for k in mosquito_sources["datasetKey"]]
    mosquito_sources
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Observations over time -when do people record
    """)
    return


@app.cell
def _(gbif_facet):
    # count records per year (2000-2025)
    per_year = gbif_facet("year", limit=30, year="2000,2025")
    # years come as text and unsorted -> convert to numbers and sort
    per_year["year"] = per_year["year"].astype(int)
    per_year = per_year.sort_values("year")
    # bar chart: year on the x-axis, number of records on the y-axis
    per_year.plot.bar(x="year", y="count", title="GBIF records in Graz per year")
    return


@app.cell
def _(gbif_facet):
    # count records per month (2023-2025)
    per_month = gbif_facet("month", limit=12, year="2023,2025")
    # convert months in text to numbers and sort
    per_month["month"] = per_month["month"].astype(int)
    per_month = per_month.sort_values("month")
    # bar chart: month on the x-axis, number of records on the y-axis
    per_month.plot.bar(x="month", y="count", title="GBIF records in Graz per month (2023-2025)")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Where do people observe?
    with visualization as maps
    """)
    return


@app.cell
def _(ANIMALIA, API, BASE_FILTER, Path, pd, requests):
    CACHE = Path(__file__).parent / "data" / "gbif_graz_animals_2024.parquet" #file path
    FIELDS = ["key", "species", "class", "datasetKey", "basisOfRecord", "year", "month",
              "decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters"] #wanted columns

    if CACHE.exists(): #if already excits - read otherwise download from api
        occ = pd.read_parquet(CACHE)
    else:
        _rows = [] #empty list with all records
        for _month in range(1, 13): #download month by moth 
            _offset = 0 #start record by 0
            while True: #repeat until no more records left
                _params = {**BASE_FILTER, "kingdomKey": ANIMALIA, "year": 2024,
                           "month": _month, "limit": 300, "offset": _offset} #question: animals, 2024, this month, 300 records
                _page = requests.get(f"{API}/occurrence/search", params=_params, timeout=120).json()
                _rows += _page["results"]  # add the 300 records to the list
                _offset += 300  # next page: skip the records we already have
                if _page["endOfRecords"]: # GBIF says: no more records
                    break #stops
        occ = pd.DataFrame(_rows).reindex(columns=FIELDS) #list -- table with only variables in fields
        CACHE.parent.mkdir(exist_ok=True) #create foolder if not already excists
        occ.to_parquet(CACHE) #save tabel

    print(len(occ), "records loaded")
    occ.head()
    return (occ,)


@app.cell
def _(gpd, occ):
    #table into Geodataframe - each records becomes a point on the map
    sightings = gpd.GeoDataFrame(
        occ,
        geometry=gpd.points_from_xy(occ["decimalLongitude"], occ["decimalLatitude"]),
        crs=4326,
    )
    print(sightings.crs, sightings.total_bounds)
    return (sightings,)


@app.cell
def _():
    #city boundary 
    import osmnx as ox
    graz = ox.geocode_to_gdf("Graz, Austria")
    graz
    return (graz,)


@app.cell
def _(graz, sightings):
    # map: records in the city
    _ax = sightings.plot(markersize=1, alpha=0.2, color="green")
    graz.boundary.plot(ax=_ax, color="grey")
    _ax.set_title("GBIF animal records in Graz 2024")
    _ax
    return


@app.cell
def _(gpd, graz, h3, pd, sightings):
    from shapely.geometry import Polygon #for hexagons
    from matplotlib.colors import LogNorm #for logarithmic colourscheme

    # assign each record to the hexagon it lies in
    cell_list = []                           # empty list
    for lat, lon in zip(sightings["decimalLatitude"], sightings["decimalLongitude"]):
        cell_list.append(h3.latlng_to_cell(lat, lon, 8))      # in which hexagon is this point in
    cells = pd.Series(cell_list, name="h3")                   # list -> pandas column

    # count points per hexagon -> table with columns "h3" and "count"
    per_cell = cells.value_counts().reset_index()

    # turn each hexagon number into a polygon (corners come as (lat, lon), shapely wants (lon, lat))
    per_cell["geometry"] = [Polygon([(lon, lat) for lat, lon in h3.cell_to_boundary(c)]) for c in per_cell["h3"]]
    hexes = gpd.GeoDataFrame(per_cell, geometry="geometry", crs=4326)

    # map: colour = number of records, log scale because a few hexagons have very many
    _ax = hexes.plot(column="count", cmap="viridis", legend=True, norm=LogNorm())
    #city boundary on top
    graz.boundary.plot(ax=_ax, color="black", linewidth=1.5)
    _ax.set_title("GBIF animal records in Graz 2024 per hexagon")
    _ax
    return


@app.cell
def _(gpd, sightings):
    #the two places to compare (lon, lat in WGS84)
    places = gpd.GeoDataFrame(
        {"place": ["Botanical Garden", "Liebenau"]}, #botanical garden vs. resitiential area in liebenau
        geometry=gpd.points_from_xy([15.4580, 15.4635], [47.0815, 47.0430]),
        crs=4326,)

    # reproject to a metric CRS (Austria GK East, metres)
    places_m = places.to_crs(31256)
    sightings_m = sightings.to_crs(31256)

    # draw a circle with a radius of 300 m around each place
    places_m["geometry"] = places_m.buffer(300) #buffer alsways inm

    # which records lie inside which circle? -> count per place
    inside = gpd.sjoin(sightings_m, places_m, predicate="within")
    inside["place"].value_counts()
    return places_m, sightings_m


@app.cell
def _(graz, places_m, sightings_m):
    #all records (grey) + Graz boundary + the two 300 m circles (red)
    _ax = sightings_m.plot(markersize=1, alpha=0.2, color="green")
    graz.to_crs(31256).boundary.plot(ax=_ax, color="black", linewidth=0.8)
    places_m.boundary.plot(ax=_ax, color="red", linewidth=2)

    # write the name of each place next to its circle
    for _x, _y, _name in zip(places_m.centroid.x, places_m.centroid.y, places_m["place"]):
        _ax.annotate(_name, (_x + 400, _y), color="red", fontsize=9, fontweight="bold")

    _ax.set_title("300 m Buffer around Botanical Gardens and Liebenau")
    _ax.set_axis_off()
    _ax
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. How precise are the coordinates?
    """)
    return


@app.cell
def _(sightings):
    #precision of each record in metres (column of the downloaded data)
    uncertainty = sightings["coordinateUncertaintyInMeters"]

    #how many records have no value?
    print("missing:", uncertainty.isna().sum())

    #how many records are less precise than 300 m?
    print("> 300 m:", (uncertainty > 300).sum())

    #histogram with a logarithmic x-axis
    _ax = uncertainty.plot.hist(bins=[1, 10, 100, 1000, 10000, 100000], logx=True)
    _ax.set_xlabel("coordinate uncertainty (m)")
    _ax.set_title("How precise are the coordinates?")
    _ax
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Conclusion

    *TODO: In your own words, 3 points:*

    1. What is inside the data?
    2. What can it be used for?
    3. What should you watch out for?
    """)
    return


if __name__ == "__main__":
    app.run()

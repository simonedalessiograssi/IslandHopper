"""
Island Hopper: routes of small planes between the airports of the world.

The package contains all the logic of the project and shows nothing: its
functions return values, which the Streamlit app (``app.py`` and ``pages/``)
presents.

Modules
-------
airports_data
    Load and clean the OurAirports dataset: large and medium airports only.
planes_data
    Load the planes database (``Data/planes.csv``): speed, range and photo.
dist
    Haversine distance and the matrix of distances between all airports.
routes
    Route searches on the distance matrix: fewest stops (breadth-first
    search), shortest time (Dijkstra) and farthest airport within a maximum
    number of flights.
travel_time
    Time rules (1 h refuelling per stop, 1 h customs per border) and the time
    of every flight of a route.
plots Map of a route and breakdown of the time of each flight.
"""

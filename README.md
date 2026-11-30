# ✈ Island Hopper

Island Hopper finds routes for planes that can only land at large and medium
airports and fly a limited distance between two landings.

![Streamlit app](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b)
![Python](https://img.shields.io/badge/python-3.14-blue)

## What the app does

| Page | What you can do |
|------|-----------------|
| **Plan a journey** (`pages/route_finder.py`) | Choose the starting airport, the destination and the plane, and find the route with the fewest stops or the shortest time, with a map. Below, the farthest airport the plane can reach with a chosen number of flights. |
| **Journey details** (`pages/trip_details.py`) | Every flight of the last journey: distance, flight time, customs and refuelling. |
| **Planes** (`pages/planes_catalogue.py`) | The six planes with their speed, range and picture. *Fly this plane* selects one for the journey. |

## Assumptions

- Distances are great-circle distances, computed with the haversine formula.
- A flight takes its distance divided by the cruising speed of the plane.
- Refuelling takes 1 hour at every stop, customs 1 hour whenever the plane
  lands in a different country.
- The farthest airport is the one with the largest distance in a straight
  line from the departure, reached with at most 10 flights by default.
- Military bases and particular runways like skiways in Antartica are kept because 
  the dataset does not distinguish them from civil airports.

## How it works

The distances between all the 5,277 airports are computed once, as a matrix
shared by every plane. The fewest stops are found with a breadth-first search,
the shortest time with Dijkstra's algorithm, and the farthest airport with a
breadth-first search stopped after the maximum number of flights.

## Data sources

- **[OurAirports](https://ourairports.com/data/)** (`Data/airports.csv`, public
  domain): only large and medium airports are kept. The file is read with
  `keep_default_na=False`, otherwise pandas would read `NA`, the country code
  of Namibia, as a missing value.
- **`Data/planes.csv`**: six planes with very different speeds and ranges,
  with approximate published values and a picture from Wikimedia Commons.

## Libraries

| Library | Used for |
|---------|----------|
| `pandas` | loading and cleaning the data |
| `numpy` | distance matrix and route searches |
| `plotly` | map of the routes and time chart |
| `streamlit` | the web application |

Exact versions are listed in [`requirements.txt`](requirements.txt).

## Setup

1. Clone the repository and enter the folder:

   ```bash
   git clone https://github.com/simonedalessiograssi/IslandHopper.git
   cd IslandHopper
   ```

2. Create a virtual environment and install the dependencies (Python 3.14):

   ```bash
   python -m venv venv
   source venv/bin/activate        # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Run

From the root of the repository:

```bash
streamlit run app.py
```

The browser opens at <http://localhost:8501>. The pictures of the planes need
an internet connection.

## Project structure

```
IslandHopper/
├── app.py                    # Streamlit entry point: declares the pages
├── pages/
│   ├── route_finder.py       # plan a journey and find the farthest airport
│   ├── trip_details.py       # every flight of the last journey
│   └── planes_catalogue.py   # the planes, and the choice of one
├── island_hopper/            # the package (no Streamlit code here)
│   ├── airports_data.py      # loading and cleaning of the airports
│   ├── planes_data.py        # loading of the planes database
│   ├── dist.py               # haversine distance and distance matrix
│   ├── routes.py             # fewest stops, shortest time, farthest airport
│   ├── travel_time.py        # time rules and time of every flight
│   └── plots.py              # map of a route and time chart
├── Data/
│   ├── airports.csv          # OurAirports dataset
│   └── planes.csv            # planes database
├── .streamlit/config.toml    # light and dark themes of the app
└── requirements.txt
```

## Image credits

The pictures are loaded from Wikimedia Commons and are not modified:

| Plane | Author | Licence |
|-------|--------|---------|
| [Piper Cub](https://commons.wikimedia.org/wiki/File:Piper_J3C_Cub_04.jpg) (picture of a PA-18 Super Cub) | Huhu Uet | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| [DHC-6 Twin Otter](https://commons.wikimedia.org/wiki/File:WinAir_De_Havilland_Canada_DHC-6-300_Twin_Otter_Breidenstein.jpg) (picture of a Series 300) | Timo Breidenstein | [GFDL 1.2](https://www.gnu.org/licenses/old-licenses/fdl-1.2.html) |
| [Cirrus Vision SF50](https://commons.wikimedia.org/wiki/File:Cirrus_Vision_SF50_N2GW_FDK_MD1.jpg) | Acroterion | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Cessna Citation Longitude](https://commons.wikimedia.org/wiki/File:N891QS_Citation_Longitude,_NetJets,_Harry_Reid_05-06-26.jpg) | Duncan Kirk | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Concorde](https://commons.wikimedia.org/wiki/File:British_Airways_Concorde_G-BOAC_03.jpg) | Eduard Marmet | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Bombardier Global 7500](https://commons.wikimedia.org/wiki/File:Bombardier_BD-700-2A12_Global_7500_(c-n_70087,_9H-VIH)_2026-03-17_Andre_Gerwing_Collection_ID_028003.jpg) | André Gerwing | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
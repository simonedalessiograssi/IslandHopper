"""Time needed to fly a route: flights, customs and refuelling."""

import pandas as pd

# Time rules (hours), the same for every plane
REFUEL_TIME_H = 1    # at every intermediate stop, as in the assignment
CUSTOMS_TIME_H = 1   # when the arrival country differs from the departure country


def flight_time(distance_km, speed_kmh):
    """Hours in the air for one flight at the plane's cruising speed."""
    return distance_km / speed_kmh


def route_legs(path, matrix, countries, speed_kmh,
               customs_time=CUSTOMS_TIME_H, refuel_time=REFUEL_TIME_H):
    """
    Break a route down into its flights.

    Customs is paid on arrival when the country changes; refuelling is paid
    at every airport where the plane lands and takes off again, so not at
    the final destination.

    Parameters:
    - path: list of matrix row positions, from start to end
    - matrix: distance matrix from dist.distance_matrix()
    - countries: numpy array of country codes, in the same order as the matrix
    - speed_kmh: cruising speed of the plane

    Returns:
    - table with one row per flight: leg, from, to (row positions),
      distance_km, flight_h, customs_h, refuel_h, total_h
    """
    rows = []
    last_leg = len(path) - 2

    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        distance = float(matrix[a, b])
        rows.append({
            "leg": k + 1,
            "from": a,
            "to": b,
            "distance_km": distance,
            "flight_h": flight_time(distance, speed_kmh),
            "customs_h": customs_time if countries[a] != countries[b] else 0.0,
            "refuel_h": 0.0 if k == last_leg else refuel_time,
        })

    columns = ["leg", "from", "to", "distance_km", "flight_h", "customs_h", "refuel_h"]
    legs = pd.DataFrame(rows, columns=columns)
    legs["total_h"] = legs["flight_h"] + legs["customs_h"] + legs["refuel_h"]
    return legs


def route_time(path, matrix, countries, speed_kmh,
               customs_time=CUSTOMS_TIME_H, refuel_time=REFUEL_TIME_H):
    """Total hours needed to fly the route (flights + customs + refuelling)."""
    legs = route_legs(path, matrix, countries, speed_kmh, customs_time, refuel_time)
    return float(legs["total_h"].sum())


def format_hours(hours):
    """Write a number of hours as text: 3.69 -> '3 h 41 min', 0.5 -> '30 min'."""
    minutes = round(hours * 60)  # round first, so 3.999 h becomes '4 h 00 min', not '3 h 60 min'
    h, m = divmod(minutes, 60)
    if h == 0:
        return f"{m} min"
    return f"{h} h {m:02d} min"

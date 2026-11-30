"""
Time needed to fly a route: flights, customs and refuelling.
"""

import pandas as pd

REFUEL_TIME_H = 1
CUSTOMS_TIME_H = 1


def flight_time(distance_km, speed_kmh):
    """
    Hours in the air for a flight at the plane's cruising speed.

    Parameters
    ----------
    distance_km : float or numpy.ndarray
        Length of the flight(s), in km.
    speed_kmh : float
        Cruising speed of the plane.

    Returns
    -------
    float or numpy.ndarray
        Hours in the air.
    """
    return distance_km / speed_kmh


def route_legs(
    path,
    matrix,
    countries,
    speed_kmh,
    customs_time=CUSTOMS_TIME_H,
    refuel_time=REFUEL_TIME_H,
):
    """
    Break a route down into its flights.

    Customs is paid on arrival when the country changes. Refuelling is paid
    at every airport where the plane lands and takes off again, so not at
    the final destination.

    Parameters
    ----------
    path : list of int
        Matrix row positions, from start to end.
    matrix : numpy.ndarray
        Distance matrix returned by ``dist.distance_matrix``.
    countries : numpy.ndarray
        Country code of each airport, in the same order as the matrix.
    speed_kmh : float
        Cruising speed of the plane.
    customs_time : float, optional
        Hours of customs when the country changes.
    refuel_time : float, optional
        Hours of refuelling at every stop.

    Returns
    -------
    pandas.DataFrame
        One row per flight, with the columns ``leg``, ``from``, ``to`` (row
        positions), ``distance_km``, ``flight_h``, ``customs_h``,
        ``refuel_h`` and ``total_h``.
    """
    rows = []
    last_leg = len(path) - 2

    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        distance = float(matrix[a, b])
        rows.append(
            {
                "leg": k + 1,
                "from": a,
                "to": b,
                "distance_km": distance,
                "flight_h": flight_time(distance, speed_kmh),
                "customs_h": customs_time if countries[a] != countries[b] else 0.0,
                "refuel_h": 0.0 if k == last_leg else refuel_time,
            }
        )

    columns = ["leg", "from", "to", "distance_km", "flight_h", "customs_h", "refuel_h"]
    legs = pd.DataFrame(rows, columns=columns)
    legs["total_h"] = legs["flight_h"] + legs["customs_h"] + legs["refuel_h"]
    return legs


def route_time(
    path,
    matrix,
    countries,
    speed_kmh,
    customs_time=CUSTOMS_TIME_H,
    refuel_time=REFUEL_TIME_H,
):
    """
    Total hours needed to fly a route.

    Parameters
    ----------
    path : list of int
        Matrix row positions, from start to end.
    matrix : numpy.ndarray
        Distance matrix returned by ``dist.distance_matrix``.
    countries : numpy.ndarray
        Country code of each airport, in the same order as the matrix.
    speed_kmh : float
        Cruising speed of the plane.
    customs_time : float, optional
        Hours of customs when the country changes.
    refuel_time : float, optional
        Hours of refuelling at every stop.

    Returns
    -------
    float
        Hours in the air plus customs and refuelling, as computed by
        ``route_legs``.
    """
    legs = route_legs(path, matrix, countries, speed_kmh, customs_time, refuel_time)
    return float(legs["total_h"].sum())


def format_hours(hours):
    """
    Write a number of hours as text.

    The minutes are rounded before splitting them into hours, so 3.999 hours
    becomes ``"4 h 00 min"`` and not ``"3 h 60 min"``.

    Parameters
    ----------
    hours : float
        Number of hours.

    Returns
    -------
    str
        For example ``"3 h 41 min"`` for 3.69 hours, ``"30 min"`` for 0.5.
    """
    minutes = round(hours * 60)
    h, m = divmod(minutes, 60)
    if h == 0:
        return f"{m} min"
    return f"{h} h {m:02d} min"

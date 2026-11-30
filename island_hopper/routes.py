"""
Route searches: fewest stops, shortest time and farthest airport.
"""

import numpy as np

from island_hopper.travel_time import CUSTOMS_TIME_H, REFUEL_TIME_H


def neighbors(matrix, i, max_range):
    """
    Airports reachable with one flight from airport ``i``.

    The flight network is never stored: the neighbours of an airport are the
    airports of its row of the matrix within the range of the plane.

    Parameters
    ----------
    matrix : numpy.ndarray
        Distance matrix returned by ``dist.distance_matrix``.
    i : int
        Row position of the departure airport.
    max_range : float
        Maximum distance of a single flight, in km.

    Returns
    -------
    numpy.ndarray
        Row positions of the reachable airports, without ``i`` itself.
    """
    reachable = np.flatnonzero(matrix[i] <= max_range)
    return reachable[reachable != i]


def build_path(came_from, end):
    """
    Rebuild a route by walking ``came_from`` backwards from ``end``.

    Parameters
    ----------
    came_from : dict of int to int or None
        For each reached airport, the airport it was reached from (None for
        the departure).
    end : int
        Row position of the arrival airport.

    Returns
    -------
    list of int
        Row positions from the departure to ``end``.
    """
    path = [end]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return list(reversed(path))


def min_stops_route(matrix, start, end, max_range):
    """
    Route with the fewest flights, hence the fewest stops.

    Breadth-first search: the airports are explored level by level (all the
    airports one flight away, then two flights away, and so on), so the
    first time the search meets ``end`` is with the minimum number of
    flights. Every airport is explored at most once.

    Parameters
    ----------
    matrix : numpy.ndarray
        Distance matrix returned by ``dist.distance_matrix``.
    start, end : int
        Row positions of the departure and arrival airports.
    max_range : float
        Maximum distance of a single flight, in km.

    Returns
    -------
    list of int or None
        Row positions from ``start`` to ``end``, or None if ``end`` cannot be
        reached.
    """
    if start == end:
        return [start]

    came_from = {start: None}
    frontier = [start]

    while frontier:
        next_frontier = []
        for current in frontier:
            for neighbor in neighbors(matrix, current, max_range):
                neighbor = int(neighbor)
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    next_frontier.append(neighbor)
                    if neighbor == end:
                        return build_path(came_from, end)
        frontier = next_frontier

    return None


def farthest_airport(matrix, start, max_range, max_flights=10):
    """
    Farthest airport that can be reached with at most ``max_flights`` flights.

    The same level-by-level search as ``min_stops_route``, without a
    destination, stopped after ``max_flights`` levels. "Farthest" means the
    largest great-circle distance from ``start``, not the longest route.

    Parameters
    ----------
    matrix : numpy.ndarray
        Distance matrix returned by ``dist.distance_matrix``.
    start : int
        Row position of the departure airport.
    max_range : float
        Maximum distance of a single flight, in km.
    max_flights : int, optional
        Maximum number of flights.

    Returns
    -------
    tuple of (int, int, float)
        Row position of the farthest airport, number of flights needed to
        reach it, and its distance from ``start`` in km. If no flight is
        possible, the airport is ``start`` itself.
    """
    flights_to = {start: 0}
    frontier = [start]

    for flights in range(1, max_flights + 1):
        next_frontier = []
        for current in frontier:
            for neighbor in neighbors(matrix, current, max_range):
                neighbor = int(neighbor)
                # the first level at which an airport is met is its minimum
                if neighbor not in flights_to:
                    flights_to[neighbor] = flights
                    next_frontier.append(neighbor)
        frontier = next_frontier
        if not frontier:
            break

    reached = np.array(list(flights_to))
    farthest = int(reached[np.argmax(matrix[start, reached])])
    return farthest, flights_to[farthest], float(matrix[start, farthest])


def fastest_route(
    matrix,
    countries,
    start,
    end,
    max_range,
    speed_kmh,
    customs_time=CUSTOMS_TIME_H,
    refuel_time=REFUEL_TIME_H,
):
    """
    Route with the shortest total time (Dijkstra's algorithm).

    At every step, the airport with the lowest time among those not yet
    final becomes final: no flight has a negative cost, so no other route
    can reach it sooner. The times of all its neighbours are then updated at
    once with numpy masks. The cost of a flight is its flight time, plus
    customs when the country changes, plus refuelling.

    Refuelling is added to every flight and removed once at the end: every
    route pays the same extra refuelling at the final landing, so the best
    route does not change.

    Parameters
    ----------
    matrix : numpy.ndarray
        Distance matrix returned by ``dist.distance_matrix``.
    countries : numpy.ndarray
        Country code of each airport, in the same order as the matrix.
    start, end : int
        Row positions of the departure and arrival airports.
    max_range : float
        Maximum distance of a single flight, in km.
    speed_kmh : float
        Cruising speed of the plane.
    customs_time : float, optional
        Hours of customs when the country changes.
    refuel_time : float, optional
        Hours of refuelling at every stop.

    Returns
    -------
    tuple of (list of int, float) or (None, None)
        Row positions from ``start`` to ``end`` and total hours, or
        ``(None, None)`` if ``end`` cannot be reached.
    """
    if start == end:
        return [start], 0.0

    n = len(matrix)
    best_time = np.full(n, np.inf)
    best_time[start] = 0
    done = np.zeros(n, dtype=bool)
    came_from = {start: None}

    while True:
        candidates = np.where(done, np.inf, best_time)
        current = int(np.argmin(candidates))
        if not np.isfinite(candidates[current]):
            return None, None
        if current == end:
            break
        done[current] = True

        row = matrix[current]
        through_current = (
            best_time[current]
            + row / speed_kmh
            + customs_time * (countries != countries[current])
            + refuel_time
        )
        better = (row <= max_range) & ~done & (through_current < best_time)

        for airport in np.flatnonzero(better):
            came_from[int(airport)] = current
        best_time = np.where(better, through_current, best_time)

    return build_path(came_from, end), float(best_time[end] - refuel_time)

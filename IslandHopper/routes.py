"""Find the best route between two airports (fewest stops)."""

import numpy as np
from IslandHopper.travel_time import CUSTOMS_TIME_H, REFUEL_TIME_H


def neighbors(matrix, i, max_range):
    """Row positions of the airports reachable with one flight from airport i."""
    reachable = np.flatnonzero(matrix[i] <= max_range)
    return reachable[reachable != i]  # the airport itself has distance 0


def build_path(came_from, end):
    """Rebuild the route from the start to end, walking came_from backwards."""
    path = [end]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return list(reversed(path))


def min_stops_route(matrix, start, end, max_range):
    """
    Find the route with the fewest flights (hence the fewest stops),
    exploring the airports level by level (breadth-first search).

    Parameters:
    - matrix: distance matrix from dist.distance_matrix()
    - start, end: row positions of the departure and arrival airports
    - max_range: maximum distance of a single flight (km)

    Returns:
    - list of row positions from start to end, or None if the end
      airport cannot be reached
    """
    # If the start and end airports are the same, return a list with just that airport
    if start == end:
        return [start]

    # For each visited airport: the airport we arrived from
    came_from = {start: None}

    # Airports to explore at the current level
    frontier = [start]

    while frontier:
        next_frontier = []

        for current in frontier:
            for neighbor in neighbors(matrix, current, max_range):
                neighbor = int(neighbor)  # numpy integer -> plain Python int

                # skip the airports already visited
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    next_frontier.append(neighbor)

                    # destination found: stop and return the route
                    if neighbor == end:
                        return build_path(came_from, end)

        frontier = next_frontier

    return None 


def farthest_airport(matrix, start, max_range, max_flights=10):
    """
    Find the airport farthest from start (great-circle distance) that can be
    reached with at most max_flights flights.

    Returns:
    - (row position of the airport, number of flights needed, distance in km)
    """
    flights_to = {start: 0}  # for each reached airport: flights needed to get there
    frontier = [start]

    for flights in range(1, max_flights + 1):  # up to 10 flights
        next_frontier = []
        for current in frontier:
            for neighbor in neighbors(matrix, current, max_range):
                neighbor = int(neighbor)
                if neighbor not in flights_to:
                    flights_to[neighbor] = flights
                    next_frontier.append(neighbor)
                
                
        frontier = next_frontier
        if not frontier:   # nothing new to explore
            break

    reached = np.array(list(flights_to))
    farthest = reached[np.argmax(matrix[start, reached])]
    return farthest, flights_to[farthest], float(matrix[start, farthest])


def fastest_route(matrix, countries, start, end, max_range, speed_kmh,
                  customs_time=CUSTOMS_TIME_H, refuel_time=REFUEL_TIME_H):
    """
    Find the route with the shortest total time (Dijkstra's algorithm).

    Returns:
    - (list of row positions from start to end, total hours),
      or (None, None) if the end airport cannot be reached
    """
    # If the start and end airports are the same, there is nothing to fly
    if start == end:
        return [start], 0.0

    n = len(matrix)
    best_time = np.full(n, np.inf)   # best time found so far for each airport
    best_time[start] = 0
    done = np.zeros(n, dtype=bool)   # airports whose best time is final
    came_from = {start: None}

    while True:
        # 1. the not-done airport with the lowest best_time: its time is now final
        current = int(np.argmin(np.where(done, np.inf, best_time)))
        if not np.isfinite(best_time[current]) or done[current]:
            return None, None            # nothing reachable is left
        if current == end:
            break
        done[current] = True

        # 2. time to reach every airport through current:
        #    flight + customs (if the country changes) + refuelling at the landing
        row = matrix[current]
        through_current = (best_time[current]
                           + row / speed_kmh
                           + customs_time * (countries != countries[current])
                           + refuel_time)

        # 3. airports to improve: within range, not done (current is done), and faster now
        better = (row <= max_range) & ~done & (through_current < best_time)

        # 4. remember where they come from, and update their best_time
        for airport in np.flatnonzero(better):
            came_from[int(airport)] = current
        best_time = np.where(better, through_current, best_time)

    # refuelling was added to every flight, but not needed at the final landing
    return build_path(came_from, end), float(best_time[end] - refuel_time)
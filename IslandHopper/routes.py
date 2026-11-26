"""Find the best route between two airports (fewest stops)."""

import numpy as np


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

    return None  # nothing left to explore: the destination is not reachable

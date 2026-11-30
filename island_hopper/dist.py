"""
Distances between airports with the haversine formula.
"""

import numpy as np

EARTH_RADIUS_KM = 6371


def haversine_array(lat1, lon1, lat2, lon2):
    """
    Great-circle distance between one point and one or more points.

    The Earth is treated as a sphere with a radius of ``EARTH_RADIUS_KM``.
    The numpy functions work on single numbers and on whole arrays, so the
    distances from one airport to all the others are computed in one call.

    Parameters
    ----------
    lat1, lon1 : float
        Coordinates of the first point, in decimal degrees.
    lat2, lon2 : float or numpy.ndarray
        Coordinates of the other point(s), in decimal degrees.

    Returns
    -------
    float or numpy.ndarray
        Distance(s) in kilometres, with the same shape as ``lat2``.
    """
    lat1, lon1 = np.radians(lat1), np.radians(lon1)
    lat2, lon2 = np.radians(lat2), np.radians(lon2)

    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))  # angle at the centre of the Earth, in radians

    return EARTH_RADIUS_KM * c


def distance_matrix(lat, lon):
    """
    Distances between every pair of airports.

    The matrix is filled row by row with ``haversine_array``. Computing it
    all at once with broadcasting is about as fast, but needs about 1.3 GB
    of memory at its peak instead of about 112 MB.

    Parameters
    ----------
    lat, lon : numpy.ndarray
        Coordinates of the airports, in decimal degrees.

    Returns
    -------
    numpy.ndarray
        Symmetric n x n matrix of distances in km, with 0 on the diagonal.
        Row ``i`` holds the distances from airport ``i`` to all the others.
        It is stored as ``float32``, which halves the memory with a precision
        of about one metre.
    """
    n = len(lat)
    matrix = np.empty((n, n), dtype=np.float32)
    for i in range(n):
        matrix[i] = haversine_array(lat[i], lon[i], lat, lon)
    return matrix

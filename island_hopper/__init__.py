"""
Island Hopper - routes of small planes between the airports of the world.

The package is organised in modules, each one with a single responsibility:

- ``airports_data`` : load and clean the airports
- ``planes_data``   : load the planes
- ``dist``          : distances between airports
- ``routes``        : fewest stops, shortest time, farthest airport
- ``travel_time``   : time of every flight
- ``plots``         : route map and time chart
"""

__version__ = "0.1.0"
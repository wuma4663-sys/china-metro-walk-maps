"""Attach the documented or estimated station approaches to mapped walking edges."""

from collections import defaultdict
import json
from math import ceil

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from common import folder, projection


def connect_approaches(stations, edges, polygons, seeds, snaps):
    records = json.loads((folder / 'approaches.json').read_text(encoding='utf-8'))
    needed_ways = {record['way'] for record in records}
    eligible = defaultdict(list)
    for index, edge in enumerate(edges):
        if edge[7] and edge[9] in needed_ways:
            eligible[edge[9]].append((index, LineString(edge[2:4])))
    hard_areas = STRtree([g for kind in ('water', 'restricted') for _, _, g in polygons[kind]])

    for record in records:
        name, way = record['station'], record['way']
        station = stations[name]
        entrance_id = record.get('entrance_id')
        if entrance_id is not None:
            _, coordinates, ref, _ = next(
                entry for entry in station['exits'] if entry[0] == entrance_id
            )
            origin = Point(coordinates)
            label = ref or f'OSM {entrance_id}'
        elif 'anchor' in record:
            origin = Point(projection.transform(*record['anchor']))
            label = '站前地面接点'
        else:
            origin = Point(station['xy'])
            label = '站区'
        index, line = min(eligible[way], key=lambda pair: pair[1].distance(origin))
        along = line.project(origin)
        target = line.interpolate(along)
        connection = LineString([origin, target])
        gap = connection.length
        if origin.distance(Point(station['xy'])) > 235 or gap > 235 or any(
            connection.intersection(hard_areas.geometries[i]).length > 2
            for i in hard_areas.query(connection, predicate='intersects')
        ):
            raise ValueError(f'Invalid station approach in the pinned snapshot: {name}, OSM way {way}')
        # Include the uncharted approach in the budget, with room for turns and
        # station circulation. An actual exit anchor needs a smaller allowance.
        cost = ceil(gap * 1.25) + (12 if entrance_id is not None else 75)
        a, b, _, _, length, forward, reverse, *_ = edges[index]
        if forward and cost + along < seeds.get(a, (float('inf'), None))[0]:
            seeds[a] = cost + along, name
        if reverse and cost + length - along < seeds.get(b, (float('inf'), None))[0]:
            seeds[b] = cost + length - along, name
        snaps[index].append((along, cost, name))
        station['matched'].append((tuple(origin.coords[0]), label, '站前接驳估算', cost))
        station['estimated_approach'] = True

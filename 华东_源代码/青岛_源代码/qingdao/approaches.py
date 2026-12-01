"""Join station forecourts with missing links to surveyed walking edges."""

from collections import defaultdict
from math import ceil
import json

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from common import folder


def connect_approaches(stations, edges, polygons, cut_geo, cut_kind, seeds, snaps):
    records = json.loads((folder / 'approaches.json').read_text(encoding='utf-8'))
    needed = {way for record in records.values() for way in record['ways']}
    segments = defaultdict(list)
    for index, edge in enumerate(edges):
        if edge[7] and edge[9] in needed:
            segments[edge[9]].append((index, LineString(edge[2:4])))
    hard = STRtree([g for kind in ('water', 'restricted') for _, _, g in polygons[kind]])
    barriers = STRtree([g for g, kind in zip(cut_geo, cut_kind) if kind != 'road'])

    for name, record in records.items():
        station = stations[name]
        if station['matched']:
            continue
        ref = record.get('exit')
        origin = Point(next(xy for _, xy, label, _ in station['exits'] if label == ref) if ref else station['xy'])
        allowance = record.get('allowance', 45)
        for way in record['ways']:
            index, line = min(segments[way], key=lambda entry: entry[1].distance(origin))
            along = line.project(origin)
            target = line.interpolate(along)
            link = LineString([origin, target])
            if link.length > record.get('max_gap', 235) or any(
                link.intersection(hard.geometries[i]).length > 2
                for i in hard.query(link, predicate='intersects')
            ) or any(
                link.intersection(barriers.geometries[i]).distance(target) > 2
                for i in barriers.query(link, predicate='crosses')
            ):
                raise ValueError(f'站前接驳与固定路网快照不符 {name}, OSM way {way}')

            # Allow time on the public concourse or around the station building.
            # The route starts on the mapped network, with that distance charged.
            cost = ceil(link.length * 1.25) + allowance
            a, b, _, _, length, forward, reverse, *_ = edges[index]
            if forward and cost + along < seeds.get(a, (float('inf'), None))[0]:
                seeds[a] = cost + along, name
            if reverse and cost + length - along < seeds.get(b, (float('inf'), None))[0]:
                seeds[b] = cost + length - along, name
            snaps[index].append((along, cost, name))
            station['matched'].append((tuple(origin.coords[0]), ref or '站区', '站前接驳估算', cost))
            station['estimated_approach'] = True

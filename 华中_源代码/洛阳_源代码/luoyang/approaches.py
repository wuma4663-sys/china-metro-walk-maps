"""Join audited metro exits and the public rail concourse to mapped walking edges."""

from collections import defaultdict
import json
from math import ceil

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from common import folder


def approach_records():
    data = json.loads((folder / 'approaches.json').read_text(encoding='utf-8'))
    for name, entries in data['surface_links'].items():
        for ref, way in entries.items():
            yield name, ref, way, 10, 85
    hub = data['hub']
    for way in hub['ways']:
        yield hub['station'], None, way, hub['allowance'], 100


def connect_approaches(stations, edges, polygons, cut_geo, cut_kind, seeds, snaps):
    records = list(approach_records())
    needed = {record[2] for record in records}
    walking_ways = defaultdict(list)
    for index, edge in enumerate(edges):
        if edge[7] and edge[9] in needed:
            walking_ways[edge[9]].append((index, LineString(edge[2:4])))

    hard = STRtree([geometry for kind in ('water','restricted') for _,_,geometry in polygons[kind]])
    cuts = STRtree(cut_geo)
    buildings = STRtree([geometry for _,_,geometry in polygons['building']])
    for name, ref, way, allowance, max_gap in records:
        station = stations[name]
        origin_xy = next(xy for _,xy,label,source in station['exits'] if label==ref and source=='OSM') if ref else station['xy']
        origin = Point(origin_xy)
        index, line = min(walking_ways[way], key=lambda entry: entry[1].distance(origin))
        along = line.project(origin)
        target = line.interpolate(along)
        link = LineString([origin, target])

        for tree, maximum in ((hard, 2), (buildings, 25)):
            if any(link.intersection(tree.geometries[i]).length > maximum
                   for i in tree.query(link, predicate='intersects')):
                raise ValueError(f'站前接驳穿过障碍物 {name} {ref or "站区"}, OSM way {way}')
        if link.length > max_gap or any(
            (ref or cut_kind[i] != 'road') and link.intersection(cuts.geometries[i]).distance(target) > 2
            for i in cuts.query(link, predicate='crosses')
        ):
            raise ValueError(f'站前接驳与固定路网快照不符 {name} {ref or "站区"}, OSM way {way}')

        # Charge the approach distance before spreading from the public walking edge.
        cost = ceil(link.length * 1.25) + allowance
        a, b, _, _, length, forward, reverse, *_ = edges[index]
        if forward and cost + along < seeds.get(a, (float('inf'), None))[0]:
            seeds[a] = cost + along, name
        if reverse and cost + length - along < seeds.get(b, (float('inf'), None))[0]:
            seeds[b] = cost + length - along, name
        snaps[index].append((along, cost, name))
        station['matched'].append((origin_xy, ref or '站区', '站前接驳估算', cost))
        station['estimated_approach'] = True

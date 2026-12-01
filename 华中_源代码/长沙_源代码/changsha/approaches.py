"""Join audited metro exits and the public rail concourse to mapped walking edges."""

from collections import defaultdict
import json
from math import ceil

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from common import folder


def approach_records():
    data = json.loads((folder / 'approaches.json').read_text(encoding='utf-8'))
    for name, links in data['known_links'].items():
        for link in links:
            yield name, link['exit'], link['way'], link.get('allowance', 10), link.get('max_gap', 85), link.get('building_limit', 25)
    for name, area in data['station_areas'].items():
        for way in area['ways']:
            yield name, None, way, area.get('allowance', 45), area.get('max_gap', 235), 25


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
    for name, ref, way, allowance, max_gap, building_limit in records:
        station = stations[name]
        origin_xy = station['xy']
        if ref is not None:
            origin_xy = next(xy for node,xy,label,source in station['exits']
                             if ref in (node,label) and source=='OSM')
        origin = Point(origin_xy)
        index, line = min(walking_ways[way], key=lambda entry: entry[1].distance(origin))
        along = line.project(origin)
        target = line.interpolate(along)
        link = LineString([origin, target])

        for tree, maximum in ((hard, 2), (buildings, building_limit)):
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
        station['matched'].append((origin_xy, str(ref) if ref else '站区', '站前接驳估算', cost))
        station['estimated_approach'] = True

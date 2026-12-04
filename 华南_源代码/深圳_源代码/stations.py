import json
import math
import re
from collections import defaultdict

from extract_imports import Point, Polygon, LineString, hypot
from pyproj import Transformer

projection = Transformer.from_crs(4326, 32650, always_xy=True)


def project_gcj(lon, lat):
    x, y = lon - 105, lat - 35
    lat_delta = (
        -100 + 2*x + 3*y + .2*y*y + .1*x*y + .2*math.sqrt(abs(x))
        + (20*math.sin(6*x*math.pi) + 20*math.sin(2*x*math.pi))*2/3
        + (20*math.sin(y*math.pi) + 40*math.sin(y*math.pi/3))*2/3
        + (160*math.sin(y*math.pi/12) + 320*math.sin(y*math.pi/30))*2/3
    )
    lon_delta = (
        300 + x + 2*y + .1*x*x + .1*x*y + .1*math.sqrt(abs(x))
        + (20*math.sin(6*x*math.pi) + 20*math.sin(2*x*math.pi))*2/3
        + (20*math.sin(x*math.pi) + 40*math.sin(x*math.pi/3))*2/3
        + (150*math.sin(x*math.pi/12) + 300*math.sin(x*math.pi/30))*2/3
    )
    angle = math.radians(lat)
    magic = 1 - .006693421622965943 * math.sin(angle)**2
    lat_delta = lat_delta*180 / (6378245*(1-.006693421622965943)/(magic**1.5)*math.pi)
    lon_delta = lon_delta*180 / (6378245/math.sqrt(magic)*math.cos(angle)*math.pi)
    return projection.transform(lon-lon_delta, lat-lat_delta)


def clean_name(value):
    value = re.split(r'[（(]\d+号线[)）]', value)[0]
    return value.replace('・', '·').strip()


def real_stations(points, ways, relations, district, *, map_data, supplemental_files, max_entrance_distance=335):
    listed = defaultdict(list)
    for line in map_data['l']:
        for st in line['st']:
            position = project_gcj(*map(float, st['sl'].split(',')))
            if district.distance(Point(position)) <= 1700:
                listed[clean_name(st['n'])].append((line['ln'], position, st['poiid']))
    output = {}
    candidate_centers = defaultdict(list)
    for x, y, tags in points.values():
        if tags.get('railway') == 'station':
            candidate_centers[clean_name(tags.get('name', ''))].append((x, y))
    way_index = {i:(tags, coords) for i,tags,_,coords in ways if tags.get('railway') == 'station'}
    source_by_id = {}
    station_areas = defaultdict(list)
    for rid,tags,members in relations:
        if tags.get('public_transport')=='stop_area':
            station_areas[clean_name(tags.get('name',''))].append(members)
    for name, entries in listed.items():
        line_names = list(dict.fromkeys(line for line,_,_ in entries))
        geo_reference = entries[0][1]
        relevant = set()
        centers = []
        for members in station_areas[name]:
            current = []
            entries_in_area = []
            for kind, ref, role in members:
                if kind == 'n' and ref in points:
                    x,y,t = points[ref]
                    if t.get('railway') == 'subway_entrance':
                        entries_in_area.append(ref)
                    elif role in ('station', 'stop', 'stop_position') or t.get('railway') in ('station','stop'):
                        current.append((0 if role=='station' or t.get('railway')=='station' else 1,(x,y)))
                if kind == 'w' and role == 'station' and ref in way_index:
                    _, coords = way_index[ref]
                    shape = Polygon(coords) if len(coords)>3 and coords[0]==coords[-1] else LineString(coords)
                    current.append((0,tuple(shape.centroid.coords)[0]))
            if not current or min(hypot(x-gx,y-gy) for _,(x,y) in current for _,(gx,gy),_ in entries)>570:
                continue
            centers.extend(current)
            relevant.update(entries_in_area)
        if centers:
            best_center = min(centers,key=lambda a:(a[0],hypot(a[1][0]-geo_reference[0],a[1][1]-geo_reference[1])))[1]
        else:
            matches = [(x,y) for x,y in candidate_centers[name]
                       if hypot(x-geo_reference[0],y-geo_reference[1])<450]
            best_center = min(matches,key=lambda xy:hypot(xy[0]-geo_reference[0],xy[1]-geo_reference[1]),default=geo_reference)
        output[name] = {'xy':best_center, 'lines':line_names, 'poi':entries[0][2], 'exits':[]}
        source_by_id.update((ref,name) for ref in relevant)
    for identifier,(x,y,t) in points.items():
        if t.get('railway') != 'subway_entrance' or t.get('disused') == 'yes' or t.get('access') in {'no', 'private'}:
            continue
        name = source_by_id.get(identifier)
        if name is None:
            nearest = min(output,key=lambda key:hypot(x-output[key]['xy'][0],y-output[key]['xy'][1]))
            a,b = output[nearest]['xy']
            if hypot(x-a,y-b) < max_entrance_distance:
                name = nearest
        if name is not None:
            output[name]['exits'].append((identifier,(x,y),t.get('ref',''), 'OSM'))
    supplemental = []
    for extra in supplemental_files:
        if extra.exists():
            supplemental.extend(json.loads(extra.read_text(encoding='utf-8')))
    if supplemental:
        for i,item in enumerate(supplemental):
            name = item['station']
            if name not in output:
                continue
            if 'node' in item:
                xy = points[item['node']][:2]
                ident = item['node']
            elif 'xy' in item:
                xy = tuple(item['xy'])
                ident = -1000-i
            else:
                map_transform = project_gcj if item.get('crs')=='gcj02' else projection.transform
                xy = map_transform(item['lon'],item['lat'])
                ident = -1000-i
            center = output[name]['xy']
            radius = 180 if name.endswith('(云巴1号线)') else 680
            if hypot(xy[0]-center[0],xy[1]-center[1]) <= radius and all(
                hypot(xy[0]-x,xy[1]-y)>item.get('minimum_separation',10) for _,(x,y),_,_ in output[name]['exits']
            ):
                output[name]['exits'].append((ident,xy,item['exit'],item['source']))
    return output

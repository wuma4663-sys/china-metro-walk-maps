import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'福田区', '罗湖区', '盐田区', '南山区', '宝安区', '龙岗区', '龙华区',
             '坪山区', '光明区', '大鹏新区'}
GEO_EXTENT = (113.49, 22.32, 114.73, 23.03)
TRAM_STOPS = (
    '清湖', '清龙', '清湖学校', '梅龙北', '碧澜', '文澜', '大和', '世纪广场',
    '锦鲤', '河西', '观城', '大布头', '河东', '石角头', '新澜',
    '东庵', '高新区西', '高新区', '高新区东', '下围',
)


def sources():
    return json.loads((folder / 'amap.json').read_text(encoding='utf-8'))


def read_model():
    with (folder / 'extract.pkl').open('rb') as source:
        return pickle.load(source)


def select_stations(nodes, ways, relations, city):
    stops = real_stations(
        nodes, ways, relations, city, map_data=sources(),
        supplemental_files=[folder / 'exits.json'],
        max_entrance_distance=345,
    )
    add_tram_stops(stops, nodes)
    return stops


def add_tram_stops(stations, nodes):
    platforms = defaultdict(list)
    for oid, (x, y, tags) in nodes.items():
        name = (tags.get('name:zh') or tags.get('name') or '').removesuffix('站')
        if name not in TRAM_STOPS:
            continue
        if tags.get('railway') == 'tram_stop' or (
            tags.get('light_rail') == 'yes' and tags.get('public_transport') == 'stop_position'
        ) or (
            tags.get('tram') == 'yes' and tags.get('public_transport') == 'platform'
        ):
            platforms[name].append((oid, (x, y)))
    if set(platforms) != set(TRAM_STOPS):
        raise ValueError(f'龙华有轨电车站位缺失：{set(TRAM_STOPS) - platforms.keys()}')
    for name in TRAM_STOPS:
        points = platforms[name]
        center = tuple(np.mean([xy for _, xy in points], axis=0))
        station = stations.setdefault(name, {'xy': center, 'lines': [], 'poi': None, 'exits': []})
        station['lines'].append('龙华有轨电车')
        costs = station.setdefault('access_costs', {})
        for oid, xy in points:
            connector = -oid
            station['exits'].append((connector, xy, '有轨电车进站', 'OSM 站位接驳估算'))
            # Include an allowance for the ramp or steps between street and platform.
            costs[connector] = 35

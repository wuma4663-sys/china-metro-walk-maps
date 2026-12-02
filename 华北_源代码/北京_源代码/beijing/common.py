import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'东城区', '西城区', '朝阳区', '丰台区', '石景山区', '海淀区', '门头沟区', '房山区',
             '通州区', '顺义区', '昌平区', '大兴区', '怀柔区', '平谷区', '密云区', '延庆区'}
GEO_EXTENT = (115.25, 39.36, 117.65, 41.13)
TRAM_STOPS = (
    '定海园', '定海园西', '经海一路', '亦创会展中心', '荣昌东街', '亦庄同仁', '鹿圈东',
    '泰河路', '九号村', '四海庄', '太和桥北', '瑞合庄', '融兴街', '屈庄',
)
TRAM_ACCESS = '站台接驳估算'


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
    add_tram_approaches(stops, nodes)
    return stops


def add_tram_approaches(stations, nodes):
    # The operator's open stop list and OSM's platform-side stop positions.
    # The boarding point lies on the track. Each direction is connected to
    # its own side of the street without crossing the opposite track.
    points = defaultdict(list)
    for oid, (x, y, tags) in nodes.items():
        if (tags.get('tram') == 'yes' and tags.get('railway') == 'tram_stop'
                and tags.get('name') in TRAM_STOPS and 39.69 < projection.transform(x, y, direction='INVERSE')[1] < 39.82):
            points[tags['name']].append((oid, (x, y)))
    assert set(points) == set(TRAM_STOPS), set(TRAM_STOPS) - points.keys()
    for name in TRAM_STOPS:
        platforms = points[name]
        if name not in stations:
            center = tuple(np.mean([xy for _, xy in platforms], axis=0))
            stations[name] = {'xy':center, 'lines':[], 'poi':None, 'exits':[]}
        target = stations[name]
        target['lines'].append('亦庄 T1 线')
        access_costs = target.setdefault('access_costs', {})
        for oid, xy in platforms:
            connector = -oid
            target['exits'].append((connector, xy, '站台进站通道', TRAM_ACCESS))
            # Include a walking allowance for the unmapped ramp or steps.
            access_costs[connector] = 35

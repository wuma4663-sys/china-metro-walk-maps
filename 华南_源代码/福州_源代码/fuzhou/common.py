import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations

CODES = {
    '350102': '鼓楼区', '350103': '台江区', '350104': '仓山区',
    '350111': '晋安区', '350105': '马尾区', '350112': '长乐区',
    '350121': '闽侯县', '350122': '连江县', '350123': '罗源县',
    '350124': '闽清县', '350125': '永泰县', '350128': '平潭县',
    '350181': '福清市',
}
DISTRICTS = set(CODES.values())
GEO_EXTENT = (118.22, 25.05, 120.50, 26.75)


def sources():
    return json.loads((folder / 'amap.json').read_text(encoding='utf-8'))


def read_model():
    with (folder / 'extract.pkl').open('rb') as source:
        stamp, districts, nodes, ways, polygons, relations, municipal, background = pickle.load(source)
    extras = json.loads((folder / 'boundary-overrides.geojson').read_text(encoding='utf-8'))
    for feature in extras['features']:
        info = feature['properties']
        geom = shapely.transform(shapely.geometry.shape(feature['geometry']), projection.transform, interleaved=False)
        if geom.is_empty or not geom.is_valid:
            raise ValueError(f'Invalid boundary geometry: {info["name"]}')
        if info['name'] in DISTRICTS:
            districts[info['name']] = (info['osm_relation'], geom)
        else:
            municipal = (info['osm_relation'], geom)
    return stamp, districts, nodes, ways, polygons, relations, municipal, background


def select_stations(nodes, ways, relations, city):
    return real_stations(
        nodes, ways, relations, city, map_data=sources(),
        supplemental_files=[folder / 'exits.json'],
        max_entrance_distance=345,
    )

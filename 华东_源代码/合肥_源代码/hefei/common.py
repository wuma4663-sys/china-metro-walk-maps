import json

from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'瑶海区', '庐阳区', '蜀山区', '包河区', '长丰县', '肥东县', '肥西县', '庐江县', '巢湖市'}
GEO_EXTENT = (116.45, 30.88, 118.15, 32.80)


def sources():
    return json.loads((folder / 'amap.json').read_text(encoding='utf-8'))


def read_model():
    with (folder / 'extract.pkl').open('rb') as source:
        return pickle.load(source)


def select_stations(nodes, ways, relations, city):
    stations = real_stations(
        nodes, ways, relations, city, map_data=sources(),
        supplemental_files=[folder / 'exits.json'],
        hub_access_enabled=False, max_entrance_distance=350,
    )
    closed = {'省中医院西区': {'B'}, '合肥西站': {'E', 'F', 'J'}}
    for name, refs in closed.items():
        station = stations[name]
        station['exits'] = [entry for entry in station['exits'] if entry[2].rstrip('口').upper() not in refs]
    return stations

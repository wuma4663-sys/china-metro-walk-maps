import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'崇川区', '通州区', '海门区', '如东县', '启东市', '如皋市', '海安市'}
GEO_EXTENT = (119.78, 31.25, 122.48, 33.04)
UNAVAILABLE_EXITS = {'崇州大道': {'5'}, '图书馆': {'6'}, '南通西站': {'3', '4'}}
EXIT_IN_NAME = re.compile(r'(\d+[A-Z]?)\s*(?:号)?(?:出入口|出口|入口|口)', re.IGNORECASE)


def sources():
    return json.loads((folder / 'amap.json').read_text(encoding='utf-8'))


def read_model():
    with (folder / 'extract.pkl').open('rb') as source:
        return pickle.load(source)


def select_stations(nodes, ways, relations, city):
    stations = real_stations(
        nodes, ways, relations, city, map_data=sources(),
        supplemental_files=[folder / 'exits.json'],
        hub_access_enabled=False, max_entrance_distance=365,
    )
    for name, station in stations.items():
        available = []
        for identifier, xy, ref, source in station['exits']:
            if not ref and identifier in nodes:
                label = EXIT_IN_NAME.search(nodes[identifier][2].get('name', ''))
                if label:
                    ref = label[1]
            number = re.match(r'\d+', ref)
            if number and number[0] in UNAVAILABLE_EXITS.get(name, ()):
                continue
            available.append((identifier, xy, ref, source))
        station['exits'] = available
    return stations

import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'德惠市', '九台区', '宽城区', '南关区', '农安县', '双阳区', '榆树市', '公主岭市', '朝阳区', '二道区', '绿园区'}
GEO_EXTENT = (123.92, 42.84, 127.28, 45.47)
UNAVAILABLE_EXITS = {}
EXIT_IN_NAME = re.compile(r'([A-Z]\d*|\d+[A-Z]?)\s*(?:号)?(?:出入口|出口|入口|口)', re.IGNORECASE)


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
            ref = ref.strip().upper()
            if ref in UNAVAILABLE_EXITS.get(name, ()):
                continue
            available.append((identifier, xy, ref, source))
        station['exits'] = available
    return stations

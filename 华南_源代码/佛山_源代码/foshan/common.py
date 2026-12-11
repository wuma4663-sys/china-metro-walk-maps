import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'禅城区', '南海区', '顺德区', '三水区', '高明区'}
GEO_EXTENT = (112.2, 22.52, 113.58, 23.67)
UNAVAILABLE_EXITS = {'东平': {'D'}}
OTHER_STATION_EXITS = {
    # The separately mapped tram and intercity entrances serve adjacent stations.
    '𧒽岗': {9025770619, 9025770620, 9025770621, 9025770622},
    '林岳东': {11282809155, 11282809158},
    '东平': {14039038257, 14039038260, 14039038263, 14039038272},
}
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
        hub_access_enabled=False, max_entrance_distance=275,
    )
    for name, station in stations.items():
        available = []
        for identifier, xy, ref, source in station['exits']:
            if identifier in OTHER_STATION_EXITS.get(name, ()):
                continue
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

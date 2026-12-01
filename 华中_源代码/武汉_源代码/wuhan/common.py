import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'新洲区', '武昌区', '江夏区', '黄陂区', '蔡甸区', '东西湖区', '江岸区', '青山区', '洪山区', '汉南区', '江汉区', '硚口区', '汉阳区'}
GEO_EXTENT = (113.59, 29.89, 115.19, 31.51)
# Wuhan Metro's 25 November 2026 service notice, effective on the map date.
UNAVAILABLE_EXITS = {'街道口': {'B'}, '青鱼嘴': {'A'}, '岳家嘴': {'D'}}
# The latter two OSM nodes are unlabeled. Match the published surface locations.
EXIT_REF_BY_NODE = {5227950243: 'A', 5227950249: 'D'}
EXIT_IN_NAME = re.compile(r'([A-Z]\d*|\d+[A-Z]?)\s*(?:号)?(?:出入口|出口|入口|口)', re.IGNORECASE)


# OSM's Hannan relation follows the development zone's management footprint.
# The city's administrative affiliation places these three street areas in Caidian.
CAIDIAN_STREETS = {3117661: '军山街道', 3117662: '沌口街道', 17438343: '沌阳街道'}


def restore_caidian_boundary(districts, street_boundaries):
    hannan_id, hannan = districts['汉南区']
    caidian_id, caidian = districts['蔡甸区']
    streets = shapely.union_all([street_boundaries[oid] for oid in CAIDIAN_STREETS])
    transfer = streets.intersection(hannan)
    if transfer.area / streets.area < .985:
        raise ValueError('The three Caidian street boundaries no longer fit the pinned Hannan relation')
    districts['汉南区'] = hannan_id, hannan.difference(transfer)
    districts['蔡甸区'] = caidian_id, caidian.union(transfer)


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
            ref = ref.strip().upper() or EXIT_REF_BY_NODE.get(identifier, '')
            if not ref and identifier in nodes:
                label = EXIT_IN_NAME.search(nodes[identifier][2].get('name', ''))
                if label:
                    ref = label[1].upper()
            if ref in UNAVAILABLE_EXITS.get(name, ()):
                continue
            available.append((identifier, xy, ref, source))
        station['exits'] = available
    return stations

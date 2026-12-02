import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'和平区', '沈河区', '大东区', '皇姑区', '铁西区', '苏家屯区', '浑南区',
             '沈北新区', '于洪区', '辽中区', '康平县', '法库县', '新民市'}
GEO_EXTENT = (122.0, 41.03, 124.38, 43.20)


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
    return stops

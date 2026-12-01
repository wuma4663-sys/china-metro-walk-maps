import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {'中原区', '二七区', '管城回族区', '金水区', '上街区', '惠济区',
             '中牟县', '巩义市', '荥阳市', '新密市', '新郑市', '登封市'}
GEO_EXTENT = (112.37, 34.13, 114.30, 35.14)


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

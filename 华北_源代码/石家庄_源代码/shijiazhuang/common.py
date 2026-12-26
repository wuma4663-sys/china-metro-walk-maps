import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations

CITY = '石家庄市'
DISTRICTS = set('长安区 桥西区 新华区 井陉矿区 裕华区 藁城区 鹿泉区 栾城区 井陉县 正定县 行唐县 灵寿县 高邑县 深泽县 赞皇县 无极县 平山县 元氏县 赵县 辛集市 晋州市 新乐市'.split())
GEO_EXTENT = (113.30, 37.36, 115.47, 38.82)



def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def read_model():
    with (folder/'extract.pkl').open('rb') as source:
        return pickle.load(source)


def study_area(city,districts):
    return city


def select_stations(nodes, ways, relations, city):
    stations = real_stations(
        nodes, ways, relations, city, map_data=sources(),
        supplemental_files=[folder/'exits.json'],
        max_entrance_distance=345,
    )
    access = json.loads((folder/'station-access.json').read_text(encoding='utf-8'))
    for name, record in access.items():
        stations[name]['approaches'] = record['approaches']
    return stations


def load_towns(city, basemap):
    file = folder / 'townships.geojson'
    data = json.loads(file.read_text(encoding='utf-8'))
    return [
        (f['properties']['code'], f['properties']['name'],
         shapely.transform(shapely.geometry.shape(f['geometry']), projection.transform,
                           interleaved=False).intersection(city))
        for f in data['features']
    ], data['description']

import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations

CITY_RELATION = 2782246
COUNTY_RELATIONS = {
    2783470:'南明区',2783475:'云岩区',2783468:'花溪区',2783472:'乌当区',
    2783466:'白云区',2783467:'观山湖区',2783469:'开阳县',2783473:'息烽县',
    2783474:'修文县',2783471:'清镇市',2782247:'平坝区',
}
DISTRICTS = set(COUNTY_RELATIONS.values()) - {'平坝区'}
GEO_EXTENT = (105.91,26.08,107.38,27.53)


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
    if file.is_file():
        data = json.loads(file.read_text(encoding='utf-8'))
        return [
            (f['properties']['code'], f['properties']['name'],
             shapely.transform(shapely.geometry.shape(f['geometry']), projection.transform,
                               interleaved=False).intersection(city))
            for f in data['features']
        ], data['description']
    current = {'马铃布依族苗族乡', '红枫湖镇'}
    return [
        (str(oid), name, geom.intersection(city))
        for oid, name, geom in basemap['towns']
        if name in current and city.covers(geom.representative_point())
    ], 'OSM 镇街边界仅局部收录'

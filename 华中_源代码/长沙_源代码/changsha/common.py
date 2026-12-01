import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))
from extract_imports import *
from stations import clean_name, real_stations, project_gcj, projection

DISTRICTS = {'芙蓉区','天心区','岳麓区','开福区','雨花区','望城区','长沙县','浏阳市','宁乡市'}
GEO_EXTENT = (111.70,27.76,114.44,28.85)
XIANGTAN_STOPS = {'湘潭北站','船形山','黄家湾'}


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def city_shape(districts, municipal):
    return municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])


def external_area(city, basemap):
    line = next(line for line in sources()['l'] if line['ln'] == '3号线')
    centers = [project_gcj(*map(float, s['sl'].split(','))) for s in line['st']
               if clean_name(s['n']) in XIANGTAN_STOPS]
    assert len(centers) == len(XIANGTAN_STOPS)
    station_neighborhoods = shapely.union_all(shapely.buffer(shapely.points(centers),1650,quad_segs=20))
    neighbor, = basemap['xiangtan_boundary']
    return station_neighborhoods.intersection(neighbor).difference(city)


def study_area(city, basemap):
    return city.union(external_area(city,basemap))


def read_model():
    with (folder/'extract.pkl').open('rb') as file:
        return pickle.load(file)


def select_stations(nodes,ways,relations,city):
    return real_stations(
        nodes,ways,relations,city,map_data=sources(),hub_access_enabled=False,
        supplemental_files=[],
        max_entrance_distance=320,
    )

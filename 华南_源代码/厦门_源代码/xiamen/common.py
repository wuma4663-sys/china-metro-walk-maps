import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))
from extract_imports import *
from stations import clean_name, real_stations, project_gcj, projection

DISTRICTS = {'思明区', '海沧区', '湖里区', '集美区', '同安区', '翔安区'}
GEO_EXTENT = (117.72,24.25,118.60,25.00)
CROSS_STATIONS = {'角江路','角美中心','文圃路','角海路','角美东'}


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def city_shape(districts, municipal):
    return municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])


def external_area(city, basemap):
    line = next(line for line in sources()['l'] if line['ln']=='6号线')
    centers = [project_gcj(*map(float,stop['sl'].split(','))) for stop in line['st']
               if clean_name(stop['n']) in CROSS_STATIONS]
    assert len(centers)==len(CROSS_STATIONS)
    neighborhoods = shapely.union_all(shapely.buffer(shapely.points(centers),1650,quad_segs=20))
    zhangzhou, = basemap['zhangzhou_boundary']
    return neighborhoods.intersection(zhangzhou).difference(city)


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

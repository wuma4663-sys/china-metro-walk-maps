import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))
from extract_imports import *
from stations import real_stations, project_gcj, projection

DISTRICTS = {'老城区','西工区','瀍河回族区','涧西区','偃师区','孟津区','洛龙区','新安县','栾川县','嵩县','汝阳县','宜阳县','洛宁县','伊川县'}
GEO_EXTENT = (110.96,33.43,113.32,35.28)


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def city_shape(districts, municipal):
    return municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])


def read_model():
    with (folder/'extract.pkl').open('rb') as file:
        return pickle.load(file)


def select_stations(nodes,ways,relations,city):
    return real_stations(
        nodes,ways,relations,city,map_data=sources(),hub_access_enabled=False,
        supplemental_files=[],
        max_entrance_distance=320,
    )

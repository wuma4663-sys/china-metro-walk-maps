import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))
from extract_imports import *
from shapely.geometry import shape
from stations import clean_name, real_stations, project_gcj, projection

GEO_EXTENT = (105.20,28.00,110.45,32.35)


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def gazetteer():
    return json.loads((folder/'gazetteer.json').read_text(encoding='utf-8'))


def city_shape(districts, municipal):
    return municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])


def township_features(city):
    """Load township geometry with its current official code and label."""
    collection=json.loads((folder/'township-supplement.geojson').read_text(encoding='utf-8'))
    return [(f['id'],f['properties'],project_shape(f['geometry']).intersection(city)) for f in collection['features']]


def project_shape(geometry):
    return shapely.transform(shape(geometry),projection.transform,interleaved=False)


def read_model():
    with (folder/'extract.pkl').open('rb') as file:
        stamp,districts,nodes,ways,areas,relations,municipal,basemap=pickle.load(file)
    fallback=json.loads((folder/'admin-reference.geojson').read_text(encoding='utf-8'))
    for feature in fallback['features']:
        name=feature['properties']['name']
        record=(feature['id'],project_shape(feature['geometry']))
        if name=='重庆市':
            municipal=municipal or record
        else:
            districts.setdefault(name,record)
    return stamp,districts,nodes,ways,areas,relations,municipal,basemap


def select_stations(nodes,ways,relations,city):
    return real_stations(
        nodes,ways,relations,city,map_data=sources(),hub_access_enabled=False,
        supplemental_files=[folder/'exits.json'],
        max_entrance_distance=320,
    )

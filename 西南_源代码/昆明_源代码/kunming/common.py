import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))
from extract_imports import *
from shapely.geometry import shape
from stations import clean_name, real_stations, project_gcj, projection

DISTRICTS = {'东川区', '五华区', '呈贡区', '安宁市', '官渡区', '宜良县', '富民县', '寻甸回族彝族自治县', '嵩明县', '晋宁区', '盘龙区', '石林彝族自治县', '禄劝彝族苗族自治县', '西山区'}
GEO_EXTENT = (101.75, 24.12, 103.90, 26.65)


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def city_shape(districts, municipal):
    return municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])


def township_features(city):
    """Return underlying township shapes and the portions inside the map."""
    scope=city
    collection=json.loads((folder/'township-boundaries.geojson').read_text(encoding='utf-8'))
    townships=[]
    for feature in collection['features']:
        identifier=feature['id']
        if feature['properties']['source'] != 'OpenStreetMap':
            identifier=-identifier
        name=feature['properties']['name']
        geometry=shapely.transform(shape(feature['geometry']),projection.transform,interleaved=False)
        townships.append((identifier,name,geometry))
    result=[]
    for identifier,name,geometry in sorted(townships,key=lambda item:item[0]):
        if not scope.intersects(geometry):
            continue
        visible=scope.intersection(geometry)
        if visible.area>=30000:
            result.append((identifier,name,geometry,visible))
    return result


def read_model():
    with (folder/'extract.pkl').open('rb') as file:
        return pickle.load(file)


def select_stations(nodes,ways,relations,city):
    stations = real_stations(
        nodes,ways,relations,city,map_data=sources(),hub_access_enabled=False,
        supplemental_files=[],
        max_entrance_distance=320,
    )
    return stations

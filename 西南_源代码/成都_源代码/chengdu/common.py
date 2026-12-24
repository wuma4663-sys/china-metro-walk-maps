import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))
from extract_imports import *
from shapely.geometry import shape
from stations import clean_name, real_stations, project_gcj, projection

DISTRICTS = {'新津区', '武侯区', '蒲江县', '青白江区', '金牛区', '温江区', '锦江区', '双流区', '郫都区', '新都区', '邛崃市', '都江堰市', '简阳市', '龙泉驿区', '崇州市', '成华区', '大邑县', '彭州市', '金堂县', '青羊区'}
GEO_EXTENT = (102.80, 30.00, 105.10, 31.48)
TRANSFER_ONLY = {'天府站'}


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def city_shape(districts, municipal):
    return municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])


def external_centers(city, basemap):
    ziyang, = basemap['ziyang_boundary']
    outside={}
    for line in sources()['l']:
        for stop in line['st']:
            xy=project_gcj(*map(float,stop['sl'].split(',')))
            p=Point(xy)
            if city.covers(p):
                continue
            if not ziyang.covers(p):
                raise ValueError(f"运营站 {stop['n']} 未落在成都或资阳")
            outside.setdefault(clean_name(stop['n']),xy)
    return outside


def external_area(city, basemap):
    ziyang, = basemap['ziyang_boundary']
    points=shapely.points(list(external_centers(city,basemap).values()))
    neighborhoods=shapely.union_all(shapely.buffer(points,1650,quad_segs=20))
    return neighborhoods.intersection(ziyang).difference(city)


def study_area(city, basemap):
    return city.union(external_area(city,basemap))


def township_features(city, basemap):
    """Return underlying township shapes and the portions inside the map."""
    scope=study_area(city,basemap)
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
    for name in TRANSFER_ONLY:
        stations[name]['exits'] = []
    return stations

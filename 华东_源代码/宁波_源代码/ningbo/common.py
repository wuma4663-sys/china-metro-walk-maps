import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations


DISTRICTS = {
    '海曙区', '江北区', '北仑区', '镇海区', '鄞州区', '奉化区',
    '象山县', '宁海县', '余姚市', '慈溪市',
}
GEO_EXTENT = (120.62, 28.72, 122.92, 31.02)


def sources():
    return json.loads((folder / 'amap.json').read_text(encoding='utf-8'))


def read_model():
    with (folder / 'extract.pkl').open('rb') as source:
        return pickle.load(source)


def select_stations(nodes, ways, relations, city):
    return real_stations(
        nodes, ways, relations, city, map_data=sources(),
        supplemental_files=[folder / 'exits.json'],
        hub_access_enabled=False, max_entrance_distance=365,
    )

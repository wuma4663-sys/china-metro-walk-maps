import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent))

from extract_imports import *
from stations import project_gcj, projection, real_stations

CITY_RELATION = 3464319
TOWN_RELATIONS = {
    4424333: '莞城街道', 5665476: '东城街道', 5665119: '万江街道', 5665398: '南城街道',
    5665266: '石龙镇', 5665567: '石排镇', 5665522: '茶山镇', 5665593: '企石镇',
    5665596: '桥头镇', 5665827: '东坑镇', 5665814: '横沥镇', 5665802: '常平镇',
    5664991: '虎门镇', 5664999: '长安镇', 5664242: '沙田镇', 5665086: '厚街镇',
    5665550: '寮步镇', 5665068: '大岭山镇', 5665660: '大朗镇', 5665673: '黄江镇',
    5665803: '樟木头镇', 4590392: '谢岗镇', 5665776: '塘厦镇', 4590333: '清溪镇',
    4424350: '凤岗镇', 5664241: '麻涌镇', 5664243: '中堂镇', 5665167: '高埗镇',
    5665229: '石碣镇', 5665113: '望牛墩镇', 5665109: '洪梅镇', 5665100: '道滘镇',
}
DISTRICTS = set(TOWN_RELATIONS.values())
GEO_EXTENT = (113.42, 22.57, 114.54, 23.28)


def sources():
    return json.loads((folder/'amap.json').read_text(encoding='utf-8'))


def routing_sources():
    local = sources()['l']
    nearby = json.loads((folder/'nearby-metro.json').read_text(encoding='utf-8'))['l']
    return {'l': local + nearby}


def read_model():
    with (folder/'extract.pkl').open('rb') as source:
        return pickle.load(source)


def select_stations(nodes, ways, relations, city):
    return real_stations(
        nodes, ways, relations, city, map_data=routing_sources(),
        supplemental_files=[folder/'exits.json'],
        max_entrance_distance=345,
    )

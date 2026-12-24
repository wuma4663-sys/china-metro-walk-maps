"""Archive the OSM features used to rebuild this map after the dated PBF expires."""

import argparse
import gzip
import json
import pickle
from pathlib import Path

import shapely


folder = Path(__file__).resolve().parent
archive = folder / 'osm-input-261217.json.gz'
model = folder / 'extract.pkl'


def geometry_records(records):
    return [[oid, tags, geom.wkb_hex] for oid, tags, geom in records]


def export_archive():
    # The extraction stage produces this intermediate locally.
    with model.open('rb') as handle:
        stamp, districts, points, ways, areas, relations, municipal, basemap = pickle.load(handle)
    kept_ways = {oid for oid, *_ in ways}
    relations = [
        (oid, tags, members) for oid, tags, members in relations
        if any(kind == 'n' and ref in points or kind == 'w' and ref in kept_ways
               for kind, ref, _ in members)
    ]
    content = {
        'version': 1,
        'stamp': stamp,
        'districts': {name: [oid, geom.wkb_hex] for name, (oid, geom) in districts.items()},
        'points': list(points.items()),
        'ways': ways,
        'areas': {name: geometry_records(records) for name, records in areas.items()},
        'relations': relations,
        'municipal': [municipal[0], municipal[1].wkb_hex],
        'basemap': {name: [geom.wkb_hex for geom in geoms] for name, geoms in basemap.items()
                    if name != 'townships'},
        'townships': geometry_records(basemap['townships']),
    }
    with gzip.GzipFile(filename=archive, mode='wb', compresslevel=6, mtime=0) as handle:
        handle.write(json.dumps(content, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
    print('OSM inputs:', archive, archive.stat().st_size, 'bytes', flush=True)


def restore_model():
    with gzip.open(archive, 'rt', encoding='utf-8') as handle:
        data = json.load(handle)
    if data['version'] != 1 or data['stamp'] != '2026-12-17T21:20:51Z':
        raise ValueError('Unexpected Chengdu OSM archive format or snapshot date')
    decode_geometry = shapely.from_wkb
    districts = {name: (oid, decode_geometry(wkb)) for name, (oid, wkb) in data['districts'].items()}
    points = {oid: tuple(point) for oid, point in data['points']}
    ways = [(oid, tags, tuple(refs), tuple(map(tuple, coords)))
            for oid, tags, refs, coords in data['ways']]
    areas = {name: [(oid, tags, decode_geometry(wkb)) for oid, tags, wkb in records]
             for name, records in data['areas'].items()}
    city_id, city_wkb = data['municipal']
    municipal = city_id, decode_geometry(city_wkb)
    basemap = {name: list(decode_geometry(wkbs)) for name, wkbs in data['basemap'].items()}
    basemap['townships'] = [(oid, name, decode_geometry(wkb)) for oid, name, wkb in data['townships']]
    temporary = model.with_suffix('.tmp')
    with temporary.open('wb') as handle:
        pickle.dump((data['stamp'], districts, points, ways, areas, data['relations'], municipal, basemap),
                    handle, protocol=5)
    temporary.replace(model)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export', action='store_true', help='package a newly extracted local model')
    args = parser.parse_args()
    if args.export:
        export_archive()
    else:
        restore_model()

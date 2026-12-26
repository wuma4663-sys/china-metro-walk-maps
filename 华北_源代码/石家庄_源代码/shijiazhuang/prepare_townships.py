"""Extract and simplify the historical township overlay from a Shijiazhuang download."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
from zipfile import ZipFile

from common import folder, projection
import shapely
from shapely.geometry import mapping, shape


ARCHIVE_SHA256 = 'a3e68a2cc52b998d4d01ee86498d2e6164ccf9470b83cee41b664f1091794995'
SOURCE = 'https://map.ruiduobao.com/'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    with args.archive.open('rb') as archive:
        if file_digest(archive, 'sha256').hexdigest() != ARCHIVE_SHA256:
            raise ValueError('石家庄底图原始 ZIP 的 SHA-256 与固定版本不符')
    with ZipFile(args.archive) as archive:
        town_path, = (name for name in archive.namelist()
                      if name.startswith('乡镇/') and name.endswith('.geojson'))
        raw = json.loads(archive.read(town_path))
    entries = sorted(raw['features'], key=lambda row: str(row['properties']['code']))
    geoms = []
    for row in entries:
        geom = shape(row['geometry'])
        geom = shapely.transform(geom, projection.transform, interleaved=False)
        valid = shapely.make_valid(geom)
        polygons = [part for part in shapely.get_parts(valid)
                    if part.geom_type in {'Polygon', 'MultiPolygon'}]
        geoms.append(shapely.union_all(polygons))
    # Simplify shared edges together so neighboring polygons stay joined.
    simplified = shapely.coverage_simplify(geoms, 28)
    features = []
    for row, geom in zip(entries, simplified, strict=True):
        props = row['properties']
        geographic = shapely.transform(
            geom, lambda x, y: projection.transform(x, y, direction='INVERSE'),
            interleaved=False,
        )
        geometry = mapping(shapely.set_precision(geographic, .000001))
        features.append({
            'type': 'Feature',
            'properties': {'code': str(props['code']), 'name': props['name']},
            'geometry': geometry,
        })
    data = {
        'type': 'FeatureCollection',
        'description': '约 2020 年历史底图',
        'source': SOURCE,
        'usage': '仅供学术研究、教育学习等参考用途，禁止商用',
        'features': features,
    }
    output = folder / 'townships.geojson'
    output.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n',
                      encoding='utf-8', newline='\n')
    print(f'{len(features)} historical township and community service areas in {output}')


if __name__ == '__main__':
    main()

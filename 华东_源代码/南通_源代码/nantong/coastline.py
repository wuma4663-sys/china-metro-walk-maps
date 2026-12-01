"""Load the regional land backdrop for the Yangtze estuary and Yellow Sea."""

import shapely

from common import folder, projection


def regional_land(extent):
    geo = shapely.from_geojson((folder / 'regional-land.geojson').read_text(encoding='utf-8'))
    projected = shapely.transform(geo, projection.transform, interleaved=False)
    return projected.intersection(extent)

"""Create the land backdrop from directed OpenStreetMap coastlines."""

import numpy as np
import shapely
from shapely.geometry import box
from shapely.strtree import STRtree


def land_from_coast(coasts, extent):
    # Snap the frame and clipped edges to the same precision before polygonizing.
    frame = box(*(round(value * 10) / 10 for value in extent.bounds))
    clipped = [line.intersection(frame) for line in coasts if line.intersects(frame)]
    faces = list(shapely.get_parts(shapely.polygonize(
        shapely.get_parts(shapely.union_all([frame.boundary, *clipped], grid_size=0.1))
    )))
    if len(faces) < 2:
        raise ValueError('The snapshot does not contain enough coastline to draw Tianjin')

    # In OSM the land is on the left of each coastline in its original node order.
    # Look up the original segments so GEOS line merging cannot reverse that order.
    pairs = []
    for line in coasts:
        if line.intersects(frame):
            coords = np.asarray(line.coords)
            pairs.extend(zip(coords[:-1], coords[1:]))
    pairs = np.asarray(pairs)
    pairs = pairs[np.any(pairs[:, 0] != pairs[:, 1], axis=1)]
    vectors = pairs[:, 1] - pairs[:, 0]
    lengths = np.linalg.norm(vectors, axis=1)
    normals = np.column_stack((-vectors[:, 1], vectors[:, 0])) / lengths[:, None]
    midpoints = pairs.mean(axis=1)
    votes = np.zeros(len(faces))
    for sign in (1, -1):
        side = STRtree(shapely.points(midpoints + sign * normals))
        face_indices, segment_indices = side.query(faces, predicate='contains')
        np.add.at(votes, face_indices, sign * lengths[segment_indices])

    tree = STRtree(shapely.linestrings(pairs))
    land = []
    for face, score in zip(faces, votes):
        if abs(score) > 0.01:
            if score > 0:
                land.append(face)
            continue
        test = face.representative_point()
        a, b = pairs[tree.nearest(test)]
        cross = (b[0] - a[0]) * (test.y - a[1]) - (b[1] - a[1]) * (test.x - a[0])
        if cross > 0:
            land.append(face)
    return shapely.union_all(land).intersection(extent)


def municipal_land(city, coastlines):
    # The municipal relation contains detached parts in the Bohai Sea and an
    # industrial enclave in Hebei. Keep the frame around the main Tianjin
    # landmass so the regional coastline crosses both sides of the frame.
    mainland = max(shapely.get_parts(city), key=lambda part: part.area)
    frame = box(*mainland.bounds).buffer(6500).envelope
    return land_from_coast(coastlines, frame).intersection(city)

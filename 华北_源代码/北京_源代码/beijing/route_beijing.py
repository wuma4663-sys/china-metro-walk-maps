import math

from common import *
from route import allowed,ground,construct,connect_stations,walk_distances,interval_costs


def load_routes():
    with (folder/'routes.pkl').open('rb') as f:
        return pickle.load(f)


def apply_access_evidence(stations, ways, polygons):
    evidence = json.loads((folder / 'station-access.json').read_text(encoding='utf-8'))
    for name, refs in evidence['exit_refs'].items():
        stations[name]['exits'] = [
            (oid, xy, refs.get(str(oid), ref), source)
            for oid, xy, ref, source in stations[name]['exits']
        ]
    for name, refs in evidence['closed_exits'].items():
        if name in stations:
            stations[name]['exits'] = [
                item for item in stations[name]['exits']
                if item[2].upper().removesuffix('口') not in refs
            ]
    for name, approaches in evidence['road_approaches'].items():
        stations[name]['approaches'] = approaches

    # Use only the public corridors and walkways identified in the source notes.
    # The ordinary steps and turns inside the hubs are missing from this snapshot.
    mapped_ways = {oid: (tags, LineString(xy)) for oid, tags, _, xy in ways}
    site_barriers = [geom for key in ('water', 'restricted')
                     for _, _, geom in polygons[key]]
    obstacle_index = shapely.STRtree(site_barriers)
    connector = -900000
    for name, links in evidence['hub_approaches'].items():
        station = stations[name]
        for link in links:
            candidates = [Point(xy) for oid, xy, ref, src in station['exits']
                          if ref == link['ref']]
            if not candidates:
                raise ValueError(f"缺少枢纽站口 {name} {link['ref']}")
            tags, road = mapped_ways[link['way']]
            assert allowed(tags) and ground(tags)
            entrance = min(candidates, key=road.distance)
            access = road.interpolate(road.project(entrance))
            path = LineString([entrance, access])
            assert path.length <= link['max_gap_m'], (name, path.length)
            assert not any(path.relate_pattern(site_barriers[i], 'T********')
                           for i in obstacle_index.query(path)), name
            connector -= 1
            estimate = math.ceil(path.length * 1.3 + link['extra_m'])
            station.setdefault('access_costs', {})[connector] = estimate
            station['exits'].append((connector, tuple(access.coords[0]),
                                      link['label'], '枢纽接驳估算'))


if __name__ == '__main__':
    stamp,districts,nodes,ways,polygons,relations,municipal,basemap = read_model()
    assert DISTRICTS <= districts.keys(), DISTRICTS-districts.keys()
    city = municipal[1] if municipal else shapely.union_all([g for _,g in districts.values()])
    stations=select_stations(nodes,ways,relations,city)
    apply_access_evidence(stations, ways, polygons)
    edges,junctions,cut_geo,cut_kind=construct(city,nodes,ways)
    print('Walking graph',len(edges),'edges',len(junctions),'nodes',flush=True)
    seeds,snaps,_=connect_stations(city,stations,nodes,edges,junctions,cut_geo,cut_kind,polygons)
    distances=walk_distances(edges,junctions,seeds)
    contributions=Counter()
    for index,edge in enumerate(edges):
        if edge[0] not in distances and edge[1] not in distances and index not in snaps:
            continue
        for lo,hi,_,_,_,name in interval_costs(edge,distances,snaps.get(index,())):
            if lo<hi:
                contributions[name]+=1
    print('Connected',sum(bool(s['matched']) for s in stations.values()),'stations and',len(distances),'road nodes',flush=True)
    missing=[n for n,s in stations.items() if not s['matched'] and city.distance(Point(s['xy']))<1]
    sparse=[(n,len(s['matched']),contributions[n]) for n,s in stations.items() if s['matched'] and contributions[n]<35]
    print('Stations with no routable entrance:',missing,flush=True)
    print('Stations with fewer than 35 attributed segments:',sparse,flush=True)
    print('Border stations:',[(n,round(city.distance(Point(s['xy']))),len(s['matched'])) for n,s in stations.items() if city.distance(Point(s['xy']))>1],flush=True)
    with (folder/'routes.pkl').open('wb') as f:
        pickle.dump((city,stations,edges,cut_geo,cut_kind,snaps,distances,seeds,contributions),f,protocol=5)

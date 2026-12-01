import math

from common import *
from route import construct,connect_stations,walk_distances,interval_costs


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

    # F and I open onto opposite ends of the station's public west plaza.
    # The road data omits the pedestrian paths through that plaza.
    station = stations['郑州航空港站']
    plaza_exits = [item for item in station['exits'] if item[2] in ('F', 'I')]
    station['exits'] = plaza_exits.copy()
    by_way = {oid: LineString(xy) for oid, _, _, xy in ways if oid in {1535235543, 1535235587}}
    plaza_west = 768490
    barriers = [g for kind in ('water', 'restricted') for _, _, g in polygons[kind]]
    station['access_costs'] = {}
    for count, (_, xy, ref, _) in enumerate(plaza_exits, start=1):
        road = by_way[1535235543 if ref == 'I' else 1535235587]
        access = road.interpolate(road.project(Point(xy)))
        approach = LineString([xy, (plaza_west, xy[1]), (plaza_west, access.y), access.coords[0]])
        assert not any(approach.crosses(barrier) or approach.within(barrier) for barrier in barriers)
        connector = -900000 - count
        # The surcharge accounts for the unmapped turns and route through the exit.
        station['access_costs'][connector] = math.ceil(approach.length * 1.25 + 30)
        station['exits'].append((connector, tuple(access.coords)[0], f'{ref} 口经西广场', '站前接驳估算'))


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

from common import *
from route import allowed,construct,connect_stations,walk_distances,interval_costs


def load_routes():
    with (folder/'routes.pkl').open('rb') as f:
        return pickle.load(f)


def apply_access_evidence(stations, ways):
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
    access_nodes = {
        item['node'] for records in evidence['mapped_access_nodes'].values() for item in records
    }
    positions = {
        ref: xy for _, tags, refs, coords in ways if allowed(tags)
        for ref, xy in zip(refs, coords) if ref in access_nodes
    }
    for name, records in evidence['mapped_access_nodes'].items():
        station = stations[name]
        costs = station.setdefault('access_costs', {})
        for item in records:
            node = item['node']
            station['exits'].append((node, positions[node], item['label'], 'OSM 步道接驳估算'))
            costs[node] = item['cost']

if __name__ == '__main__':
    stamp,districts,nodes,ways,polygons,relations,municipal,basemap = read_model()
    assert DISTRICTS <= districts.keys(), DISTRICTS-districts.keys()
    # Use the nine districts plus Dapeng, which define this map's mainland scope.
    city = shapely.union_all([g for _,g in districts.values()])
    stations=select_stations(nodes,ways,relations,city)
    apply_access_evidence(stations, ways)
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

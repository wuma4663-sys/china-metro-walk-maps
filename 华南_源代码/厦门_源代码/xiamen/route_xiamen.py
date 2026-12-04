from common import *
from approaches import connect_approaches
from route import construct,connect_stations,walk_distances,interval_costs


def load_routes():
    with (folder/'routes.pkl').open('rb') as handle:
        return pickle.load(handle)


def main():
    _,districts,nodes,ways,polygons,relations,municipal,basemap=read_model()
    assert DISTRICTS==districts.keys(),DISTRICTS-districts.keys()
    city=city_shape(districts,municipal)
    scope=study_area(city,basemap)
    stations=select_stations(nodes,ways,relations,scope)
    edges,junctions,cut_geo,cut_kind=construct(scope,nodes,ways)
    names={i:t['name'] for i,t,_,_ in ways if t.get('highway') and t.get('name')}
    print('Walking graph',len(edges),'edges',len(junctions),'nodes',flush=True)
    seeds,snaps,_=connect_stations(scope,stations,nodes,edges,junctions,cut_geo,cut_kind,polygons,road_names=names)
    connect_approaches(stations,edges,polygons,cut_geo,cut_kind,seeds,snaps)
    distances=walk_distances(edges,junctions,seeds)
    contributions=Counter()
    for index,edge in enumerate(edges):
        if edge[0] not in distances and edge[1] not in distances and index not in snaps:
            continue
        for lo,hi,_,_,_,name in interval_costs(edge,distances,snaps.get(index,())):
            if lo<hi:
                contributions[name]+=1
    print('Connected',sum(bool(s['matched']) for s in stations.values()),'stations and',len(distances),'road nodes',flush=True)
    print('Stations with no routable entrance:',[n for n,s in stations.items() if not s['matched']],flush=True)
    print('Estimated station approaches:',sum(s.get('estimated_approach',False) for s in stations.values()),flush=True)
    print('Stations with fewer than 20 attributed segments:',[(n,contributions[n]) for n in stations if contributions[n]<20],flush=True)
    with (folder/'routes.pkl').open('wb') as handle:
        pickle.dump((city,stations,edges,cut_geo,cut_kind,snaps,distances,seeds,contributions),handle,protocol=5)


if __name__=='__main__':
    main()

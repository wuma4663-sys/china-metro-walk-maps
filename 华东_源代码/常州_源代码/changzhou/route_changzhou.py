from common import *
from route import construct,connect_stations,walk_distances,interval_costs


def add_railway_hub_access(station, edges):
    # The metro exits lead into the underground hub. Start on the public
    # surface network and include the estimated concourse distance in the walk.
    approaches = {
        5441796634: ('北广场', 85),
        1308926063: ('竹林西路方向', 125),
        6720131678: ('客运中心方向', 165),
    }
    positions = {node: xy for a,b,u,v,*_ in edges for node,xy in ((a,u),(b,v))
                 if node in approaches}
    assert positions.keys() == approaches.keys(), '铁路枢纽接点与路网快照不一致'
    station['access_costs'] = {}
    for node,(name,distance) in approaches.items():
        station['exits'].append((node,positions[node],name,'公共通道估算'))
        station['access_costs'][node] = distance


def load_routes():
    with (folder/'routes.pkl').open('rb') as handle:
        return pickle.load(handle)


def main():
    _,districts,nodes,ways,polygons,relations,municipal,_=read_model()
    assert DISTRICTS==districts.keys(),DISTRICTS-districts.keys()
    city=city_shape(districts,municipal)
    stations=select_stations(nodes,ways,relations,city)
    edges,junctions,cut_geo,cut_kind=construct(city,nodes,ways)
    add_railway_hub_access(stations['常州火车站'],edges)
    names={i:t['name'] for i,t,_,_ in ways if t.get('highway') and t.get('name')}
    print('Walking graph',len(edges),'edges',len(junctions),'nodes',flush=True)
    seeds,snaps,_=connect_stations(city,stations,nodes,edges,junctions,cut_geo,cut_kind,polygons,road_names=names)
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
    print('Stations with fewer than 20 attributed segments:',[(n,contributions[n]) for n in stations if contributions[n]<20],flush=True)
    with (folder/'routes.pkl').open('wb') as handle:
        pickle.dump((city,stations,edges,cut_geo,cut_kind,snaps,distances,seeds,contributions),handle,protocol=5)


if __name__=='__main__':
    main()

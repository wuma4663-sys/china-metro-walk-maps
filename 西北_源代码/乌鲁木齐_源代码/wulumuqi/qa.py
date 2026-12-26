"""Validate the city scope, rendered map, and walking-network distances."""

from lxml import etree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from common import *
from coverage import pieces
from route import LIMIT
from route_wulumuqi import load_routes


def verify_distances(edges, known, seeds):
    nodes,positions,arcs={},{},{}
    for a,b,p,q,length,forward,reverse,*_ in edges:
        ia=nodes.setdefault(a,len(nodes))
        ib=nodes.setdefault(b,len(nodes))
        positions[a],positions[b]=p,q
        if forward:
            arcs[ib,ia]=min(length,arcs.get((ib,ia),np.inf))
        if reverse:
            arcs[ia,ib]=min(length,arcs.get((ia,ib),np.inf))
    source=len(nodes)
    for node,(weight,_) in seeds.items():
        arcs[source,nodes[node]]=weight
    indices=np.asarray(list(arcs))
    graph=coo_matrix((list(arcs.values()),(indices[:,0],indices[:,1])),shape=(source+1,source+1)).tocsr()
    distance=dijkstra(graph,indices=source,limit=1310)
    assert {n for n,i in nodes.items() if distance[i]<=LIMIT}==known.keys()
    assert max(abs(distance[nodes[n]]-d) for n,(d,_) in known.items())<1e-6
    return nodes,positions,distance


def verify_water(areas,tiles):
    water=shapely.union_all([g for _,_,g in areas['water'] if g.area>1e6]).buffer(-12)
    covered=0
    for bounds,area,_ in tiles:
        if area.is_empty:
            continue
        local=water.intersection(box(*bounds))
        if not local.is_empty:
            dry_shape=shapely.MultiPolygon(list(pieces(area,'Polygon')))
            wet_shape=shapely.MultiPolygon(list(pieces(local,'Polygon')))
            covered+=dry_shape.intersection(wet_shape,grid_size=.05).area
    assert covered<150,covered
    return covered


def main():
    _,districts,_,_,areas,_,_,_=read_model()
    city,stations,edges,_,_,_,known,seeds,_=load_routes()
    with (folder/'coverage.pkl').open('rb') as file:
        tiles=pickle.load(file)
    nodes,positions,distance=verify_distances(edges,known,seeds)
    print('Verified shortest walking distances for',len(known),'network vertices',flush=True)
    clip=city.buffer(.05)
    shapely.prepare(clip)
    assert set(districts)==set(gazetteer()['districts'].values())
    assert len(districts)==8
    district_union=shapely.union_all([g for _,g in districts.values()])
    assert city.difference(district_union).area/city.area<.001
    assert all(a.is_valid and clip.covers(a) and clip.covers(g) for _,a,g in tiles)
    painted=sum(a.area for _,a,_ in tiles)/1e6
    walked=sum(g.length for _,_,g in tiles)/1000
    assert painted>10 and walked>300

    access=[xy for station in stations.values() for xy,_,_,_ in station['matched']]
    spatial=cKDTree(access)
    witness=None
    for node,i in nodes.items():
        if not 1150<distance[i]<1250:
            continue
        point=Point(positions[node])
        radius=spatial.query(positions[node])[0]
        if 350<radius<910 and city.covers(point) and not any(a.covers(point) for _,a,_ in tiles):
            witness=(round(float(radius)), round(float(distance[i])))
            break
    assert witness is not None
    print('Excluded detour, metres straight line and by road:',witness,flush=True)
    wet=verify_water(areas,tiles)

    source=sources()['l']
    names={clean_name(stop['n']) for route in source for stop in route['st']}
    assert len(names)==31 and names==stations.keys()
    assert {route['ln'] for route in source}=={'1号线','2号线','机场捷运'}
    assert all(city.covers(Point(station['xy'])) for station in stations.values())
    assert {'南门','华山街','乌鲁木齐站','国际机场北'}<=names
    assert '国际机场东' not in names
    assert all(station['lines'] for station in stations.values())

    towns=township_features(city)
    assert len(towns)==111
    missing_towns=gazetteer()['townships'].keys()-{str(code) for code,_,_ in towns}
    assert {gazetteer()['townships'][c][1] for c in missing_towns}=={'河马泉街道','广兴街街道'}
    assert all(g.is_valid and clip.covers(g) and g.area>0 for _,_,g in towns)
    union=shapely.union_all([g for _,_,g in towns])
    assert union.intersection(city).area/city.area>.94

    parser=etree.XMLParser(huge_tree=True,resolve_entities=False,no_network=True)
    svg=etree.parse(str(folder/'wulumuqi-walk.svg'),parser)
    ids=svg.xpath('//@id')
    assert len(ids)==len(set(ids))
    assert set(svg.xpath('//*[@data-panel="city"]/@data-station'))==names
    assert set(svg.xpath('//@data-township'))=={str(code) for code,_,_ in towns}
    assert svg.xpath('//*[@id="town-lines"]/*') and svg.xpath('//*[@id="district-lines"]/*')
    assert svg.xpath('//*[@id="walk-area"]/*') and svg.xpath('//*[@id="walk-roads"]/*')
    assert not svg.xpath('//*[local-name()="image" or local-name()="script"]')
    assert set(svg.xpath('//*[local-name()="clipPath"]/@id'))=={
        f'{panel}-{kind}' for panel in ('city','center') for kind in ('clip','land')
    }
    missing={n for n,s in stations.items() if not s['matched']}
    estimated={n for n,s in stations.items() if s.get('estimated_approach')}
    assert missing=={'国际机场北'} and len(estimated)==13
    for kind, expected in [('none',missing),('estimated',estimated),('entrance',names-missing-estimated)]:
        assert set(svg.xpath(f'//*[@data-panel="city"][@data-approach="{kind}"]/@data-station'))==expected
    print('Verified',len(towns),'townships,',len(districts),'districts, and',len(stations),'stations.',flush=True)
    print('Coverage',round(painted,2),'km²; walking roads',round(walked,1),'km; interior water overlap',round(wet,1),'m²',flush=True)
    print('Station approaches',len(estimated),'estimated;',len(missing),'without a reliable graph link:',sorted(missing),flush=True)


if __name__=='__main__':
    main()

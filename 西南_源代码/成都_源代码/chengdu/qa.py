from common import *
from coverage import pieces
from route_chengdu import load_routes
from route import LIMIT
from stations import clean_name
from lxml import etree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

stamp,districts,_,_,areas,_,_,basemap=read_model()
city,stations,edges,_,_,_,known,seeds,_=load_routes()
with (folder/'coverage.pkl').open('rb') as f:
    tiles=pickle.load(f)

nodes,positions,arc={},{},{}


def add(a,b,weight):
    arc[a,b]=min(weight,arc.get((a,b),np.inf))


for a,b,p,q,length,forward,reverse,*_ in edges:
    ia=nodes.setdefault(a,len(nodes))
    ib=nodes.setdefault(b,len(nodes))
    positions[a],positions[b]=p,q
    if forward:
        add(ib,ia,length)
    if reverse:
        add(ia,ib,length)
super_source=len(nodes)
for node,(weight,_) in seeds.items():
    add(super_source,nodes[node],weight)
ij=np.asarray(list(arc))
sp=coo_matrix((list(arc.values()),(ij[:,0],ij[:,1])),shape=(super_source+1,super_source+1)).tocsr()
numerical=dijkstra(sp,indices=super_source,limit=1310)
assert {n for n,i in nodes.items() if numerical[i]<=LIMIT}==known.keys()
assert max(abs(numerical[nodes[n]]-d) for n,(d,_) in known.items())<1e-6
print('Verified shortest path distances for',len(known),'reachable graph nodes',flush=True)

cross_area=external_area(city,basemap)
CROSS_STATIONS=set(external_centers(city,basemap))
scope=city.union(cross_area)
clip=scope.buffer(.04)
shapely.prepare(clip)
assert DISTRICTS==districts.keys()
assert all(city.buffer(1).covers(g) for _,g in districts.values())
district_union=shapely.union_all([g for _,g in districts.values()])
assert city.difference(district_union).area<10000
assert all(a.is_valid and clip.covers(a) for _,a,_ in tiles)
assert all(clip.covers(g) for _,_,g in tiles)
painted=sum(a.area for _,a,_ in tiles)/1e6
walked=sum(g.length for _,_,g in tiles)/1000
assert painted>20 and walked>650
model_exits=[position for station in stations.values() for position,_,_,_ in station['matched']]
spatial=cKDTree(model_exits)
witness=None
for n,i in nodes.items():
    if not 1160<numerical[i]<1230:
        continue
    p=Point(positions[n])
    radius=spatial.query(positions[n])[0]
    if 500<radius<910 and city.covers(p) and not any(a.covers(p) for _,a,_ in tiles):
        witness=round(float(radius)),round(float(numerical[i]))
        break
assert witness is not None
print('Excluded model detour, metres straight-line and on network:',witness,flush=True)
major_water=shapely.union_all([g for _,_,g in areas['water'] if g.area>1e6]).buffer(-12)
from shapely.geometry import MultiPolygon
wet=0
for bounds,area,_ in tiles:
    if area.is_empty:
        continue
    lake=major_water.intersection(box(*bounds))
    if lake.is_empty:
        continue
    dry_shape=area if area.geom_type in {'Polygon','MultiPolygon'} else MultiPolygon(list(pieces(area,'Polygon')))
    wet_shape=lake if lake.geom_type in {'Polygon','MultiPolygon'} else MultiPolygon(list(pieces(lake,'Polygon')))
    wet+=dry_shape.intersection(wet_shape,grid_size=.05).area
assert wet<150,wet

doc=etree.parse(str(folder/'chengdu-walk.svg'))
assert set(doc.xpath('//@data-district'))==DISTRICTS
assert len(doc.xpath('//*[@id="district-areas"]/*'))==len(DISTRICTS)
assert not doc.xpath('//*[local-name()="image" or local-name()="script"]')
assert len(doc.xpath('//*[@id="walk-area"]/*'))>=5
assert set(doc.xpath('//*[local-name()="clipPath"]/@id'))=={
    f'{panel}-{kind}' for panel in ('city','center','ziyang') for kind in ('clip','scope')}
listed_names = {clean_name(stop['n']) for r in sources()['l'] for stop in r['st']}
assert len(sources()['l'])==17
assert len(listed_names)==364 and listed_names==stations.keys()
assert set(doc.xpath('//*[@data-panel="city"]/@data-station'))==listed_names
assert {n for n,s in stations.items() if not city.covers(Point(s['xy']))}==CROSS_STATIONS
assert len(CROSS_STATIONS)==5
assert all(cross_area.covers(Point(stations[n]['xy'])) for n in CROSS_STATIONS)
assert set(doc.xpath('//*[@data-panel="ziyang"]/@data-station'))==CROSS_STATIONS
assert sum(area.intersection(cross_area).area for _,area,_ in tiles)>10000
townships=township_features(city,basemap)
assert sum(f['properties']['parent'] in DISTRICTS for f in json.loads(
    (folder/'township-boundaries.geojson').read_text(encoding='utf-8'))['features'])==261
assert all(clip.covers(g) for _,_,_,g in townships)
township_union=shapely.union_all([g for _,_,_,g in townships])
assert city.intersection(township_union).area/city.area>.995
assert cross_area.intersection(township_union).area/cross_area.area>.97
print('Outside available township polygons:', [n for n,s in stations.items() if not township_union.covers(Point(s['xy']))],flush=True)
assert set(doc.xpath('//@data-township'))=={str(i) for i,_,_,_ in townships}
assert doc.xpath('//*[@id="township-borders"]/*')
estimated={name for name,s in stations.items() if s.get('estimated_approach')}
unconnected={name for name,s in stations.items() if not s['matched']}
assert unconnected==TRANSFER_ONLY
assert len(doc.xpath('//*[@data-panel="city"][@data-approach="estimated"]'))==len(estimated)
assert len(doc.xpath('//*[@data-panel="city"][@data-approach="none"]'))==len(unconnected)
assert len(doc.xpath('//*[@data-panel="city"][@data-approach="entrance"]'))==len(stations)-len(estimated)-len(unconnected)

print('Verified twenty district and county boundaries,',len(townships),'township geometries,',
      len(CROSS_STATIONS),'external stations and municipal clipping.',flush=True)
print('Coverage',round(painted,2),'km², reachable roads',round(walked,1),'km; water interior overlap',round(wet,1),'m²',flush=True)
print('Unconnected stations in city:',[name for name,s in stations.items() if not s['matched'] and city.covers(Point(s['xy']))],flush=True)
print('Model access points:',len(model_exits),'distinct matched stations:',sum(bool(s['matched']) for s in stations.values()),flush=True)

from common import *
from coverage import pieces
from route_guiyang import load_routes, shown_stations
from route import LIMIT
from lxml import etree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

stamp,districts,_,_,areas,_,municipal,basemap=read_model()
city,stations,edges,_,_,_,known,seeds,contributions=load_routes()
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
assert abs(int(sum(numerical<=LIMIT-1e-7))-1-len(known))<=1
assert max(abs(numerical[nodes[n]]-d) for n,(d,_) in known.items())<1e-6
print('Verified shortest path distances for',len(known),'reachable graph nodes',flush=True)

clip=city.buffer(.04)
shapely.prepare(clip)
assert all(a.is_empty or (a.is_valid and clip.covers(a)) for _,a,_ in tiles)
assert all(roads.is_empty or clip.covers(roads) for _,_,roads in tiles)
assert 7900 < city.area / 1e6 < 8150
painted=sum(a.area for _,a,_ in tiles)/1e6
walked=sum(g.length for _,_,g in tiles)/1000
assert 20 < painted < 70 and walked > 600
model_exits=[position for station in stations.values() for position,_,_,_ in station['matched']]
spatial=cKDTree(model_exits)
witness=None
for n,i in nodes.items():
    if not 1140<numerical[i]<1260:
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

doc=etree.parse(str(folder/'guiyang-walk.svg'))
assert len(doc.xpath('//*[@id="district-areas"]/*'))==len(DISTRICTS)
assert set(doc.xpath('//*[@id="district-areas"]/*/@data-name')) == DISTRICTS
assert set(doc.xpath('//@data-district')) == DISTRICTS
towns, _ = load_towns(city, basemap)
assert len(towns) == 170 and all(g.is_valid and g.area > 1000 for _, _, g in towns)
town_names = list(doc.xpath('//*[@id="town-areas"]/*/@data-town'))
assert sorted(town_names) == sorted(name for _, name, _ in towns)
town_union = shapely.union_all([g for _, _, g in towns])
town_gap = city.difference(town_union).area / 1e6
assert town_gap < 50
assert sum(g.area for _, _, g in towns) - town_union.area < 50000
shown = shown_stations(city, stations, contributions)
assert {title.split(' · ',1)[0] for title in doc.xpath('//*[local-name()="circle"]/*[local-name()="title"]/text()')} == shown
assert not doc.xpath('//*[local-name()="image" or local-name()="script"]')
assert len(doc.xpath('//*[@id="walk-area"]/*')) == sum(a.area > 1 for _,a,_ in tiles)
print('Verified 10 county-level areas and 170 historic township and community-service polygons.', flush=True)
print('Township source unaligned area within municipal boundary:', round(town_gap, 2), 'km²', flush=True)
print('Coverage',round(painted,2),'km², reachable roads',round(walked,1),'km; water interior overlap',round(wet,1),'m²',flush=True)
unconnected = [name for name,s in stations.items() if not s['matched'] and city.covers(Point(s['xy']))]
local_names = {s["n"] for line in sources()["l"] for s in line["st"]}
assert len(local_names) == 93 and shown == local_names == set(stations)
assert set(unconnected) == {'皂角坝', '贵安站', '石板哨'}
assert all(city.covers(Point(s['xy'])) for s in stations.values())
print('Unconnected stations in city:',unconnected,flush=True)
print('Model access points:',len(model_exits),'distinct matched stations:',sum(bool(s['matched']) for s in stations.values()),flush=True)

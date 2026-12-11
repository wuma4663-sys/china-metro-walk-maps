from common import *
from coastline import land_from_coast
from coverage import pieces
from route_fuzhou import load_routes
from route import LIMIT
from lxml import etree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

stamp,districts,_,_,areas,_,municipal,basemap=read_model()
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
assert abs(int(sum(numerical<=LIMIT-1e-7))-1-len(known))<=1
assert max(abs(numerical[nodes[n]]-d) for n,(d,_) in known.items())<1e-6
print('Verified shortest path distances for',len(known),'reachable graph nodes',flush=True)

clip=city.buffer(.04)
shapely.prepare(clip)
assert all(a.is_empty or (a.is_valid and clip.covers(a)) for _,a,_ in tiles)
assert all(roads.is_empty or clip.covers(roads) for _,_,roads in tiles)
land=land_from_coast(basemap['coast'],city.buffer(1500).envelope)
dry_scope=city.intersection(land)
assert 10000 < dry_scope.area/1e6 < 13500
coastal_clip=dry_scope.buffer(.04)
shapely.prepare(coastal_clip)
assert all(a.is_empty or coastal_clip.covers(a) for _,a,_ in tiles)
painted=sum(a.area for _,a,_ in tiles)/1e6
walked=sum(g.length for _,_,g in tiles)/1000
assert painted>50 and walked>1000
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

doc=etree.parse(str(folder/'fuzhou-walk.svg'))
assert set(doc.xpath('//@data-district'))==DISTRICTS
assert len(doc.xpath('//*[@id="district-areas"]/*'))==len(DISTRICTS)
shown = {name for name, s in stations.items() if city.covers(Point(s['xy'])) or s['matched']}
assert {title.split(' · ',1)[0] for title in doc.xpath('//*[local-name()="circle"]/*[local-name()="title"]/text()')} == shown
assert not doc.xpath('//*[local-name()="image" or local-name()="script"]')
assert len(doc.xpath('//*[@id="walk-area"]/*')) == sum(a.area > 1 for _,a,_ in tiles)
print('Verified all thirteen county-level boundaries; vector-only SVG.',flush=True)
print('Coverage',round(painted,2),'km², reachable roads',round(walked,1),'km; water interior overlap',round(wet,1),'m²',flush=True)
unconnected = [name for name,s in stations.items() if not s['matched'] and city.covers(Point(s['xy']))]
assert len(stations) == len({s["n"] for line in sources()["l"] for s in line["st"]})
assert set(unconnected) == {'滨海中央商务区'}
assert abs(sum(g.area for _,g in districts.values())-city.area) < 2_000_000
assert city.symmetric_difference(municipal[1]).area < 2_000_000
print('Unconnected stations in city:',unconnected,flush=True)
print('Model access points:',len(model_exits),'distinct matched stations:',sum(bool(s['matched']) for s in stations.values()),flush=True)

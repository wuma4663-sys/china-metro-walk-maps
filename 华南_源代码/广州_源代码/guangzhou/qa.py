from common import *
from coverage import pieces
from route_guangzhou import load_routes
from route import LIMIT
from lxml import etree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

stamp,districts,_,_,areas,_,_,_=read_model()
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
assert all(node in known for node, index in nodes.items() if numerical[index] < LIMIT-1e-7)
assert all(numerical[nodes[node]] <= LIMIT+1e-7 for node in known)
assert max(abs(numerical[nodes[n]]-d) for n,(d,_) in known.items())<1e-6
print('Verified shortest path distances for',len(known),'reachable graph nodes',flush=True)

clip=city.buffer(.04)
shapely.prepare(clip)
assert all(a.is_valid and clip.covers(a) for _,a,_ in tiles)
painted=sum(a.area for _,a,_ in tiles)/1e6
walked=sum(g.length for _,_,g in tiles)/1000
assert painted > 40 and walked > 1000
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

with (folder/'guangzhou-walk.svg').open('rb') as svg:
    doc=etree.parse(svg)
assert set(doc.xpath('//@data-district'))==DISTRICTS
for name, (_, boundary) in districts.items():
    assert boundary.intersection(city).area / boundary.area > .985, name
district_union = shapely.union_all([boundary for _,boundary in districts.values()])
assert district_union.symmetric_difference(city).area / city.area < .01
assert len(doc.xpath('//*[@id="district-areas"]/*'))==len(DISTRICTS)
assert not doc.xpath('//*[local-name()="image" or local-name()="script"]')
assert len(doc.xpath('//*[@id="walk-area"]/*'))>=5
assert len(stations) == 295
assert Counter(line for station in stations.values() for line in station['lines']) == {
    '1号线': 16, '2号线': 24, '3号线': 33, '4号线': 23, '5号线': 30,
    '6号线': 32, '7号线': 20, '8号线': 28, '9号线': 11, '10号线': 12,
    '11号线': 30, '12号线': 18, '13号线': 15, '14号线': 29, '18号线': 8,
    '21号线': 20, '22号线': 8, 'APM线': 9, '广佛线': 10, '佛山2号线': 1,
}
assert all(city.covers(Point(station['xy'])) for station in stations.values())
assert {'官桥', '机场南(1号航站楼)', '景泰', '鸦岗'}.isdisjoint(stations)
unconnected = {name for name,s in stations.items() if not s['matched']}
assert all(s['matched'] for s in stations.values()), unconnected
overview = doc.xpath('//*[@clip-path="url(#city-clip)"]')[0]
marks = overview.xpath('./*[local-name()="circle"]')
assert len(marks) == len(stations)
assert {mark[0].text.split(' · ')[0] for mark in marks if mark.get('fill') == '#fbfaf2'} == unconnected
assert sum(mark.get('fill') == '#a86325' for mark in marks) == sum(
    bool(station.get('estimated_approach')) for station in stations.values()
)
print('Verified eleven county-level boundaries, Guangzhou lines and Guangzhou South transfer and vector-only SVG.',flush=True)
print('Coverage',round(painted,2),'km², reachable roads',round(walked,1),'km; water interior overlap',round(wet,1),'m²',flush=True)
print('Unconnected stations in city:',[name for name,s in stations.items() if not s['matched'] and city.covers(Point(s['xy']))],flush=True)
print('Model access points:',len(model_exits),'distinct matched stations:',sum(bool(s['matched']) for s in stations.values()),flush=True)

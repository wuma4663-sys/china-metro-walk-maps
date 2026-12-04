import hashlib
import os

from common import *
import osmium
from route import allowed,DIVIDED,FENCES

codes = {
    '440303':'罗湖区', '440304':'福田区', '440305':'南山区', '440306':'宝安区',
    '440307':'龙岗区', '440308':'盐田区', '440309':'龙华区', '440310':'坪山区',
    '440311':'光明区', '440343':'大鹏新区',
}
dapeng_subdistricts = {'葵涌街道', '大鹏街道', '南澳街道'}
lon0,lat0,lon1,lat1=GEO_EXTENT


def in_area(lon,lat):
    return lon0<=lon<=lon1 and lat0<=lat<=lat1


def administrative(t):
    if t.get('boundary') not in {'administrative','political'}:
        return None
    ident = t.get('ref:admin:CN') or t.get('division_code')
    name = t.get('name:zh') or t.get('name')
    if t.get('admin_level') in {'6','7','8'} and (name in DISTRICTS or ident in codes):
        return codes.get(ident) or name
    if t.get('admin_level') in {'7','8'} and name in dapeng_subdistricts:
        return name
    if t.get('admin_level')=='5' and name=='深圳市':
        return name
    return None


def area_kind(t,from_way):
    if not from_way and administrative(t):
        return 'district'
    if t.get('natural')=='water' or t.get('waterway') in ('riverbank','dock') or t.get('landuse')=='reservoir':
        return 'water'
    if t.get('access') in {'private','no','military'} or t.get('landuse')=='military':
        return 'restricted'
    if 'building' in t and t['building'] not in ('no','construction','roof'):
        return 'building'
    if t.get('leisure') in {'park','nature_reserve','golf_course','recreation_ground'} or t.get('landuse') in {'forest','grass','village_green'}:
        return 'green'
    return None


def road_layer(t,h,r,w):
    if w in {'river','canal'} and not t.get('tunnel'):
        return 'waterline'
    if t.get('tunnel')=='yes':
        return None
    if h in DIVIDED|{'tertiary'}:
        return 'main' if h!='tertiary' else 'minor'
    if r in {'rail','light_rail','subway','tram'} and t.get('service') not in {'siding','spur','yard'}:
        return 'rail'
    if h in {'residential','unclassified'}:
        return 'street'


data=sources()
centers=[project_gcj(*map(float,s['sl'].split(','))) for line in data['l'] for s in line['st']
         if in_area(*map(float,s['sl'].split(',')))]
tram_corridor = box(*projection.transform(113.995,22.640), *projection.transform(114.095,22.760))
envelope=shapely.union_all([tram_corridor, *shapely.buffer(shapely.points(centers),2450,quad_segs=10)])
shapely.prepare(envelope)
expected=(folder/'guangdong.md5').read_text().split()[0]
snapshot=folder/'guangdong-261203.osm.pbf'
with snapshot.open('rb') as handle:
    if hashlib.file_digest(handle,'md5').hexdigest()!=expected:
        raise ValueError('The Guangdong snapshot does not match the publisher checksum')
# libosmium can open the relative ASCII filename even inside a Chinese path on Windows.
os.chdir(folder)
with osmium.io.Reader(snapshot.name) as reader:
    stamp=reader.header().get('osmosis_replication_timestamp')
    print('Verified snapshot',stamp,reader.header().box(),flush=True)
nodes,ways,poly,rel,boundaries,base={},[],defaultdict(list),[],{},defaultdict(list)
factory=osmium.geom.WKBFactory()

for item in osmium.FileProcessor(snapshot.name).with_locations('flex_mem').with_areas():
    t=item.tags
    if item.is_node():
        if not item.location.valid or not (
            t.get('railway') in {'station','stop','subway_entrance','halt','tram_stop'} or
            t.get('public_transport') in {'station','stop_position'} or t.get('tram')=='yes'
            or t.get('barrier') or t.get('foot') or t.get('entrance')
        ) or not in_area(item.lon,item.lat):
            continue
        x,y=projection.transform(item.lon,item.lat)
        if shapely.intersects_xy(envelope,x,y):
            nodes[item.id]=(x,y,dict(t))
    elif item.is_way():
        h,r,w,b=(t.get(k) for k in ('highway','railway','waterway','barrier'))
        coast = t.get('natural') == 'coastline'
        if not (h or r or w or b or coast):
            continue
        tags=dict(t)
        walk=allowed(tags)
        cut=(h in DIVIDED or r in {'rail','subway','light_rail','tram','narrow_gauge','construction'}
             or b in FENCES or w in {'river','canal','stream','ditch','drain'})
        layer=road_layer(t,h,r,w)
        if not (walk or cut or layer or r=='station' or coast):
            continue
        refs=[(n.ref,n.lon,n.lat) for n in item.nodes if n.location.valid()]
        if len(refs)<2 or (not coast and not any(in_area(a,b) for _,a,b in refs)):
            continue
        xs,ys=projection.transform([a for _,a,_ in refs],[b for _,_,b in refs])
        xy=tuple(zip(xs,ys))
        g=LineString(xy)
        if coast:
            base['coast'].append(g)
        within=(walk or cut or r=='station') and envelope.intersects(g)
        if within:
            ways.append((item.id,tags,tuple(n for n,*_ in refs),xy))
        if layer and (layer!='street' or within) and g.length>(28 if layer=='street' else 12):
            base[layer].append(g)
    elif item.is_relation():
        if t.get('public_transport')=='stop_area':
            rel.append((item.id,dict(t),[(m.type,m.ref,m.role) for m in item.members]))
    elif item.is_area():
        kind=area_kind(t,item.from_way())
        if kind is None:
            continue
        if kind!='district':
            rings=list(item.outer_rings())
            if not any(n.location.valid() and in_area(n.lon,n.lat) for ring in rings for n in ring):
                continue
            if kind in {'building','restricted'} and not any(
                 n.location.valid() and shapely.intersects_xy(envelope,*projection.transform(n.lon,n.lat))
                 for ring in rings for n in ring
            ):
                continue
        try:
            geom=shapely.transform(shapely.from_wkb(bytes.fromhex(factory.create_multipolygon(item))),
                                   projection.transform,interleaved=False)
        except (ValueError,RuntimeError,osmium.InvalidLocationError,shapely.GEOSException):
            if kind=='district':
                raise
            continue
        if not geom.is_valid:
            geom=shapely.make_valid(geom)
        if kind=='district':
            name=administrative(t)
            previous=boundaries.get(name)
            if not previous or geom.area>previous[1].area:
                boundaries[name]=(item.orig_id(),geom)
        elif kind not in {'water','green'} or geom.area>=450 or envelope.intersects(geom):
            poly[kind].append((item.orig_id(),dict(t),geom))

print('County polygons:',[(n,i,round(g.area/1e6,2)) for n,(i,g) in boundaries.items()],flush=True)
display={n:v for n,v in boundaries.items() if n in DISTRICTS}
if '大鹏新区' not in display and dapeng_subdistricts <= boundaries.keys():
    dapeng = shapely.union_all([boundaries[name][1] for name in sorted(dapeng_subdistricts)])
    display['大鹏新区'] = (440343, dapeng)
if '大鹏新区' in display and '龙岗区' in display:
    ident, longgang = display['龙岗区']
    display['龙岗区'] = (ident, longgang.difference(display['大鹏新区'][1]))
missing = DISTRICTS-display.keys()
if missing:
    print('Missing boundary relations',missing,flush=True)
city=boundaries.get('深圳市')
if city:
    print('Municipal polygon',city[0],round(city[1].area/1e6,2),'km²',flush=True)
print('Retained',len(nodes),len(ways),len(rel),{k:len(v) for k,v in poly.items()},flush=True)
with (folder/'extract.pkl').open('wb') as f:
    pickle.dump((stamp,display,nodes,ways,poly,rel,city,base),f,protocol=5)

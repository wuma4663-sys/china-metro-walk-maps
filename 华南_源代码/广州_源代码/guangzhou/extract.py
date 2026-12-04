import hashlib
import os

from common import *
import osmium
from route import allowed,DIVIDED,FENCES

codes = {'440103': '荔湾区', '440104': '越秀区', '440105': '海珠区', '440106': '天河区', '440111': '白云区', '440112': '黄埔区', '440113': '番禺区', '440114': '花都区', '440115': '南沙区', '440117': '从化区', '440118': '增城区'}
lon0,lat0,lon1,lat1=GEO_EXTENT


def in_area(lon,lat):
    return lon0<=lon<=lon1 and lat0<=lat<=lat1


def administrative(t):
    if t.get('boundary') not in {'administrative','political'}:
        return None
    ident = t.get('ref:admin:CN') or t.get('division_code')
    name = t.get('name:zh-Hans') or t.get('name:zh') or t.get('name')
    if t.get('admin_level')=='6':
        return codes.get(ident) if ident else (name if name in DISTRICTS else None)
    if t.get('admin_level')=='5' and (ident in {'4401', '440100'} or (not ident and name=='广州市')):
        return '广州市'
    return None


def area_kind(t, relation_id):
    if relation_id is not None and administrative(t):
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
    if r in {'rail','light_rail','subway'} and t.get('service') not in {'siding','spur','yard'}:
        return 'rail'
    if h in {'residential','unclassified'}:
        return 'street'


data=sources()
centers=[project_gcj(*map(float,s['sl'].split(','))) for line in data['l'] for s in line['st']
         if in_area(*map(float,s['sl'].split(',')))]
envelope=shapely.union_all(shapely.buffer(shapely.points(centers),1950,quad_segs=10))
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
nodes,ways,poly,rel,boundaries,base={},[],defaultdict(list),[],defaultdict(list),defaultdict(list)
factory=osmium.geom.WKBFactory()

for item in osmium.FileProcessor(snapshot.name).with_locations('flex_mem').with_areas():
    t=item.tags
    if item.is_node():
        if not item.location.valid or not (
            t.get('railway') in {'station','stop','subway_entrance','halt'} or
            t.get('public_transport') in {'station','stop_position'} or t.get('barrier') or t.get('foot') or t.get('entrance')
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
        cut=(h in DIVIDED or r in {'rail','subway','light_rail','narrow_gauge','construction'}
             or b in FENCES or w in {'river','canal','stream','ditch','drain'})
        layer=road_layer(t,h,r,w)
        if not (walk or cut or layer or r=='station' or coast):
            continue
        refs=[(n.ref,n.lon,n.lat) for n in item.nodes if n.location.valid()]
        if len(refs)<2 or not any(in_area(a,b) for _,a,b in refs):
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
        relation_id = None if item.from_way() else item.orig_id()
        kind=area_kind(t,relation_id)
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
            boundaries[name].append((item.orig_id(),geom))
        elif kind not in {'water','green'} or geom.area>=450 or envelope.intersects(geom):
            poly[kind].append((item.orig_id(),dict(t),geom))

city=max(boundaries['广州市'], key=lambda record: record[1].area)
display={}
for name in sorted(DISTRICTS):
    contained = [(oid, geom) for oid, geom in boundaries[name] if geom.area
                 and geom.intersection(city[1]).area / geom.area > .985]
    if len(contained) != 1:
        raise ValueError(f'Expected one boundary for {name} inside Guangzhou, found {len(contained)}')
    display[name] = contained[0]
print('District polygons:',[(n,i,round(g.area/1e6,2)) for n,(i,g) in display.items()],flush=True)
print('Municipal polygon',city[0],round(city[1].area/1e6,2),'km²',flush=True)
print('Retained',len(nodes),len(ways),len(rel),{k:len(v) for k,v in poly.items()},flush=True)
with (folder/'extract.pkl').open('wb') as f:
    pickle.dump((stamp,display,nodes,ways,poly,rel,city,base),f,protocol=5)

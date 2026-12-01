import html
import math
from datetime import datetime,timedelta,timezone

from common import *
from coastline import municipal_land
from coverage import pieces
from route_qingdao import load_routes

stamp,districts,points,ways,polys,relations,municipal,basemap = read_model()
city,stations,_,_,_,_,_,_,contribution = load_routes()
with (folder/'coverage.pkl').open('rb') as f:
    tiles = pickle.load(f)

WIDTH,HEIGHT = 1810,1260
RIGHT,END = 1043,1764
ink,muted,teal = '#1b3844','#536970','#244c5b'
coral, red = '#fa806b','#bf3e31'
paper, land_color = '#faf9f5','#fcfbf2'
land, sea = municipal_land(city,basemap['coast']), '#e0eef3'
west,south,east,north=land.bounds
U0,V0=math.floor(west/1000)*1000,math.ceil(north/1000)*1000
root=[]


def esc(v):
    return html.escape(str(v),quote=True)


class Panel:
    def __init__(self,name,x,y,w,h,center,span):
        self.name,self.x,self.y,self.w,self.h = name,x,y,w,h
        self.scale = w/span
        cx,cy = center
        self.left,self.top = cx-span/2,cy+h/self.scale/2
        self.box = box(self.left,self.top-h/self.scale,self.left+span,self.top)
    def add(self,x,y):
        return (self.x+(x-self.left)*self.scale,self.y+(self.top-y)*self.scale)
    def place(self,h,draw_attrs=''):
        a=self.scale
        x,y=self.add(U0,V0)
        root.append(f'<use href="#{h}" xlink:href="#{h}" transform="matrix({a:.11f} 0 0 {a:.11f} {x:.5f} {y:.5f})" {draw_attrs}/>')


span=max(east-west,(north-south)*963/1020)*1.07
main=Panel('city',46,190,963,1020,((west+east)/2,(south+north)/2),span)
detail=Panel('center',RIGHT,190,721,786,projection.transform(120.286,36.174),68200)
panels = (main,detail)
main_geom=main.box


def gpath(geom,kind,generalize=0):
    if geom.is_empty:
        return ''
    if generalize:
        geom=geom.simplify(generalize,preserve_topology=(kind=='Polygon'))
    def design(coords,close=False):
        result=[]
        prev=None
        for ax,ay in coords:
            x,y=round(ax-U0,1),round(V0-ay,1)
            if prev is None:
                result.append(f'M{x:g},{y:g}')
            elif x==prev[0]:
                if y!=prev[1]:
                    result.append(f'V{y:g}')
            elif y==prev[1]:
                result.append(f'H{x:g}')
            else:
                result.append(f'L{x:g},{y:g}')
            prev=x,y
        if close:
            result.append('z')
        return ''.join(result)
    if kind=='Polygon':
        return ''.join(design(p.exterior.coords[:-1],True)+''.join(design(r.coords[:-1],True) for r in p.interiors)
                       for p in pieces(geom,'Polygon') if p.area>1)
    return ''.join(design(p.coords) for p in pieces(geom,'LineString') if p.length>.2)


def path(d,attrs=''):
    if d:
        root.append(f'<path d="{d}" {attrs}/>')


def text(x,y,s,size=16,color=ink,weight=400,extras=''):
    root.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" font-weight="{weight}" {extras}>{esc(s)}</text>')


def rect(x,y,w,h,fill,extras=''):
    root.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" {extras}/>')


def line(x,y,ex,ey,color,width=1,extras=''):
    path(f'M{x:.2f},{y:.2f}L{ex:.2f},{ey:.2f}',f'fill="none" stroke="{color}" stroke-width="{width}" {extras}')


def use_lines(panel,ref,color,px,extras=''):
    panel.place(ref,f'fill="none" stroke="{color}" stroke-width="{px/panel.scale:.3f}" {extras}')


def add_def(name,geo,kind,tol,threshold=0):
    root.append(f'<g id="{name}">')
    parts = []
    for g in geo:
        if g.is_empty or not g.intersects(main_geom):
            continue
        if kind=='Polygon' and g.area<threshold:
            continue
        if not main_geom.covers(g):
            g=main_geom.intersection(g)
        d=gpath(g,kind,tol)
        if not d:
            continue
        parts.append(d)
        if len(parts)>350:
            path(''.join(parts))
            parts.clear()
    if parts:
        path(''.join(parts))
    root.append('</g>')


rendered_districts = {n:(i,g.intersection(main_geom)) for n,(i,g) in districts.items() if n in DISTRICTS}
basemap_land=land.intersection(main_geom)
display_borders=shapely.union_all([districts[n][1].boundary.intersection(main_geom) for n in sorted(DISTRICTS)])
city_border = city.boundary.intersection(main_geom)
major_waters=shapely.union_all([g.intersection(main_geom) for _,_,g in polys['water'] if g.area>2e6 and g.intersects(main_geom)])
dry_limits = basemap_land.difference(major_waters).buffer(45)

root.append('<?xml version="1.0" encoding="UTF-8"?>')
root.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">')
root.append('<title id="title">青岛市地铁步行一公里覆盖图</title>')
root.append('<desc id="desc">青岛全市七区和三个县级市的地铁步行一公里覆盖图。珊瑚红色块按到最近运营站口的最短步行路网距离和八米地表网格估算。深红线表示可达步行路段。右侧放大胶州湾沿岸主要站点。</desc>')
root.append(f'<metadata>Roads, waterways and boundaries: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Shandong snapshot {esc(stamp)}. WGS84 transverse Mercator, central meridian 120°E. Maximum walking network distance 1000 m. Surface estimate grid 8 m.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC","Source Han Sans SC",sans-serif} .label {paint-order:stroke fill;stroke:#fcfcf7;stroke-width:3.4;stroke-linejoin:round} a text{text-decoration:underline}</style>')
root.append('<defs>')
for p in panels:
    root.append(f'<clipPath id="{p.name}-clip"><rect x="{p.x}" y="{p.y}" width="{p.w}" height="{p.h}" rx="4"/></clipPath>')
    x,y = p.add(U0,V0)
    visible = city.intersection(p.box)
    root.append(f'<clipPath id="{p.name}-scope"><path d="{gpath(visible,"Polygon")}" clip-rule="evenodd" transform="matrix({p.scale:.11f} 0 0 {p.scale:.11f} {x:.5f} {y:.5f})"/></clipPath>')
add_def('qingdao-land',[basemap_land],'Polygon',16)
add_def('qingdao-sea',[city.difference(land)],'Polygon',16)
park_shapes = [g.intersection(basemap_land) for _,_,g in polys['green'] if g.area>=42000 and g.intersects(basemap_land)]
add_def('parks',park_shapes,'Polygon',12,42000)
add_def('water-area',[g for _,_,g in polys['water']],'Polygon',9,1900)
for name,tol in {'street':5,'minor':7,'main':10,'rail':11,'waterline':12}.items():
    add_def(name,basemap[name],'LineString',tol)
root.append('<g id="walk-area" fill-rule="evenodd">')
for _,coverage,_ in tiles:
    path(gpath(coverage,'Polygon',1.2))
root.append('</g><g id="walk-roads">')
for tile,coverage,roads in tiles:
    path(gpath(roads,'LineString'))
root.append('</g><g id="district-areas">')
for name,(oid,g) in sorted(rendered_districts.items()):
    path(gpath(g,'Polygon',10),f'id="district-{oid}" data-name="{esc(name)}"')
root.append('</g>')
add_def('district-dry-borders',[display_borders.intersection(dry_limits)],'LineString',7)
add_def('district-wet-borders',[display_borders.difference(dry_limits)],'LineString',12)
add_def('city-dry-border',[city_border.intersection(dry_limits)],'LineString',9)
add_def('city-wet-border',[city_border.difference(dry_limits)],'LineString',15)
root.append('</defs>')

rect(0,0,WIDTH,HEIGHT,paper)
text(46,42,'青岛市',18,'#456370',600)
text(43,105,'地铁步行一公里覆盖图',56,ink,700)
text(47,140,'按步行路网到最近运营车站出入口的最短距离计算',18,muted)
local_date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(END,45,f'路网快照  {local_date}',16,'#546c72',500,'text-anchor="end"')
text(END,82,'7 个市辖区  /  3 个县级市',21,ink,700,'text-anchor="end"')
line(46,154,END,154,'#cbd7d6')
text(46,179,'全市总览',19,ink,700)
text(RIGHT,179,'胶州湾沿岸放大',19,ink,700)
text(END,179,'全市 8 条运营线路  /  176 个站点',15,muted,500,'text-anchor="end"')


all_labels = {
    '平度市':(119.935,36.817),'莱西市':(120.579,36.912),'胶州市':(119.971,36.295),
    '即墨区':(120.627,36.548),'城阳区':(120.406,36.343),'崂山区':(120.594,36.203),
    '李沧区':(120.445,36.168),'市北区':(120.376,36.112),'市南区':(120.392,36.053),
    '黄岛区':(119.961,35.892),
}
center_labels = {
    '胶州市':(120.008,36.268),'即墨区':(120.545,36.446),'城阳区':(120.417,36.331),
    '黄岛区':(120.058,35.979),'市南区':(120.438,36.061),'市北区':(120.367,36.115),
    '李沧区':(120.452,36.174),'崂山区':(120.595,36.212),
}
panel_labels={'city':list(all_labels),'center':list(center_labels)}
inset_labels = {
    '胶州北站','胶东机场','红岛火车站','东郭庄','青岛北站','青岛站','五四广场',
    '嘉陵江西路','李村公园','华楼山路','石老人浴场','大河东','世博园','鳌山卫','钱谷山',
    '灵山湾','辛屯','井冈山路','董家口火车站','古镇口','团岛','澳柯玛桥','丁家河',
}
overview_labels = {'钱谷山','胶东机场','董家口火车站','古镇口'}


def anchor(name,panel):
    label=center_labels[name] if panel==detail else all_labels[name]
    reference=Point(projection.transform(*label))
    geom=districts[name][1]
    if geom.covers(reference) and panel.box.covers(reference):
        return tuple(reference.coords)[0]
    in_panel=geom.intersection(panel.box)
    dry = in_panel.intersection(dry_limits)
    polygons = list(pieces(dry,'Polygon')) or list(pieces(in_panel,'Polygon'))
    if not polygons:
        return None
    print('Adjusted district label',name,panel.name,flush=True)
    return tuple(max(polygons,key=lambda p:p.area).representative_point().coords)[0]


def annotate_measure(p,span):
    arrow_x=p.x+p.w-38
    arrow_y=p.y+29
    text(arrow_x,arrow_y,'北',13,ink,600,'text-anchor="middle"')
    path(f'M{arrow_x:.2f},{arrow_y+7:.2f}l-6,22 6,-4 6,4z',f'fill="{ink}"')
    x,y=p.x+27,p.y+p.h-28
    end=span*1000*p.scale
    rect(x-14,y-24,end+59,40,'#fafbf6','rx="3" opacity=".9"')
    line(x,y,x+end,y,ink,1.2)
    for i in range(3):
        a=x+i*end/2
        line(a,y-4,a,y+4,ink,1.2)
        label='0' if i==0 else f'{span/2:g}' if i==1 else f'{span} 公里'
        text(a,y-8,label,12,ink,500,'text-anchor="middle"')


def label_stations(panel, marks, district_marks, labels, measure_km):
    blocked=[box(x-4,y-4,x+4,y+4) for _,x,y in marks]
    blocked.extend(box(x-32,y-18,x+32,y+3) for x,y in district_marks)
    blocked.append(box(panel.x+13, panel.y+panel.h-52,
                       panel.x+72+measure_km*1000*panel.scale, panel.y+panel.h-12))
    blocked.append(box(panel.x+panel.w-49, panel.y+11, panel.x+panel.w-27, panel.y+60))
    for name,x,y in sorted(marks,key=lambda mark:mark[1]):
        if name not in labels:
            continue
        width=12.5*len(name)
        for dx,dy,align in ((0,-7,'middle'),(0,16,'middle'),(7,4,'start'),(-7,4,'end'),
                            (0,-20,'middle'),(0,28,'middle')):
            lx,ly=x+dx,y+dy
            left=lx-width/2 if align=='middle' else lx-width if align=='end' else lx
            candidate=box(left-2,ly-11,left+width+2,ly+3)
            x0,y0,x1,y1=candidate.bounds
            if not (panel.x+7<x0<x1<panel.x+panel.w-7 and panel.y+7<y0<y1<panel.y+panel.h-7):
                continue
            if any(candidate.intersects(other) for other in blocked):
                continue
            text(lx,ly,name,12.5,ink,600,f'text-anchor="{align}" class="label"')
            blocked.append(candidate)
            break


for p in panels:
    root.append(f'<g clip-path="url(#{p.name}-clip)">')
    rect(p.x,p.y,p.w,p.h,'#fffefa')
    root.append(f'<g clip-path="url(#{p.name}-scope)">')
    p.place('qingdao-sea',f'fill="{sea}" fill-rule="evenodd"')
    p.place('qingdao-land',f'fill="{land_color}" fill-rule="evenodd"')
    p.place('parks','fill="#dce8d5" fill-rule="evenodd" opacity=".66"')
    use_lines(p,'waterline','#c8dce2',.62)
    p.place('water-area','fill="#d4e7ee" fill-rule="evenodd"')
    if p!=main:
        use_lines(p,'street','#d4d8d0',.5,extras='stroke-linecap="round"')
    use_lines(p,'minor','#d6d9d1',.44 if p==main else .65)
    use_lines(p,'main','#bec9c7',.68 if p==main else .95,extras='stroke-linecap="round"')
    use_lines(p,'rail','#a2b4bc',.60 if p==main else .73,extras=f'stroke-dasharray="{2.5/p.scale:.3f} {2.8/p.scale:.3f}"')
    p.place('walk-area',f'fill="{coral}" fill-rule="evenodd"')
    use_lines(p,'walk-roads',red,.28 if p==main else .57,extras='stroke-linecap="butt" opacity=".91"')
    use_lines(p,'district-dry-borders',teal,1.11 if p==main else 1.38,extras='stroke-linejoin="round"')
    use_lines(p,'district-wet-borders','#7198a4',.93,extras=f'stroke-dasharray="{3.5/p.scale:.3f} {3.3/p.scale:.3f}"')
    use_lines(p,'city-dry-border',teal,1.82 if p==main else 1.65,extras='stroke-linejoin="round"')
    use_lines(p,'city-wet-border','#73949e',1.25,extras=f'stroke-dasharray="{6/p.scale:.3f} {3.5/p.scale:.3f}"')
    root.append('</g>')
    if p==main:
        ll,bot,rr,top=detail.box.bounds
        x,y=p.add(ll,top)
        w,h=(rr-ll)*p.scale,(top-bot)*p.scale
        rect(x,y,w,h,'none','stroke="#537178" stroke-width="1.05" stroke-dasharray="4 4"')
    point_labels=[]
    for name,s in stations.items():
        pos=Point(s['xy'])
        if not p.box.covers(pos) or not city.covers(pos):
            continue
        ax,ay=p.add(*s['xy'])
        r=1.8 if p==main else 2.35
        display_name=f"{name} · {' / '.join(s['lines'])}"
        if not s['matched']:
            display_name+=' · 出入口未接入路网'
        elif any('估算' in source or distance>70 for _,_,source,distance in s['matched']):
            display_name+=' · 部分接驳距离估算'
        if s.get('estimated_approach'):
            style='fill="#a55c24" stroke="#fff6ed" data-approach="estimated"'
        elif s['matched']:
            style='fill="#243f4b" stroke="#fff6ed" data-approach="entrance"'
        else:
            style='fill="#fbfaf2" stroke="#243f4b" data-approach="none"'
        root.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="{r}" {style} data-panel="{p.name}" stroke-width=".7"><title>{esc(display_name)}</title></circle>')
        point_labels.append((name,ax,ay))
    district_marks=[]
    for name in panel_labels.get(p.name,[]):
        location = anchor(name,p)
        if location is None:
            continue
        x,y=p.add(*location)
        district_marks.append((x,y))
        text(x,y,name,20 if p==main else 18,ink,700,
             f'text-anchor="middle" class="label" data-district="{esc(name)}"')
    measure_km=20 if p==main else 10
    label_stations(p,point_labels,district_marks,inset_labels if p==detail else overview_labels,measure_km)
    for label,lon,lat in (('胶州湾',120.245,36.153),('黄海',120.613,35.916)):
        point=Point(projection.transform(lon,lat))
        if p.box.covers(point) and city.covers(point) and not land.covers(point):
            x,y=p.add(point.x,point.y)
            text(x,y,label,14,'#507580',500,'text-anchor="middle" letter-spacing="4"')
    annotate_measure(p,measure_km)
    root.append('</g>')
    rect(p.x,p.y,p.w,p.h,'none','rx="4" stroke="#9fb6bc" stroke-width="1"')

x=RIGHT
text(x,1005,'图例',20,ink,700)
rect(x,1017,22,15,coral,'rx="2"')
text(x+34,1030,'步行 ≤ 1 公里的地表范围',15,ink,650)
line(x,1052,x+22,1052,red,2)
text(x+34,1057,'步行 ≤ 1 公里的路段',15)
line(x+350,1025,x+372,1025,teal,1.85)
text(x+384,1030,'青岛市界 / 区县界',15)
line(x+350,1052,x+372,1052,'#7298a4',1.2,'stroke-dasharray="4 3"')
text(x+384,1057,'水上行政界线',15)
root.append(f'<circle cx="{x+10}" cy="1079" r="3.8" fill="#243f4b" stroke="#fff6ed" stroke-width=".8"/>')
text(x+34,1084,'运营站点（悬停看站名）',15)
root.append(f'<circle cx="{x+361}" cy="1079" r="3.8" fill="#a55c24" stroke="#fff6ed" stroke-width=".8"/>')
text(x+384,1084,'站前接驳估算',15)
if any(not s['matched'] for s in stations.values()):
    root.append(f'<circle cx="{x+530}" cy="1079" r="3.8" fill="#fbfaf2" stroke="#243f4b" stroke-width="1"/>')
    text(x+545,1084,'未接入路网',15)
line(x,1097,END,1097,'#cbd7d6')
for i,s in enumerate([
    '沿道路、人行道、桥和通道计算，步行可以跨越行政界线。',
    '色块按 8 米网格估算。棕色站点的站前接驳距离采用估算。',
    '含 1、2、3、4、6、8 号线及蓝谷、西海岸快线。',
    '缺绘的站口、步道和门禁会影响局部范围。',
]):
    text(x,1119+i*22,s,15,muted)
line(x,1194,END,1194,'#cbd7d6')
for i,(url,label) in enumerate([
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://download.geofabrik.de/asia/china/shandong/','Geofabrik 山东路网'),
    ('https://www.amap.com/ssr/subway/qingdao-3702','高德地图运营线网'),
    ('https://www.qingdao.gov.cn/ywdt/zwzl/ggqsydwgk/ggjt_208051/qddtyyyxgs/yyfw/202412/t20241218_8713602.shtml','青岛地铁 · 运营信息'),
    ('https://www.qingdao.gov.cn/yfqd/qdgk/xzqh/202009/t20200903_68.shtml','青岛市政府 · 行政区划'),
]):
    xl=x+(i%2)*350
    yy=1211+(i//2)*18
    root.append(f'<a href="{esc(url)}" xlink:href="{esc(url)}">')
    text(xl,yy,label,13,'#486972')
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)
(folder/'qingdao-walk.svg').write_text(svg,encoding='utf-8')
print('Size',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

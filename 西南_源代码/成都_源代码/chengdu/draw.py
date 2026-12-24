import html
import math
from datetime import datetime,timedelta,timezone

from common import *
from coverage import pieces
from route_chengdu import load_routes

stamp,districts,points,ways,polys,relations,municipal,basemap = read_model()
city,stations,_,_,_,_,_,_,contribution = load_routes()
with (folder/'coverage.pkl').open('rb') as f:
    tiles = pickle.load(f)

WIDTH,HEIGHT = 1810,1260
RIGHT,END = 1043,1764
ink,muted,teal = '#1b3844','#536970','#244c5b'
coral, red = '#fa806b','#bf3e31'
paper, land_color = '#faf9f5','#fcfbf2'
CROSS_STATIONS=set(external_centers(city,basemap))
cross_area=external_area(city,basemap)
scope=city.union(cross_area)
townships=township_features(city,basemap)
cross_color = '#e4ece1'
west,south,east,north=scope.bounds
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
xs,ys=zip(*(s['xy'] for name,s in stations.items() if name not in CROSS_STATIONS))
center=((min(xs)+max(xs))/2,(min(ys)+max(ys))/2)
center_span=max(max(xs)-min(xs),(max(ys)-min(ys))*721/532)+7000
detail=Panel('center',RIGHT,190,721,532,center,center_span)
cx0,cy0,cx1,cy1=cross_area.bounds
cross_span=max(cx1-cx0,(cy1-cy0)*449/258)+2700
cross=Panel('ziyang',RIGHT,761,449,258,((cx0+cx1)/2,(cy0+cy1)/2),cross_span)
panels = (main,detail,cross)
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
basemap_land=scope.intersection(main_geom)
display_borders=shapely.union_all([districts[n][1].boundary.intersection(main_geom) for n in sorted(DISTRICTS)])
city_border = city.boundary.intersection(main_geom)
major_waters=shapely.union_all([g.intersection(main_geom) for _,_,g in polys['water'] if g.area>2e6 and g.intersects(main_geom)])
dry_limits = basemap_land.difference(major_waters).buffer(45)

root.append('<?xml version="1.0" encoding="UTF-8"?>')
root.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">')
root.append('<title id="title">成都市地铁步行一公里覆盖图</title>')
root.append('<desc id="desc">成都市地铁步行一公里覆盖图。标出区县和已有数据的镇街边界，另放大资阳市内的跨市站点周边。珊瑚红色块按最短步行路网距离和八米地表网格估算，深红线表示可达步行路段。</desc>')
root.append(f'<metadata>Roads, waterways and boundaries: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Sichuan snapshot {esc(stamp)}. Township supplement: china-village-boundaries v2026.06, township names checked against the district roster. WGS84 transverse Mercator, central meridian 104°E. Maximum walking network distance 1000 m. Surface estimate grid 8 m.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC","Source Han Sans SC",sans-serif} .label {paint-order:stroke fill;stroke:#fcfcf7;stroke-width:3.4;stroke-linejoin:round} a text{text-decoration:underline}</style>')
root.append('<defs>')
for p in panels:
    root.append(f'<clipPath id="{p.name}-clip"><rect x="{p.x}" y="{p.y}" width="{p.w}" height="{p.h}" rx="4"/></clipPath>')
    x,y = p.add(U0,V0)
    visible = (cross_area if p==cross else scope).intersection(p.box)
    root.append(f'<clipPath id="{p.name}-scope"><path d="{gpath(visible,"Polygon")}" clip-rule="evenodd" transform="matrix({p.scale:.11f} 0 0 {p.scale:.11f} {x:.5f} {y:.5f})"/></clipPath>')
add_def('chengdu-land',[basemap_land],'Polygon',16)
add_def('ziyang-land',[basemap_land.intersection(cross_area)],'Polygon',5)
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
township_lines=shapely.union_all([g.boundary.intersection(scope) for _,_,g,_ in townships])
add_def('township-borders',[township_lines],'LineString',7)
add_def('district-dry-borders',[display_borders.intersection(dry_limits)],'LineString',7)
add_def('district-wet-borders',[display_borders.difference(dry_limits)],'LineString',12)
add_def('city-dry-border',[city_border.intersection(dry_limits)],'LineString',9)
add_def('city-wet-border',[city_border.difference(dry_limits)],'LineString',15)
root.append('</defs>')

rect(0,0,WIDTH,HEIGHT,paper)
text(46,42,'成都市',18,'#456370',600)
text(43,105,'地铁步行一公里覆盖图',56,ink,700)
text(47,140,'按步行路网到最近运营车站出入口的最短距离计算',18,muted)
local_date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(END,45,f'路网快照  {local_date}',16,'#546c72',500,'text-anchor="end"')
text(END,82,'12 个区  /  5 个县级市  /  3 个县',21,ink,700,'text-anchor="end"')
line(46,154,END,154,'#cbd7d6')
text(46,179,'全市总览',19,ink,700)
text(RIGHT,179,'中心城区与运营线网',19,ink,700)
text(END,179,f'{len(sources()["l"])} 条运营线路  /  {len(stations)} 座车站',15,muted,500,'text-anchor="end"')
text(RIGHT,751,f'资阳市 · {len(CROSS_STATIONS)} 座跨市站周边',19,ink,700)


all_labels = {
    '都江堰市':(103.55,31.11),'彭州市':(103.86,31.13),'崇州市':(103.58,30.73),
    '大邑县':(103.36,30.64),'邛崃市':(103.38,30.39),'蒲江县':(103.47,30.20),
    '新津区':(103.82,30.40),'双流区':(104.00,30.33),'郫都区':(103.84,30.84),
    '温江区':(103.80,30.70),'新都区':(104.13,30.83),'青白江区':(104.37,30.81),
    '龙泉驿区':(104.32,30.59),'金堂县':(104.58,30.72),'简阳市':(104.62,30.40),
}
center_labels = {
    '青羊区':(104.010,30.69),'锦江区':(104.10,30.63),'金牛区':(104.045,30.73),
    '武侯区':(104.005,30.63),'成华区':(104.124,30.698),'龙泉驿区':(104.295,30.58),
    '温江区':(103.82,30.71),'郫都区':(103.92,30.79),'新都区':(104.13,30.81),
    '双流区':(103.98,30.50),'新津区':(103.82,30.42),'简阳市':(104.52,30.36),
}
panel_labels = {'city':list(all_labels),'center':list(center_labels)}
inset_labels = {
    '成都东客站','成都西站','火车南站','火车北站','天府广场','春熙路','宽窄巷子','武侯祠',
    '犀浦','万盛','金星','新平','科学城','天府站','天府机场1号2号航站楼','天府机场北',
    '双流机场2航站楼东','双流机场1航站楼','龙泉驿','龙泉驿火车站','福田',
    '韦家碾','成都医学院','五根松','回龙','华桂路','桂龙路','兰家沟','龙安',
}
overview_labels = {'福田','天府机场北','成都医学院','新平','万盛','金星','龙泉驿'}
external_labels = CROSS_STATIONS


def anchor(name,panel):
    label=center_labels[name] if panel==detail else all_labels[name]
    reference=Point(projection.transform(*label))
    geom=districts[name][1]
    left,bottom,right,top=panel.box.bounds
    side=35/panel.scale
    label_area=box(left+side,bottom+14/panel.scale,right-side,top-26/panel.scale)
    if geom.covers(reference) and label_area.covers(reference):
        return tuple(reference.coords)[0]
    in_panel=geom.intersection(label_area)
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
        label=f'{i*span/2:g}'
        text(a,y-8,label,12,ink,500,'text-anchor="middle"')
    text(x+end+8,y-8,'公里',12,ink,500)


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
    return blocked


def township_labels(panel, blocked):
    # Use larger visible parts first when space is limited.
    visible=sorted(((name,g.intersection(panel.box)) for _,name,_,g in townships if g.intersects(panel.box)),
                   key=lambda item:-item[1].area)
    for name,area in visible:
        if area.area*panel.scale**2<(75 if panel==cross else 175):
            continue
        if panel==cross:
            area=area.intersection(cross_area)
            if area.is_empty:
                continue
        location=area.representative_point()
        x,y=panel.add(location.x,location.y)
        half=len(name)*5.3+3
        candidate=box(x-half,y-9,x+half,y+3)
        if (x-half<panel.x+6 or x+half>panel.x+panel.w-6 or y<panel.y+14 or y>panel.y+panel.h-9
                or any(candidate.intersects(other) for other in blocked)):
            continue
        text(x,y,name,10.5,'#536f6b',500,'text-anchor="middle" class="label" style="stroke-width:2.25"')
        blocked.append(candidate)


for p in panels:
    root.append(f'<g clip-path="url(#{p.name}-clip)">')
    rect(p.x,p.y,p.w,p.h,'#fffefa')
    root.append(f'<g clip-path="url(#{p.name}-scope)">')
    p.place('chengdu-land',f'fill="{land_color}" fill-rule="evenodd"')
    p.place('ziyang-land',f'fill="{cross_color}" fill-rule="evenodd"')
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
    use_lines(p,'township-borders','#74877e',.61 if p==main else .84,
              extras=f'stroke-dasharray="{2.6/p.scale:.3f} {2.4/p.scale:.3f}"')
    use_lines(p,'district-dry-borders',teal,1.11 if p==main else 1.38,extras='stroke-linejoin="round"')
    use_lines(p,'district-wet-borders','#7198a4',.93,extras=f'stroke-dasharray="{3.5/p.scale:.3f} {3.3/p.scale:.3f}"')
    use_lines(p,'city-dry-border',teal,1.82 if p==main else 1.65,extras='stroke-linejoin="round"')
    use_lines(p,'city-wet-border','#73949e',1.25,extras=f'stroke-dasharray="{6/p.scale:.3f} {3.5/p.scale:.3f}"')
    x,y=p.add(U0,V0)
    root.append(f'<g transform="matrix({p.scale:.11f} 0 0 {p.scale:.11f} {x:.5f} {y:.5f})" fill="transparent" fill-rule="evenodd" pointer-events="fill">')
    viewport = (cross_area if p==cross else scope).intersection(p.box)
    for identifier,name,_,g in townships:
        if g.intersects(viewport):
            d=gpath(g.intersection(viewport),'Polygon',7)
            if d:
                tooltip=name if identifier>0 else f'{name} · 边界补绘'
                root.append(f'<path d="{d}" data-township="{identifier}" data-name="{esc(name)}"><title>{esc(tooltip)}</title></path>')
    root.append('</g>')
    root.append('</g>')
    if p==main:
        for inset in (detail,cross):
            ll,bot,rr,top=inset.box.bounds
            x,y=p.add(ll,top)
            w,h=(rr-ll)*p.scale,(top-bot)*p.scale
            rect(x,y,w,h,'none','stroke="#537178" stroke-width="1.05" stroke-dasharray="4 4"')
    point_labels=[]
    for name,s in stations.items():
        pos=Point(s['xy'])
        if not p.box.covers(pos) or not (cross_area if p==cross else scope).covers(pos):
            continue
        ax,ay=p.add(*s['xy'])
        r=1.8 if p==main else 2.35
        display_title=name
        display_name=f"{display_title} · {' / '.join(s['lines'])}"
        if name in CROSS_STATIONS:
            display_name+=' · 资阳市'
        if name in TRANSFER_ONLY:
            display_name+=' · 仅站内换乘'
        elif not s['matched']:
            display_name+=' · 出入口未接入路网'
        elif any('估算' in source or distance>70 for _,_,source,distance in s['matched']):
            display_name+=' · 部分接驳距离估算'
        if s.get('estimated_approach'):
            style='fill="#a55c24" stroke="#fff6ed" data-approach="estimated"'
        elif s['matched']:
            style='fill="#243f4b" stroke="#fff6ed" data-approach="entrance"'
        else:
            style='fill="#fbfaf2" stroke="#243f4b" data-approach="none"'
        root.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="{r}" {style} data-panel="{p.name}" data-station="{esc(name)}" stroke-width=".7"><title>{esc(display_name)}</title></circle>')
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
    measure_km=20 if p==main else 8 if p==detail else 5
    selected_labels = overview_labels if p==main else inset_labels if p==detail else external_labels
    selected_labels=selected_labels|{n for n,s in stations.items() if not s['matched']}
    blocked=label_stations(p,point_labels,district_marks,selected_labels,measure_km)
    if p!=main:
        township_labels(p,blocked)
    if p==main:
        sx,sy=p.add(*stations['资阳北站']['xy'])
        label_x,label_y=sx-30,sy-29
        line(label_x-1,label_y+4,sx-3,sy-3,'#527582',.9)
        text(label_x,label_y,'资阳市站点周边',14,'#486972',650,'text-anchor="end" class="label"')
    annotate_measure(p,measure_km)
    root.append('</g>')
    rect(p.x,p.y,p.w,p.h,'none','rx="4" stroke="#9fb6bc" stroke-width="1"')

x=RIGHT+475
text(x,751,'图例',19,ink,700)
rect(x,773,22,15,coral,'rx="2"')
text(x+35,786,'步行 ≤ 1 公里的地表范围',15,ink,650)
line(x,811,x+22,811,red,2)
text(x+35,816,'步行 ≤ 1 公里的路段',15)
line(x,839,x+22,839,teal,1.85)
text(x+35,844,'成都市界 / 区县界',15)
line(x,867,x+22,867,'#74877e',1.2,'stroke-dasharray="3 2"')
text(x+35,872,'镇街边界（悬停看名称）',15)
root.append(f'<circle cx="{x+11}" cy="895" r="3.8" fill="#243f4b" stroke="#fff6ed" stroke-width=".8"/>')
text(x+35,900,'运营站点（悬停看站名）',15)
root.append(f'<circle cx="{x+11}" cy="923" r="3.8" fill="#a55c24" stroke="#fff6ed" stroke-width=".8"/>')
text(x+35,928,'站前接驳估算',15)
if any(not s['matched'] for s in stations.values()):
    root.append(f'<circle cx="{x+11}" cy="951" r="3.8" fill="#fbfaf2" stroke="#243f4b" stroke-width="1"/>')
    text(x+35,956,'未接入路网',15)
rect(x,969,22,15,cross_color,'rx="2"')
text(x+35,982,'资阳站点周边底图',15)
x=RIGHT
line(x,1039,END,1039,'#cbd7d6')
for i,s in enumerate([
    '色块按 8 米网格估算。棕色站点的站前接驳距离采用估算。',
    '成都市外仅绘 S3 资阳线跨市站周边。',
    f'图中显示 {len(townships)} 个镇街的全部或部分范围，补绘边界可能有偏差。',
    '天府站仅供站内换乘，以空心点标出。',
]):
    text(x,1068+i*25,s,15,muted)
line(x,1164,END,1164,'#cbd7d6')
for i,(url,label) in enumerate([
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://download.geofabrik.de/asia/china/sichuan.html','Geofabrik 四川路网'),
    ('https://amap-pc-ssr.amap.com/ssr/subway/chengdu-5101','高德地图运营线网'),
    ('https://www.xzqh.org/show/china/2025/51/510100.html','成都市行政区划 · 镇街名录'),
    ('https://github.com/thedavidweng/china-village-boundaries/releases/tag/v2026.06','四川镇街边界补充数据'),
]):
    xl=x+(i%2)*350
    yy=1189+(i//2)*21
    root.append(f'<a href="{esc(url)}" xlink:href="{esc(url)}">')
    text(xl,yy,label,13,'#486972')
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)
(folder/'chengdu-walk.svg').write_text(svg,encoding='utf-8',newline='\n')
print('Size',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

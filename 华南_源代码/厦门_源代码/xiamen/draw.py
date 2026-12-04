import html
import math
from datetime import datetime,timedelta,timezone

from common import *
from coastline import municipal_land
from coverage import pieces
from route_xiamen import load_routes

stamp,districts,points,ways,polys,relations,municipal,basemap = read_model()
city,stations,_,_,_,_,_,_,contribution = load_routes()
with (folder/'coverage.pkl').open('rb') as f:
    tiles = pickle.load(f)

WIDTH,HEIGHT = 1810,1260
RIGHT,END = 1043,1764
ink,muted,teal = '#1b3844','#536970','#244c5b'
coral, red = '#fa806b','#bf3e31'
paper, land_color = '#faf9f5','#fcfbf2'
cross_area=external_area(city,basemap)
scope=city.union(cross_area)
land, sea = municipal_land(scope,basemap['coast']), '#e0eef3'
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
detail=Panel('center',RIGHT,190,721,532,projection.transform(118.104,24.548),37400)
cross=Panel('zhangzhou',RIGHT,761,427,258,projection.transform(117.901,24.518),10900)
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
basemap_land=land.intersection(main_geom)
display_borders=shapely.union_all([districts[n][1].boundary.intersection(main_geom) for n in sorted(DISTRICTS)])
city_border = city.boundary.intersection(main_geom)
major_waters=shapely.union_all([g.intersection(main_geom) for _,_,g in polys['water'] if g.area>2e6 and g.intersects(main_geom)])
dry_limits = basemap_land.difference(major_waters).buffer(45)

root.append('<?xml version="1.0" encoding="UTF-8"?>')
root.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">')
root.append('<title id="title">厦门市地铁步行一公里覆盖图</title>')
root.append('<desc id="desc">厦门全市六区地铁步行一公里覆盖图，含六号线在漳州角美的五座载客站周边。珊瑚红色块按最短步行路网距离和八米地表网格估算。深红线表示可达步行路段。</desc>')
root.append(f'<metadata>Roads, waterways and boundaries: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Fujian snapshot {esc(stamp)}. WGS84 transverse Mercator, central meridian 118°E. Maximum walking network distance 1000 m. Surface estimate grid 8 m.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC","Source Han Sans SC",sans-serif} .label {paint-order:stroke fill;stroke:#fcfcf7;stroke-width:3.4;stroke-linejoin:round} a text{text-decoration:underline}</style>')
root.append('<defs>')
for p in panels:
    root.append(f'<clipPath id="{p.name}-clip"><rect x="{p.x}" y="{p.y}" width="{p.w}" height="{p.h}" rx="4"/></clipPath>')
    x,y = p.add(U0,V0)
    visible = (cross_area if p==cross else scope).intersection(p.box)
    root.append(f'<clipPath id="{p.name}-scope"><path d="{gpath(visible,"Polygon")}" clip-rule="evenodd" transform="matrix({p.scale:.11f} 0 0 {p.scale:.11f} {x:.5f} {y:.5f})"/></clipPath>')
add_def('xiamen-land',[basemap_land],'Polygon',16)
add_def('xiamen-sea',[scope.difference(land)],'Polygon',16)
add_def('zhangzhou-land',[basemap_land.intersection(cross_area)],'Polygon',5)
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
text(46,42,'厦门市',18,'#456370',600)
text(43,105,'地铁步行一公里覆盖图',56,ink,700)
text(47,140,'按步行路网到最近运营车站出入口的最短距离计算',18,muted)
local_date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(END,45,f'路网快照  {local_date}',16,'#546c72',500,'text-anchor="end"')
text(END,82,'6 个市辖区',21,ink,700,'text-anchor="end"')
line(46,154,END,154,'#cbd7d6')
text(46,179,'全市总览',19,ink,700)
text(RIGHT,179,'环湾线网放大',19,ink,700)
text(END,179,'5 条载客线路（含试乘） /  92 座车站',15,muted,500,'text-anchor="end"')
text(RIGHT,751,'6 号线 · 漳州市角美段',19,ink,700)


all_labels = {
    '海沧区':(117.980,24.540),'集美区':(118.011,24.669),'同安区':(118.124,24.785),
    '翔安区':(118.270,24.680),'湖里区':(118.126,24.536),'思明区':(118.119,24.443),
}
center_labels = {
    '海沧区':(117.977,24.550),'集美区':(118.019,24.652),'同安区':(118.153,24.682),
    '翔安区':(118.244,24.641),'湖里区':(118.141,24.536),'思明区':(118.125,24.446),
}
panel_labels={'city':list(all_labels),'center':list(center_labels)}
inset_labels = {
    '厦门火车站','厦门北站','岩内','镇海路','天竺山','前浯','蔡厝','华侨大学',
    '集美软件园北','海沧行政中心','五缘湾','高崎','官任','吕厝','马銮中心','一农','丙洲',
}
overview_labels = {'厦门北站','前浯'}


def anchor(name,panel):
    label=center_labels[name] if panel==detail else all_labels[name]
    reference=Point(projection.transform(*label))
    geom=districts[name][1]
    if geom.covers(reference) and panel.box.covers(reference) and land.covers(reference):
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
    p.place('xiamen-sea',f'fill="{sea}" fill-rule="evenodd"')
    p.place('xiamen-land',f'fill="{land_color}" fill-rule="evenodd"')
    p.place('zhangzhou-land',f'fill="{cross_color}" fill-rule="evenodd"')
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
        display_name=f"{name} · {' / '.join(s['lines'])}"
        if name in CROSS_STATIONS:
            display_name+=' · 漳州市'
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
    measure_km=10 if p==main else 5 if p==detail else 2
    selected_labels = overview_labels if p==main else inset_labels if p==detail else CROSS_STATIONS
    label_stations(p,point_labels,district_marks,selected_labels,measure_km)
    if p==main:
        sx,sy=p.add(*stations['角美中心']['xy'])
        label_x,label_y=p.x+25,sy+79
        line(label_x+40,label_y-18,sx+2,sy+7,'#527582',.9)
        text(label_x,label_y,'漳州市 · 6 号线',14,'#486972',650,'class="label"')
    for label,lon,lat in (('厦门湾',118.037,24.454),('同安湾',118.169,24.597),('九龙江口',117.992,24.427)):
        point=Point(projection.transform(lon,lat))
        if p.box.covers(point) and city.covers(point) and not land.covers(point):
            x,y=p.add(point.x,point.y)
            text(x,y,label,14,'#507580',500,'text-anchor="middle" letter-spacing="4"')
    annotate_measure(p,measure_km)
    root.append('</g>')
    rect(p.x,p.y,p.w,p.h,'none','rx="4" stroke="#9fb6bc" stroke-width="1"')

x=RIGHT+452
text(x,751,'图例',19,ink,700)
rect(x,773,22,15,coral,'rx="2"')
text(x+35,786,'步行 ≤ 1 公里的地表范围',15,ink,650)
line(x,811,x+22,811,red,2)
text(x+35,816,'步行 ≤ 1 公里的路段',15)
line(x,839,x+22,839,teal,1.85)
text(x+35,844,'厦门市界 / 区界',15)
line(x,867,x+22,867,'#7298a4',1.2,'stroke-dasharray="4 3"')
text(x+35,872,'水上行政界线',15)
root.append(f'<circle cx="{x+11}" cy="895" r="3.8" fill="#243f4b" stroke="#fff6ed" stroke-width=".8"/>')
text(x+35,900,'载客站点（悬停看站名）',15)
root.append(f'<circle cx="{x+11}" cy="923" r="3.8" fill="#a55c24" stroke="#fff6ed" stroke-width=".8"/>')
text(x+35,928,'站前接驳估算',15)
if any(not s['matched'] for s in stations.values()):
    root.append(f'<circle cx="{x+11}" cy="951" r="3.8" fill="#fbfaf2" stroke="#243f4b" stroke-width="1"/>')
    text(x+35,956,'未接入路网',15)
rect(x,969,22,15,cross_color,'rx="2"')
text(x+35,982,'漳州站点周边底图',15)
x=RIGHT
line(x,1039,END,1039,'#cbd7d6')
for i,s in enumerate([
    '色块按 8 米网格估算。棕色站点的站前接驳距离采用估算。',
    '厦门市外仅显示漳州市内 5 座 6 号线车站周边。',
    '4、6 号线纳入已开放载客试乘区段，3 号线截至蔡厝。',
]):
    text(x,1068+i*25,s,15,muted)
line(x,1164,END,1164,'#cbd7d6')
for i,(url,label) in enumerate([
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://download.geofabrik.de/asia/china/fujian.html','Geofabrik 福建路网'),
    ('https://amap-pc-ssr.amap.com/ssr/subway/xiamen-3502','高德地图载客线网'),
    ('https://www.fj.gov.cn/zwgk/ztzl/sxzygwzxsgzx/zx/202609/t20260917_7214541.htm','福建省政府 · 跨市 6 号线'),
]):
    xl=x+(i%2)*350
    yy=1189+(i//2)*21
    root.append(f'<a href="{esc(url)}" xlink:href="{esc(url)}">')
    text(xl,yy,label,13,'#486972')
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)
(folder/'xiamen-walk.svg').write_text(svg,encoding='utf-8',newline='\n')
print('Size',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

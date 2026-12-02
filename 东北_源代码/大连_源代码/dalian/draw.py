import html
import math
from datetime import datetime,timedelta,timezone

from common import *
from coastline import municipal_land
from coverage import pieces
from route_dalian import load_routes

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
west,south,east,north=city.bounds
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


span=max(east-west,(north-south)*963/642)*1.08
main=Panel('city',46,190,963,642,((west+east)/2,(south+north)/2),span)
detail=Panel('center',RIGHT,190,721,454,projection.transform(121.585,38.949),41400)
northeast=Panel('northeast',RIGHT,682,721,448,projection.transform(121.850,39.234),75500)
lvshun=Panel('lvshun',46,870,606,348,projection.transform(121.318,38.817),42200)
panels = (main,detail,northeast,lvshun)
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
root.append('<title id="title">大连市地铁步行一公里覆盖图</title>')
root.append('<desc id="desc">大连全市十个县级行政区的地铁步行一公里覆盖图。珊瑚红色块按到最近运营站口的最短步行路网距离和八米地表网格估算。深红线表示可达步行路段。附中心城区、金州至普兰店和旅顺口放大图。</desc>')
root.append(f'<metadata>Roads, waterways and boundaries: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Liaoning snapshot {esc(stamp)}. WGS84 transverse Mercator, central meridian 122°E. Maximum walking network distance 1000 m. Surface estimate grid 8 m.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC","Source Han Sans SC",sans-serif} .label {paint-order:stroke fill;stroke:#fcfcf7;stroke-width:3.4;stroke-linejoin:round} a text{text-decoration:underline}</style>')
root.append('<defs>')
for p in panels:
    root.append(f'<clipPath id="{p.name}-clip"><rect x="{p.x}" y="{p.y}" width="{p.w}" height="{p.h}" rx="4"/></clipPath>')
    x,y = p.add(U0,V0)
    visible = city.intersection(p.box)
    root.append(f'<clipPath id="{p.name}-scope"><path d="{gpath(visible,"Polygon")}" clip-rule="evenodd" transform="matrix({p.scale:.11f} 0 0 {p.scale:.11f} {x:.5f} {y:.5f})"/></clipPath>')
add_def('dalian-land',[basemap_land],'Polygon',16)
add_def('dalian-sea',[city.difference(land)],'Polygon',16)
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
text(46,42,'大连市',18,'#456370',600)
text(43,105,'地铁步行一公里覆盖图',56,ink,700)
text(47,140,'按步行路网到最近运营车站出入口的最短距离计算',18,muted)
local_date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(END,45,f'路网快照  {local_date}',16,'#546c72',500,'text-anchor="end"')
text(END,82,'10 个县级行政区',21,ink,700,'text-anchor="end"')
line(46,154,END,154,'#cbd7d6')
text(46,179,'全市总览',19,ink,700)
text(RIGHT,179,'中心城区放大',19,ink,700)
text(END,179,'6 条运营线路（3 号线含支线） /  100 座车站',15,muted,500,'text-anchor="end"')
text(RIGHT,671,'金州至普兰店放大',19,ink,700)
text(46,859,'旅顺口放大',19,ink,700)


all_labels = {
    '瓦房店市':(121.779,39.763),'庄河市':(122.975,39.921),'普兰店区':(122.170,39.640),
    '长海县':(122.754,39.260),'金州区':(121.873,39.217),'旅顺口区':(121.306,38.914),
    '甘井子区':(121.488,38.972),
}
center_labels = {
    '甘井子区':(121.474,38.991),'沙河口区':(121.556,38.883),
    '西岗区':(121.611,38.882),'中山区':(121.667,38.928),
    '金州区':(121.749,39.056),
}
district_positions = {
    'city':all_labels,
    'center':center_labels,
    'northeast':{'金州区': (121.919,39.157), '普兰店区': (121.993,39.390)},
    'lvshun':{'旅顺口区':(121.276,38.897)},
}
station_labels = {
    'city': set(),
    'center': {'大连北站','大连站','机场','西安路','后关','后盐','河口','海之韵',
               '梭鱼湾','虎滩新区','星海广场','姚家','红旗西路','革镇堡','体育中心','青泥洼桥'},
    'northeast': {'普兰店振兴街','普兰店开发区','普湾体育场','三十里堡','二十里堡',
                  '石河黄旗','九里','和平路','大连湾','开发区','金石滩','小窑湾'},
    'lvshun':{'旅顺新港','铁山','旅顺','塔河湾','龙王塘','黄泥川','蔡大岭','河口'},
}


def anchor(name,panel):
    label=district_positions[panel.name][name]
    reference=Point(projection.transform(*label))
    geom=districts[name][1]
    if geom.covers(reference) and panel.box.covers(reference) and (land.covers(reference) or name=='长海县'):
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
    p.place('dalian-sea',f'fill="{sea}" fill-rule="evenodd"')
    p.place('dalian-land',f'fill="{land_color}" fill-rule="evenodd"')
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
        for inset in (detail,northeast,lvshun):
            ll,bot,rr,top=inset.box.bounds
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
        root.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="{r}" {style} data-panel="{p.name}" data-station="{esc(name)}" stroke-width=".7"><title>{esc(display_name)}</title></circle>')
        point_labels.append((name,ax,ay))
    district_marks=[]
    for name in district_positions[p.name]:
        location = anchor(name,p)
        if location is None:
            continue
        x,y=p.add(*location)
        district_marks.append((x,y))
        text(x,y,name,20 if p==main else 18,ink,700,
             f'text-anchor="middle" class="label" data-district="{esc(name)}"')
    measure_km={'city':30,'center':8,'northeast':10,'lvshun':5}[p.name]
    excluded_labels = {n for n,s in stations.items() if not s['matched']}
    label_stations(p,point_labels,district_marks,station_labels[p.name] | (excluded_labels if p!=main else set()),measure_km)
    waters = {
        'city': [('渤海',121.262,39.434),('黄海',122.295,38.966)],
        'center': [('大连湾',121.691,38.995)],
        'northeast': [('普兰店湾',121.761,39.324)],
        'lvshun': [],
    }
    for label,lon,lat in waters[p.name]:
        point=Point(projection.transform(lon,lat))
        if p.box.covers(point) and city.covers(point) and not land.covers(point):
            x,y=p.add(point.x,point.y)
            text(x,y,label,14,'#507580',500,'text-anchor="middle" letter-spacing="4"')
    annotate_measure(p,measure_km)
    root.append('</g>')
    rect(p.x,p.y,p.w,p.h,'none','rx="4" stroke="#9fb6bc" stroke-width="1"')

x=686
text(x,859,'图例',19,ink,700)
rect(x,883,22,15,coral,'rx="2"')
text(x+35,896,'步行 ≤ 1 公里的地表范围',15,ink,650)
line(x,921,x+22,921,red,2)
text(x+35,926,'步行 ≤ 1 公里的路段',15)
line(x,949,x+22,949,teal,1.85)
text(x+35,954,'大连市界 / 区县界',15)
line(x,977,x+22,977,'#7298a4',1.2,'stroke-dasharray="4 3"')
text(x+35,982,'水上行政界线',15)
root.append(f'<circle cx="{x+11}" cy="1005" r="3.8" fill="#243f4b" stroke="#fff6ed" stroke-width=".8"/>')
text(x+35,1010,'运营站点（悬停看站名）',15)
root.append(f'<circle cx="{x+11}" cy="1033" r="3.8" fill="#a55c24" stroke="#fff6ed" stroke-width=".8"/>')
text(x+35,1038,'站前接驳估算',15)
if any(not s['matched'] for s in stations.values()):
    root.append(f'<circle cx="{x+11}" cy="1061" r="3.8" fill="#fbfaf2" stroke="#243f4b" stroke-width="1"/>')
    text(x+35,1066,'未接入路网',15)
line(x,1094,1009,1094,'#cbd7d6')
for i,s in enumerate([
    '沿道路、人行道、桥梁和通道计算。',
    '色块按 8 米网格估算，市界外留白。',
    '缺绘的站口、步道和门禁会影响局部范围。',
]):
    text(x,1122+i*23,s,14,muted)
x=RIGHT
line(x,1150,END,1150,'#cbd7d6')
for i,(url,label) in enumerate([
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://download.geofabrik.de/asia/china/liaoning.html','Geofabrik 辽宁路网'),
    ('https://amap-pc-ssr.amap.com/ssr/subway/dalian-2102','高德地图运营线网'),
    ('https://www.dltransgrp.com/query/index.do','大连交通集团 · 地铁查询'),
    ('https://www.ln.gov.cn/web/sqgk/xzqh/2025101310554615413/index.shtml','辽宁省政府 · 行政区划'),
]):
    xl=x+(i%2)*350
    yy=1173+(i//2)*21
    root.append(f'<a href="{esc(url)}" xlink:href="{esc(url)}">')
    text(xl,yy,label,13,'#486972')
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)
(folder/'dalian-walk.svg').write_text(svg,encoding='utf-8',newline='\n')
print('Size',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

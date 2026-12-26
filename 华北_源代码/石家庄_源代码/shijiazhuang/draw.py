import html
import math
from datetime import datetime,timedelta,timezone

from common import *
from coverage import pieces
from route_shijiazhuang import load_routes, shown_stations

stamp,districts,points,ways,polys,relations,municipal,basemap = read_model()
city,stations,_,_,_,_,_,_,contribution = load_routes()
with (folder/'coverage.pkl').open('rb') as f:
    tiles = pickle.load(f)
visible = shown_stations(city, stations, contribution)

WIDTH,HEIGHT = 1810,1242
TOWN_DATA_URL = 'https://map.ruiduobao.com/'
TOWN_DATA_LABEL = '锐多宝 · 历史镇街边界（学习研究用途）'
ink,muted,teal = '#1b3844','#536970','#244c5b'
coral, red = '#fa806b','#bf3e31'
paper, map_land, city_land = '#faf9f5','#edece4','#fcfbf2'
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


span=max(east-west,(north-south)*1075/1002)*1.105
main=Panel('city',46,190,1075,1002,((west+east)/2,(south+north)/2),span)
detail=Panel('center',1150,190,614,573,projection.transform(114.520,38.085),35000)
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
towns, town_source = load_towns(city, basemap)
towns = [(code, name, g) for code, name, g in towns if g.area > 1000]
town_union = shapely.union_all([g for _, _, g in towns])
town_gaps = city.difference(town_union.buffer(22))
town_borders = shapely.union_all([g.boundary for _,_,g in towns])
district_borders = shapely.union_all([g.boundary for _,g in rendered_districts.values()])
missing_stations = [name for name in visible if not stations[name]['matched']]
painted = sum(area.area for _,area,_ in tiles) / 1e6
walked = sum(roads.length for _,_,roads in tiles) / 1000

root.append('<?xml version="1.0" encoding="UTF-8"?>')
root.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">')
root.append('<title id="title">石家庄市地铁步行一公里覆盖图</title>')
root.append('<desc id="desc">石家庄二十二个区县的地铁步行一公里覆盖图，叠加约2020年乡镇、街道与社区服务中心参考界线。珊瑚红色块按步行路网最短距离和八米地表网格估算，深红线表示可达步行路段。右侧放大地铁沿线区域。</desc>')
root.append(f'<metadata>Roads, waterways and county boundaries: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Hebei snapshot {esc(stamp)}. Township overlay: {TOWN_DATA_URL}, circa 2020, for non-commercial research and education. WGS84/UTM 50N. Walking distance up to 1000 m. Surface estimate grid 8 m.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC","Source Han Sans SC",sans-serif} .label {paint-order:stroke fill;stroke:#fcfcf7;stroke-width:3.4;stroke-linejoin:round} a text{text-decoration:underline}</style>')
root.append('<defs>')
for p in (main,detail):
    root.append(f'<clipPath id="{p.name}-clip"><rect x="{p.x}" y="{p.y}" width="{p.w}" height="{p.h}" rx="4"/></clipPath>')
root.append('<pattern id="town-gap-fill" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M-2 2L2-2M0 7L7 0M5 9L9 5" stroke="#b1bdbc" stroke-width=".6"/></pattern>')
add_def('shijiazhuang-land',[city],'Polygon',16)
park_shapes = [g for _,_,g in polys['green'] if g.area>=42000]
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
add_def('town-borders',[town_borders],'LineString',13)
add_def('district-borders',[district_borders],'LineString',9)
add_def('city-border',[city.boundary],'LineString',9)
root.append('<g id="town-areas">')
for code, name, geom in towns:
    d = gpath(geom,'Polygon',23)
    if d:
        root.append(f'<path d="{d}" id="town-{code}" data-town="{esc(name)}" fill="transparent" stroke="none" fill-rule="evenodd"><title>{esc(name)}</title></path>')
root.append('</g>')
root.append('</defs>')

rect(0,0,WIDTH,HEIGHT,paper)
text(46,42,'石家庄市',18,'#456370',600)
text(43,105,'地铁步行一公里覆盖图',56,ink,700)
text(47,140,'按步行路网到最近运营车站出入口的最短距离计算',18,muted)
local_date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(1764,45,f'路网快照  {local_date}',16,'#546c72',500,'text-anchor="end"')
text(1764,82,f'{len(visible)} 座运营站 · {painted:.1f} 平方公里',21,ink,700,'text-anchor="end"')
text(1764,112,f'{walked:.1f} 公里可达路段',15,muted,500,'text-anchor="end"')
line(46,154,1764,154,'#cbd7d6')
text(46,179,'全市总览',19,ink,700)
text(1150,179,'地铁沿线放大',19,ink,700)


district_anchors = {
    '平山县': (113.87,38.43), '灵寿县': (114.15,38.49), '行唐县': (114.40,38.54),
    '新乐市': (114.74,38.41), '正定县': (114.60,38.22), '深泽县': (115.24,38.21),
    '无极县': (114.91,38.19), '晋州市': (115.08,37.96), '辛集市': (115.25,37.91),
    '赵县': (114.84,37.75), '藁城区': (114.81,37.99), '栾城区': (114.61,37.91),
    '高邑县': (114.56,37.60), '元氏县': (114.36,37.78), '赞皇县': (114.29,37.57),
    '井陉县': (114.08,37.92), '井陉矿区': (114.05,38.067), '鹿泉区': (114.30,38.04),
    '新华区': (114.446,38.094), '长安区': (114.568,38.082),
    '桥西区': (114.434,38.021), '裕华区': (114.552,38.012),
}
context_labels = [
    ('保定市',114.80,38.65), ('衡水市',115.47,38.13), ('邢台市',114.75,37.53),
    ('山西省',113.58,38.05),
]
town_label_desired = {
    '上庄镇','南牛镇','正定镇','诸福屯街道','三里屯街道','南村镇','西兆通镇',
    '铜冶镇','获鹿镇','大河镇','寺家庄镇','北郄马镇','方村镇','窦妪镇',
}


def label_at(p, point, label, size, color, weight, boxes, attr=''):
    x,y = p.add(point.x, point.y)
    half = len(label) * size * .50 + 4
    candidate = box(x-half, y-size, x+half, y+4)
    area = box(p.x+8,p.y+12,p.x+p.w-8,p.y+p.h-30)
    if not area.covers(candidate) or any(candidate.intersects(old) for old in boxes):
        return
    text(x,y,label,size,color,weight,f'class="label" text-anchor="middle" {attr}')
    boxes.append(candidate)


def annotate_boundaries(p, boxes):
    for name, lonlat in district_anchors.items():
        if p == main and name in {'新华区','长安区','桥西区','裕华区'}:
            continue
        g = districts[name][1].intersection(p.box)
        if g.area * p.scale**2 < 450:
            continue
        g_parts = [piece for piece in pieces(g,'Polygon')]
        if not g_parts:
            continue
        ref = Point(projection.transform(*lonlat))
        if not g.covers(ref):
            ref = max(g_parts, key=lambda piece: piece.area).representative_point()
        label_at(p,ref,name,18 if p==main else 16,ink,700,boxes,f'data-district="{name}"')
    for code,name,g in sorted(towns, key=lambda record:(record[1] not in town_label_desired, -record[2].area,record[0])):
        inside = g.intersection(p.box)
        if inside.area * p.scale**2 < (650 if p==main else 880):
            continue
        if not name.endswith(('街道','镇','乡','社区服务中心')):
            continue
        label = name.removesuffix('社区服务中心').removesuffix('街道')
        for suffix in ('苗族布依族乡','布依族苗族乡','苗族乡','布依族乡'):
            if name.endswith(suffix):
                label = name.removesuffix(suffix) + '乡'
                break
        point = max(pieces(inside,'Polygon'),key=lambda part:part.area).representative_point()
        label_at(p,point,label,11 if p==main else 12,'#536b71',500,boxes,f'data-town-label="{esc(code)}"')


def annotate_measure(p,span):
    right,top=p.x+p.w-38,p.y+29
    text(right,top,'北',13,ink,600,'text-anchor="middle"')
    path(f'M{right:.2f},{top+7:.2f}l-6,22 6,-4 6,4z',f'fill="{ink}"')
    x,y=p.x+27,p.y+p.h-28
    end=span*1000*p.scale
    rect(x-14,y-24,end+59,40,'#fafbf6','rx="3" opacity=".9"')
    line(x,y,x+end,y,ink,1.2)
    for i in range(3):
        a=x+i*end/2
        line(a,y-4,a,y+4,ink,1.2)
        text(a,y-8,f'{i*span/2:g}',12,ink,500,'text-anchor="middle"')
    text(x+end+12,y-8,'公里',12,ink,500)


for p in (main,detail):
    root.append(f'<g clip-path="url(#{p.name}-clip)">')
    rect(p.x,p.y,p.w,p.h,map_land)
    p.place('shijiazhuang-land',f'fill="{city_land}" fill-rule="evenodd"')
    gap = town_gaps.intersection(p.box)
    d = gpath(gap,'Polygon',22)
    if d:
        x,y=p.add(U0,V0)
        scale=p.scale
        clip_id=f'{p.name}-town-gaps'
        root.append(f'<clipPath id="{clip_id}"><path d="{d}" transform="matrix({scale:.11f} 0 0 {scale:.11f} {x:.5f} {y:.5f})" clip-rule="evenodd"/></clipPath>')
        rect(p.x,p.y,p.w,p.h,'url(#town-gap-fill)',f'clip-path="url(#{clip_id})"')
    p.place('parks','fill="#dce8d5" fill-rule="evenodd" opacity=".66"')
    use_lines(p,'waterline','#c8dce2',.62)
    p.place('water-area','fill="#d4e7ee" fill-rule="evenodd"')
    if p==detail:
        use_lines(p,'street','#d4d8d0',.5,extras='stroke-linecap="round"')
    use_lines(p,'minor','#d6d9d1',.44 if p==main else .65)
    use_lines(p,'main','#bec9c7',.68 if p==main else .95,extras='stroke-linecap="round"')
    use_lines(p,'rail','#a2b4bc',.60 if p==main else .73,extras=f'stroke-dasharray="{2.5/p.scale:.3f} {2.8/p.scale:.3f}"')
    p.place('walk-area',f'fill="{coral}" fill-rule="evenodd"')
    use_lines(p,'walk-roads',red,.28 if p==main else .57,extras='stroke-linecap="butt" opacity=".91"')
    use_lines(p,'town-borders','#79939a',.72 if p==main else .89,extras='stroke-linejoin="round"')
    use_lines(p,'district-borders',teal,1.25 if p==main else 1.30,extras='stroke-linejoin="round"')
    use_lines(p,'city-border',teal,2.1 if p==main else 1.7,extras='stroke-linejoin="round"')
    for code, name, geom in towns:
        if geom.intersects(p.box):
            p.place(f'town-{code}', f'aria-label="{esc(name)}"')
    if p==main:
        ll,bot,rr,top=detail.box.bounds
        x,y=p.add(ll,top)
        w,h=(rr-ll)*p.scale,(top-bot)*p.scale
        rect(x,y,w,h,'none','stroke="#537178" stroke-width="1.05" stroke-dasharray="4 4"')
        for name,lon,lat in context_labels:
            ax,ay=p.add(*projection.transform(lon,lat))
            if p.x+43 < ax < p.x+p.w-43 and p.y+25 < ay < p.y+p.h-25:
                text(ax,ay,name,16,'#68838b',500,'text-anchor="middle" class="label" letter-spacing="1.3"')
    labels = [box(p.x+p.w-67,p.y+11,p.x+p.w-10,p.y+66)]
    annotate_boundaries(p,labels)
    for name,s in stations.items():
        pos=Point(s['xy'])
        if name not in visible or not p.box.covers(pos):
            continue
        ax,ay=p.add(*s['xy'])
        r=1.8 if p==main else 2.35
        display_name=f"{name} · {' / '.join(s['lines'])}"
        if not s['matched']:
            display_name+=' · 出入口未接入路网'
            style='fill="#fbfaf2" stroke="#243f4b"'
        elif any(source.endswith('接驳估算') for _, _, source, _ in s['matched']):
            display_name+=' · 站前接驳估算'
            style='fill="#a86325" stroke="#fff6ed"'
        else:
            style='fill="#243f4b" stroke="#fff6ed"'
        root.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="{r}" {style} stroke-width=".7"><title>{esc(display_name)}</title></circle>')
    annotate_measure(p,30 if p==main else 5)
    root.append('</g>')
    rect(p.x,p.y,p.w,p.h,'none','rx="4" stroke="#9fb6bc" stroke-width="1"')

x=1150
text(x,800,'图例',24,ink,700)
rect(x,819,22,15,coral,'rx="2"')
text(x+34,832,'步行 ≤ 1 公里覆盖估算',16,ink,650)
line(x,853,x+22,853,red,2)
text(x+34,858,'步行 ≤ 1 公里的路段',15)
line(x+330,828,x+352,828,teal,1.8)
text(x+364,832,'市界 / 区县界',15)
line(x+330,853,x+352,853,'#79939a',1)
text(x+364,858,'乡镇 / 街道参考界线',15)
for cx, fill, stroke in [(10,'#243f4b','#fff6ed'), (192,'#a86325','#fff6ed'), (340,'#fbfaf2','#243f4b')]:
    root.append(f'<circle cx="{x+cx}" cy="881" r="3.8" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
text(x+34,886,'运营车站',15)
text(x+207,886,'站口接驳估算',15)
text(x+364,886,'站口未能接入路网',15)
line(x,906,1764,906,'#cbd7d6')
text(x,935,'读图说明',21,ink,700)
for i,s in enumerate([
    '纳入 1、2、3 号线，含 12 月 26 日新开的 4 站。',
    '沿可步行道路和通道计算，珊瑚红色块按 8 米网格估算。',
    (f'{len(missing_stations)} 座车站缺少路网接入资料，已用空心圆标出。'
     if missing_stations else '所有 64 座运营站均已接入路网，悬停可查看站名。'),
    f'镇街沿用{town_source}，斜线是数据缺口。',
]):
    text(x,963+i*24,s,15.5,muted)
line(x,1060,1764,1060,'#cbd7d6')
text(x,1085,'数据来源',17,ink,700)
for i,(url,label) in enumerate([
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://download.geofabrik.de/asia/china/hebei.html','Geofabrik 河北 OpenStreetMap 路网快照'),
    ('https://amap.com/ssr/subway/shijiazhuang-1301','高德地图 · 运营线路和站点'),
    ('https://hbxw.hebnews.cn/news.html?id=652159','石家庄轨道交通 · 1 号线延伸段公告'),
    ('https://map.baidu.com/','百度地图 · 补充出入口'),
    (TOWN_DATA_URL,TOWN_DATA_LABEL),
]):
    xl=x+(i%2)*330
    yy=1113+(i//2)*24
    root.append(f'<a href="{esc(url)}" xlink:href="{esc(url)}">')
    text(xl,yy,label,13,'#486972')
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)+'\n'
(folder/'shijiazhuang-walk.svg').write_text(svg,encoding='utf-8',newline='\n')
print('Size',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

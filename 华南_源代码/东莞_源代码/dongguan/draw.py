import html
import math
from datetime import datetime,timedelta,timezone

from common import *
from coastline import land_from_coast
from coverage import pieces
from route_dongguan import load_routes, shown_stations

stamp,districts,points,ways,polys,relations,municipal,basemap = read_model()
city,stations,_,_,_,_,_,_,contribution = load_routes()
with (folder/'coverage.pkl').open('rb') as f:
    tiles = pickle.load(f)
visible = shown_stations(city, stations, contribution)

WIDTH,HEIGHT = 1810,1242
ink,muted,teal = '#1b3844','#536970','#244c5b'
water ='#dfedf2'
coral, red = '#fa806b','#bf3e31'
paper, map_land, city_land = '#faf9f5','#edece4','#fcfbf2'
land_frame=city.buffer(1500).envelope
land_scope=city.intersection(land_from_coast(basemap['coast'],land_frame))
west,south,east,north=land_scope.bounds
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
detail=Panel('center',1150,190,614,573,projection.transform(113.796,22.947),48000)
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
basemap_land=land_from_coast(basemap['coast'],main_geom)
dongguan_land=city.intersection(basemap_land)
town_union=shapely.union_all([g for _,g in rendered_districts.values()])
unassigned_land=dongguan_land.difference(town_union)
display_borders=shapely.union_all([g.boundary.intersection(main_geom) for n,(_,g) in districts.items() if n in DISTRICTS])
city_border = city.boundary.intersection(main_geom)
major_waters=shapely.union_all([g.intersection(main_geom) for _,_,g in polys['water'] if g.area>2e6 and g.intersects(main_geom)])
dry_limits = basemap_land.difference(major_waters).buffer(45)

root.append('<?xml version="1.0" encoding="UTF-8"?>')
root.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">')
root.append('<title id="title">东莞市地铁步行一公里覆盖图</title>')
root.append('<desc id="desc">东莞全市二十八个镇及四个街道的地铁步行一公里覆盖图。珊瑚红色块按步行路网最短距离和八米地表网格估算，深红线表示可达步行路段。右侧放大地铁沿线区域。</desc>')
root.append(f'<metadata>Roads, waterways and boundaries: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Guangdong snapshot {esc(stamp)}. WGS84/UTM 50N. Maximum walking network distance 1000 m. Surface estimate grid 8 m.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC","Source Han Sans SC",sans-serif} .label {paint-order:stroke fill;stroke:#fcfcf7;stroke-width:3.4;stroke-linejoin:round} a text{text-decoration:underline}</style>')
root.append('<defs>')
for p in (main,detail):
    root.append(f'<clipPath id="{p.name}-clip"><rect x="{p.x}" y="{p.y}" width="{p.w}" height="{p.h}" rx="4"/></clipPath>')
add_def('base-land',[basemap_land],'Polygon',21)
add_def('dongguan-land',[dongguan_land],'Polygon',16)
add_def('unassigned-land',[unassigned_land],'Polygon',16,1000)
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
text(46,42,'东莞市',18,'#456370',600)
text(43,105,'地铁步行一公里覆盖图',56,ink,700)
text(47,140,'按步行路网到最近运营车站出入口的最短距离计算',18,muted)
local_date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(1764,45,f'路网快照  {local_date}',16,'#546c72',500,'text-anchor="end"')
text(1764,82,'28 个镇 · 4 个街道',21,ink,700,'text-anchor="end"')
line(46,154,1764,154,'#cbd7d6')
text(46,179,'全市总览',19,ink,700)
text(1150,179,'地铁沿线放大',19,ink,700)


all_labels = {
    '莞城街道': (113.748,23.044), '东城街道': (113.794,23.017),
    '万江街道': (113.698,23.045), '南城街道': (113.726,22.985),
    '石龙镇': (113.859,23.108), '石排镇': (113.945,23.092),
    '茶山镇': (113.875,23.045), '企石镇': (114.015,23.073),
    '桥头镇': (114.094,23.029), '东坑镇': (113.945,22.976),
    '横沥镇': (113.988,23.020), '常平镇': (114.030,22.982),
    '虎门镇': (113.699,22.823), '长安镇': (113.783,22.816),
    '沙田镇': (113.607,22.884), '厚街镇': (113.685,22.917),
    '寮步镇': (113.859,22.988), '大岭山镇': (113.812,22.878),
    '大朗镇': (113.915,22.892), '黄江镇': (113.975,22.869),
    '樟木头镇': (114.094,22.904), '谢岗镇': (114.150,22.983),
    '塘厦镇': (114.071,22.820), '清溪镇': (114.180,22.860),
    '凤岗镇': (114.150,22.746), '麻涌镇': (113.565,23.028),
    '中堂镇': (113.651,23.092), '高埗镇': (113.718,23.103),
    '石碣镇': (113.793,23.109), '望牛墩镇': (113.666,23.045),
    '洪梅镇': (113.611,22.996), '道滘镇': (113.678,22.976),
}
center_labels = {
    **all_labels,
    '南城街道': (113.747,22.978), '厚街镇': (113.679,22.922),
    '大朗镇': (113.927,22.902), '道滘镇': (113.676,22.985),
}
panel_labels = {
    'city': list(all_labels),
    'center': ['莞城街道','东城街道','万江街道','南城街道','石龙镇','石碣镇','茶山镇','寮步镇',
               '望牛墩镇','洪梅镇','道滘镇','厚街镇','虎门镇','长安镇','大岭山镇','大朗镇','黄江镇'],
}
context_labels = [
    ('广州市',113.557,23.142), ('惠州市',114.195,23.08),
    ('深圳市',113.944,22.739), ('珠江口',113.595,22.775),
]
park_label = max(pieces(unassigned_land,'Polygon'),key=lambda g:g.area).representative_point()


def anchor(name,panel):
    label=center_labels[name] if panel==detail else all_labels[name]
    reference=Point(projection.transform(*label))
    geom=districts[name][1]
    x0,y0,x1,y1 = panel.box.bounds
    mx = (10*len(name)+6) / panel.scale
    my = 24 / panel.scale
    safe_label_box = box(x0+mx,y0+my,x1-mx,y1-my)
    if safe_label_box.covers(reference) and geom.covers(reference) and dry_limits.covers(reference):
        return tuple(reference.coords)[0]
    in_panel=geom.intersection(safe_label_box).intersection(dry_limits)
    print('Adjusted district label',name,panel.name,flush=True)
    largest = max(pieces(in_panel, 'Polygon'), key=lambda p:p.area, default=None)
    return tuple(largest.representative_point().coords)[0] if largest else None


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
    rect(p.x,p.y,p.w,p.h,water)
    p.place('base-land',f'fill="{map_land}" fill-rule="evenodd"')
    p.place('dongguan-land',f'fill="{city_land}" fill-rule="evenodd"')
    p.place('unassigned-land','fill="#edf0e4" fill-rule="evenodd"')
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
    use_lines(p,'district-dry-borders',teal,1.11 if p==main else 1.38,extras='stroke-linejoin="round"')
    use_lines(p,'district-wet-borders','#7198a4',.93,extras=f'stroke-dasharray="{3.5/p.scale:.3f} {3.3/p.scale:.3f}"')
    use_lines(p,'city-dry-border',teal,1.82 if p==main else 1.65,extras='stroke-linejoin="round"')
    use_lines(p,'city-wet-border','#73949e',1.25,extras=f'stroke-dasharray="{6/p.scale:.3f} {3.5/p.scale:.3f}"')
    if p==main:
        ll,bot,rr,top=detail.box.bounds
        x,y=p.add(ll,top)
        w,h=(rr-ll)*p.scale,(top-bot)*p.scale
        rect(x,y,w,h,'none','stroke="#537178" stroke-width="1.05" stroke-dasharray="4 4"')
        for name,lon,lat in context_labels:
            ax,ay=p.add(*projection.transform(lon,lat))
            if p.x+43 < ax < p.x+p.w-43 and p.y+25 < ay < p.y+p.h-25:
                text(ax,ay,name,16,'#68838b',500,'text-anchor="middle" class="label" letter-spacing="1.3"')
    if p.box.covers(park_label):
        ax,ay=p.add(park_label.x,park_label.y)
        text(ax,ay,'生态园一带',12,'#64736b',500,'text-anchor="middle" class="label"')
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
    for name in panel_labels[p.name]:
        location=anchor(name,p)
        if location is None:
            continue
        x,y=p.add(*location)
        label=name.removesuffix('镇').removesuffix('街道')
        text(x,y,label,17 if p==main else 17,ink,700,
             f'text-anchor="middle" class="label" data-district="{esc(name)}"')
    annotate_measure(p,20 if p==main else 10)
    root.append('</g>')
    rect(p.x,p.y,p.w,p.h,'none','rx="4" stroke="#9fb6bc" stroke-width="1"')

x=1150
text(x,799,'图例',24,ink,700)
rect(x,820,22,15,coral,'rx="2"')
text(x+34,833,'步行 ≤ 1 公里的地表范围',16,ink,650)
line(x,854,x+22,854,red,2)
text(x+34,859,'步行 ≤ 1 公里的路段',15)
line(x+330,828,x+352,828,teal,1.85)
text(x+364,833,'市界 / 镇街界',15)
line(x+330,854,x+352,854,'#7298a4',1.2,'stroke-dasharray="4 3"')
text(x+364,859,'图幅内的水上界线',15)
root.append(f'<circle cx="{x+10}" cy="881" r="3.8" fill="#243f4b" stroke="#fff6ed" stroke-width=".8"/>')
text(x+34,886,'运营车站（悬停看站名）',15)
root.append(f'<circle cx="{x+341}" cy="881" r="3.8" fill="#a86325" stroke="#fff6ed" stroke-width=".8"/>')
text(x+364,886,'站前接驳估算',15)
line(x,906,1764,906,'#cbd7d6')
text(x,935,'读图说明',21,ink,700)
for i,s in enumerate([
    '沿道路、人行道、桥和通道计算，区界不截断步行路径。',
    '色块按 8 米网格估算，部分站口接驳、路网和门禁资料影响精度。',
    '纳入东莞 1、2 号线和深圳深理工站可步行跨界部分。',
    '镇街名称省略后缀，生态园一带沿用底图的镇街缺口。',
]):
    text(x,963+i*24,s,16,muted)
line(x,1060,1764,1060,'#cbd7d6')
text(x,1085,'数据来源',17,ink,700)
for i,(url,label) in enumerate([
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://download.geofabrik.de/asia/china/guangdong.html','Geofabrik 广东路网快照'),
    ('https://amap-pc-ssr.amap.com/ssr/subway/dongguan-4419','高德地图 · 运营线路与站点'),
    ('https://gdjt.dg.gov.cn/gkmlpt/content/4/4472/post_4472256.html','东莞市交通运输局 · 线网'),
    ('https://map.baidu.com/','百度地图 · 补充出入口'),
    ('https://www.dg.gov.cn/zjdz/dzgk/xzqh/content/mpost_2824924.html','东莞市政府 · 行政区划'),
]):
    xl=x+(i%2)*330
    yy=1113+(i//2)*24
    root.append(f'<a href="{esc(url)}" xlink:href="{esc(url)}">')
    text(xl,yy,label,13,'#486972')
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)+'\n'
(folder/'dongguan-walk.svg').write_text(svg,encoding='utf-8',newline='\n')
print('Size',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

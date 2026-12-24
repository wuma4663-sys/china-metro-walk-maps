import html
import math
from datetime import datetime, timedelta, timezone

from common import *
from coverage import pieces
from route_chongqing import load_routes


stamp,districts,_,_,areas,_,_,basemap=read_model()
city,stations,*_=load_routes()
with (folder/'coverage.pkl').open('rb') as file:
    tiles=pickle.load(file)
towns=township_features(city)
origin_x=math.floor(city.bounds[0]/1000)*1000
origin_y=math.ceil(city.bounds[3]/1000)*1000
width,height=1840,1230
ink='#1b3844'
muted='#526970'
red='#bb4437'
salmon='#f7826c'
teal='#365b66'
town_color='#6b8078'
paper='#faf9f5'
land='#fcfbf1'
root=[]


def escape(value):
    return html.escape(str(value),quote=True)


def path_data(geometry, kind, tolerance):
    if tolerance:
        geometry=geometry.simplify(tolerance,preserve_topology=(kind=='Polygon'))

    def coordinates(values, closed):
        parts=[]
        old=None
        for x,y in values:
            xy=round(x-origin_x,1),round(origin_y-y,1)
            if xy==old:
                continue
            if old is None:
                parts.append(f'M{xy[0]:g},{xy[1]:g}')
            elif xy[0]==old[0]:
                parts.append(f'V{xy[1]:g}')
            elif xy[1]==old[1]:
                parts.append(f'H{xy[0]:g}')
            else:
                parts.append(f'L{xy[0]:g},{xy[1]:g}')
            old=xy
        return ''.join(parts)+('z' if closed else '')

    if kind=='Polygon':
        return ''.join(coordinates(p.exterior.coords[:-1],True)+''.join(coordinates(r.coords[:-1],True)
                       for r in p.interiors) for p in pieces(geometry,'Polygon') if p.area>1)
    return ''.join(coordinates(line.coords,False) for line in pieces(geometry,'LineString') if line.length>1)


def path(d, attributes=''):
    if d:
        root.append(f'<path d="{d}" {attributes}/>')


def text(x,y,word,size=16,fill=ink,weight=400,attrs=''):
    root.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" font-weight="{weight}" {attrs}>{escape(word)}</text>')


def rect(x,y,w,h,fill,attrs=''):
    root.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" {attrs}/>')


def line(x,y,u,v,color,stroke=1,attrs=''):
    path(f'M{x:.2f},{y:.2f}L{u:.2f},{v:.2f}',f'fill="none" stroke="{color}" stroke-width="{stroke}" {attrs}')


class Panel:
    def __init__(self,name,x,y,w,h,bounds,padding):
        west,south,east,north=bounds
        self.name,self.x,self.y,self.w,self.h=name,x,y,w,h
        self.scale=min((w-2*padding)/(east-west),(h-2*padding)/(north-south))
        self.left=(west+east-w/self.scale)/2
        self.top=(south+north+h/self.scale)/2
        self.box=box(self.left,self.top-h/self.scale,self.left+w/self.scale,self.top)
        a,b=self.project(origin_x,origin_y)
        self.transform=f'matrix({self.scale:.12f} 0 0 {self.scale:.12f} {a:.5f} {b:.5f})'

    def project(self,x,y):
        return self.x+(x-self.left)*self.scale,self.y+(self.top-y)*self.scale

    def use(self,key,attributes=''):
        root.append(f'<use href="#{key}" xlink:href="#{key}" transform="{self.transform}" {attributes}/>')

    def lines(self,key,color,stroke,dashed=None):
        style=f'fill="none" stroke="{color}" stroke-width="{stroke/self.scale:.3f}"'
        if dashed:
            style+=f' stroke-dasharray="{dashed[0]/self.scale:.3f} {dashed[1]/self.scale:.3f}"'
        self.use(key,style)


def station_bounds(selected):
    return shapely.geometry.MultiPoint([s['xy'] for s in selected]).bounds


central=[s for s in stations.values() if s['lines']!=['璧铜线']]
west=[s for s in stations.values() if set(s['lines'])&{'璧铜线','江跳线'}]
overview=Panel('city',44,176,518,480,city.bounds,25)
southwest=Panel('west',44,698,518,452,station_bounds(west),54)
focus=Panel('center',585,176,1211,804,station_bounds(central),52)
panels=(overview,southwest,focus)
detail_area=focus.box.union(southwest.box)
shapely.prepare(detail_area)

district_boundaries=shapely.union_all([g.boundary for _,g in districts.values()]).intersection(city)
town_boundaries=shapely.union_all([g.boundary for _,_,g in towns]).intersection(city)
major_water=[g for _,_,g in areas['water'] if g.area>100000]


def layer(key,geometries,kind,tol):
    root.append(f'<g id="{key}">')
    for g in geometries:
        path(path_data(g,kind,tol))
    root.append('</g>')


root.append('<?xml version="1.0" encoding="UTF-8"?>')
root.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">')
root.append('<title id="title">重庆市轨道交通步行一公里覆盖图</title>')
root.append('<desc id="description">沿步行路网到运营车站出入口或估算接驳点的最短距离，以珊瑚红表示一公里以内。图中标出重庆市区县和镇街，含中心城区及渝西局部放大图。</desc>')
root.append(f'<metadata>OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Geofabrik Chongqing snapshot {escape(stamp)}. Supplemental township shapes from china-village-boundaries v2026.06. Walking network budget 1000 m. Surface grid 8 m. WGS84 transverse Mercator, 106.55°E.</metadata>')
root.append('<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC","PingFang SC",sans-serif}.label{paint-order:stroke fill;stroke:#fdfcf4;stroke-width:3;stroke-linejoin:round}a text{text-decoration:underline}</style>')
root.append('<defs>')
layer('municipal-outline',[city],'Polygon',20)
layer('district-lines',[district_boundaries],'LineString',17)
layer('town-lines',[town_boundaries],'LineString',17)
layer('parks',[g.intersection(detail_area) for _,_,g in areas['green'] if g.area>65000 and detail_area.intersects(g)],'Polygon',17)
layer('water',major_water,'Polygon',14)
layer('waterline',basemap['waterline'],'LineString',15)
for key,tolerance in {'minor':10,'main':13,'street':8}.items():
    layer(key,(g.intersection(detail_area) for g in basemap[key] if detail_area.intersects(g)),'LineString',tolerance)
layer('walk-area',[a for _,a,_ in tiles],'Polygon',1.2)
layer('walk-roads',[g for _,_,g in tiles],'LineString',.2)
for panel in panels:
    root.append(f'<clipPath id="{panel.name}-clip"><rect x="{panel.x}" y="{panel.y}" width="{panel.w}" height="{panel.h}" rx="5"/></clipPath>')
    d=path_data(city,'Polygon',13)
    root.append(f'<clipPath id="{panel.name}-land"><path d="{d}" transform="{panel.transform}" clip-rule="evenodd"/></clipPath>')
for code,properties,g in towns:
    d=path_data(g,'Polygon',18)
    label=properties['district']+' · '+properties['name']
    if properties['source']!='OSM':
        label+=' · 边界补绘'
    root.append(f'<path id="town-{code}" d="{d}" fill-rule="evenodd"><title>{escape(label)}</title></path>')
root.append('</defs>')

rect(0,0,width,height,paper)
text(46,44,'重庆市',18,teal,650)
text(44,105,'轨道交通步行一公里覆盖图',53,ink,700)
text(47,139,'按步行路网最短距离计算',18,muted)
date=datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=8))).date().isoformat()
text(1796,45,f'路网快照  {date}',16,muted,500,'text-anchor="end"')
route_count=len({record['ln'] for record in sources()['l']})
text(1796,88,f'{route_count} 条运营线路  /  {len(stations)} 座车站',22,ink,700,'text-anchor="end"')
line(44,153,1796,153,'#cbd7d6')
text(44,168,f'全市总览  ·  {len(districts)} 个区县',16,ink,700)
text(44,688,'渝西  ·  璧铜线与江跳线沿线',18,ink,700)
text(585,168,'中心城区与运营线网',18,ink,700)

selected_labels={
    '小什字','较场口','李子坝','重庆北站南广场','重庆西站','重庆东站','江北机场T2航站楼','江北机场T3航站楼',
    '观音桥','红旗河沟','悦港北路','北碚','沙河坝','复兴','两江影视城','黄岭','石船','龙兴','复盛',
    '江北城','石马河立交','沙坪坝','磁器口','井口','光电园','国博中心','礼嘉','金童路',
    '花石沟','南坪','鱼洞','茶园','跳磴','大渡口','兰花路','跳磴南','大学城','璧山','铜梁西',
    '铜梁龙城天街','科创新城','庆隆','大路','河边','璧城','双福','石林寺','九龙园','享堂','圣泉寺','江津高铁',
}
condensed={'石柱土家族自治县':'石柱县','秀山土家族苗族自治县':'秀山县',
           '酉阳土家族苗族自治县':'酉阳县','彭水苗族土家族自治县':'彭水县',
           '江北机场T2航站楼':'江北机场 T2','江北机场T3航站楼':'江北机场 T3',
           '重庆北站南广场':'重庆北站南广场'}


def add_label(panel,position,label,size,blocked,*,color=ink,weight=600,attrs='',station=False):
    x,y=panel.project(*position)
    half=max(size,len(label)*size/2)
    offsets=((0,-8),(0,17),(half+5,4),(-half-5,4),(0,-22),(0,32)) if station else ((0,0),)
    for dx,dy in offsets:
        xx,yy=x+dx,y+dy
        rectg=box(xx-half-2,yy-size-1,xx+half+2,yy+3)
        if not (panel.x+5<xx-half<xx+half<panel.x+panel.w-5 and
                panel.y+size+4<yy<panel.y+panel.h-8):
            continue
        if any(rectg.intersects(existing) for existing in blocked):
            continue
        text(xx,yy,label,size,color,weight,f'text-anchor="middle" class="label" {attrs}')
        blocked.append(rectg)
        return


def measures(panel,km):
    x,y=panel.x+23,panel.y+panel.h-24
    end=km*1000*panel.scale
    rect(x-9,y-24,end+58,36,'#fbfaf3','rx="3" opacity=".94"')
    line(x,y,x+end,y,ink,1.25)
    for i in range(3):
        px=x+i*end/2
        line(px,y-4,px,y+4,ink,1.1)
        text(px,y-7,f'{i*km/2:g}',11,ink,500,'text-anchor="middle"')
    text(x+end+8,y-7,'公里',11)
    ax,ay=panel.x+panel.w-26,panel.y+22
    text(ax,ay,'北',13,ink,650,'text-anchor="middle"')
    path(f'M{ax:.2f},{ay+7:.2f}l-5,19 5,-4 5,4z',f'fill="{ink}"')
    return [box(x-9,y-24,x+end+49,y+12),box(ax-10,ay-14,ax+10,ay+31)]


for panel in panels:
    root.append(f'<g clip-path="url(#{panel.name}-clip)">')
    rect(panel.x,panel.y,panel.w,panel.h,'#fffefa')
    root.append(f'<g clip-path="url(#{panel.name}-land)">')
    panel.use('municipal-outline',f'fill="{land}" fill-rule="evenodd"')
    if panel!=overview:
        panel.use('parks','fill="#dbe7d4" opacity=".64" fill-rule="evenodd"')
        panel.lines('street','#d7dad3',.45)
        panel.lines('minor','#d2d8d3',.62)
        panel.lines('main','#becac8',.9)
    panel.lines('waterline','#c3d9df',.54 if panel==overview else .74)
    panel.use('water','fill="#d1e4eb" fill-rule="evenodd"')
    panel.use('walk-area',f'fill="{salmon}" fill-rule="evenodd"')
    panel.lines('walk-roads',red,.27 if panel==overview else .65)
    panel.lines('town-lines',town_color,.32 if panel==overview else .75,(1,1) if panel==overview else (3,2.5))
    panel.lines('district-lines',teal,.78 if panel==overview else 1.40)
    for code,properties,g in towns:
        if g.intersects(panel.box):
            panel.use(f'town-{code}',f'fill="transparent" pointer-events="fill" data-township="{code}" data-township-source="{escape(properties["source"])}"')
    root.append('</g>')
    panel.lines('municipal-outline',teal,1.22 if panel==overview else 1.55)
    if panel==overview:
        for inset in (focus,southwest):
            west,south,east,north=inset.box.bounds
            x,y=panel.project(west,north)
            rect(x,y,(east-west)*panel.scale,(north-south)*panel.scale,'none','stroke="#738a91" stroke-width="1" stroke-dasharray="3 3" pointer-events="none"')
    marks={}
    for name,s in stations.items():
        if not panel.box.covers(Point(s['xy'])):
            continue
        x,y=panel.project(*s['xy'])
        marks[name]=(x,y)
        status='estimated' if s.get('estimated_approach') else 'entrance' if s['matched'] else 'none'
        colors={'entrance':('#24404c','#fff9ef'),'estimated':('#a95c25','#fff9ef'),'none':('#fff9ef','#284353')}
        fill,stroke=colors[status]
        title=name+' · '+' / '.join(s['lines'])
        title+= {'entrance':'','estimated':' · 站前接驳估算','none':' · 未接入步行路网'}[status]
        root.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{1.25 if panel==overview else 2.45}" fill="{fill}" stroke="{stroke}" stroke-width=".65" data-panel="{panel.name}" data-station="{escape(name)}" data-approach="{status}"><title>{escape(title)}</title></circle>')
    blocked=measures(panel,50 if panel==overview else 10 if panel==southwest else 15)
    if panel!=overview:
        blocked.extend(box(x-3,y-3,x+3,y+3) for x,y in marks.values())
        for name in sorted(marks,key=lambda name:stations[name]['xy']):
            if name in selected_labels or not stations[name]['matched']:
                add_label(panel,stations[name]['xy'],condensed.get(name,name),12,blocked,station=True)
    visible=[(name,g.intersection(panel.box)) for name,(_,g) in districts.items() if g.intersects(panel.box)]
    for name,g in sorted(visible,key=lambda item:-item[1].area):
        if g.area*panel.scale**2<(85 if panel==overview else 420):
            continue
        at=tuple(g.representative_point().coords)[0]
        add_label(panel,at,condensed.get(name,name),10.7 if panel==overview else 17,blocked,
                  weight=700,attrs=f'data-district-label="{escape(name)}"')
    if panel!=overview:
        visible=[(p['name'],g.intersection(panel.box)) for _,p,g in towns if g.intersects(panel.box)]
        for name,g in sorted(visible,key=lambda item:-item[1].area):
            if g.area*panel.scale**2<225:
                break
            add_label(panel,tuple(g.representative_point().coords)[0],name,10.6,blocked,color='#52716e',weight=500)
    root.append('</g>')
    rect(panel.x,panel.y,panel.w,panel.h,'none','rx="5" stroke="#a3b7ba" stroke-width="1" pointer-events="none"')

text(585,1008,'图例',18,ink,700)
for x,label,color,dash in [(585,'步行 ≤ 1 公里的地表范围',salmon,None),(970,'步行 ≤ 1 公里的路段',red,None),
                           (1360,'市界与区县界',teal,None)]:
    if x==585:
        rect(x,1026,22,13,color,'rx="2"')
    else:
        line(x,1033,x+22,1033,color,1.65)
    text(x+32,1039,label,15)
line(585,1060,607,1060,town_color,1.2,'stroke-dasharray="3 2.5"')
text(617,1066,'镇街边界（悬停看名称）',15)
for x,color,label in [(970,'#24404c','已标注出入口'),(1200,'#a95c25','站前接驳估算'),(1434,'#fff9ef','未接入路网')]:
    root.append(f'<circle cx="{x+9}" cy="1060" r="4" fill="{color}" stroke="#526970" stroke-width=".8"/>')
    text(x+29,1066,label,15)
line(585,1086,1796,1086,'#cbd7d6')
text(585,1111,f'虚线标出 {len(towns):,} 个镇街的全部或部分边界。部分边界由公开社区村界汇总补绘。',15,muted)
text(585,1136,'地表范围按 8 米网格估算。线网包括单轨、江跳线和璧铜线。',15,muted)
estimated=sum(bool(s.get('estimated_approach')) for s in stations.values())
missing=sum(not s['matched'] for s in stations.values())
text(585,1161,f'{estimated} 座站使用站前接驳估算，{missing} 座站以空心点标出路网接驳缺口。',15,muted)
links=[
    ('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL'),
    ('https://amap-pc-ssr.amap.com/ssr/subway/chongqing-5000','高德地图 · 运营线网'),
    ('https://mzj.cq.gov.cn/zwgk_218/zfxxgkml/tzgg/202601/t20260119_15332641.html','重庆市民政局 · 行政区划'),
    ('https://github.com/thedavidweng/china-village-boundaries/releases/tag/v2026.06','重庆社区村界补充数据'),
]
line(44,1176,1796,1176,'#cbd7d6')
for i,(url,label) in enumerate(links):
    root.append(f'<a href="{escape(url)}" xlink:href="{escape(url)}">')
    text(44+430*i,1204,label,14,teal)
    root.append('</a>')
root.append('</svg>')
svg='\n'.join(root)
(folder/'chongqing-walk.svg').write_text(svg,encoding='utf-8',newline='\n')
print('SVG',round(len(svg.encode('utf-8'))/1e6,2),'MB',flush=True)

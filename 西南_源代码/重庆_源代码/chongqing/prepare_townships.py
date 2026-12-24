"""Dissolve public community boundaries using the civil affairs township roster."""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import pyarrow.parquet as parquet
import shapely

from common import folder, gazetteer, projection, read_model
from coverage import pieces

VILLAGE_SHA256='3ad4154b6e863cb2939545257667275869af5831d2e3bd4c8b12fc4e2fa72730'

COUNTY_ALIASES={
    '开县':'开州区','梁平县':'梁平区','武隆县':'武隆区','潼南县':'潼南区','荣昌县':'荣昌区',
    '石柱县':'石柱土家族自治县','秀山县':'秀山土家族苗族自治县','酉阳县':'酉阳土家族苗族自治县',
    '彭水县':'彭水苗族土家族自治县','万盛经开区':'綦江区',
}
REORGANIZED={'两江新区','江北区','渝北区','北碚区'}
NEW_DISTRICTS={'两江新区','北碚区'}
TOWN_ALIASES={
    '东泉街道':'东温泉镇','票草镇':'蔈草镇','建坪乡':'建平乡',
    '清水土家族自治乡':'清水土家族乡','磨子土家族自治乡':'磨子土家族乡',
    '太和乡':'太和土家族乡','红椿乡':'红椿土家族乡','邓家乡':'邓家土家族乡',
    '后坪乡':'后坪苗族土家族乡','文复乡':'文复苗族土家族乡',
    '浩口乡':'浩口苗族仡佬族乡','石桥乡':'石桥苗族土家族乡',
}
KUIZHOU_COMMUNITIES={'清水社区','魏家社区','冒峰社区','帽峰社区','胡家社区','大槽社区','大槽村','口前村','真武村'}


def stem(name):
    return re.sub(r'街道办事处$|街道办$|街道$|民族乡$|镇$|乡$', '', name.strip())


def polygon(geometry,minimum=500):
    return shapely.union_all([p for p in pieces(shapely.make_valid(geometry),'Polygon') if p.area>minimum])


def group_communities(register, source):
    fields=['QXMC','XZJMC','XZJDM','SQCMC','geometry']
    table=parquet.read_table(source,columns=fields)
    names=defaultdict(list)
    for code,(county,name) in register.items():
        names[stem(name)].append((code,county,name))
    groups=defaultdict(list)
    unmatched=set()
    for row in table.to_pylist():
        raw_county,raw_name,old_code=(row[k] or '' for k in fields[:3])
        county=COUNTY_ALIASES.get(raw_county,raw_county)
        old=register.get(old_code)
        if old and raw_name==old[1] and old[0]!=county and county not in REORGANIZED:
            county=old[0]
        name=TOWN_ALIASES.get(raw_name,raw_name)
        candidates=names.get(stem(name),[])
        if county=='奉节县' and raw_name=='永安街道' and row['SQCMC'] in KUIZHOU_COMMUNITIES:
            code='500236004'
        elif old and old[0]==county and stem(old[1])==stem(raw_name):
            code=old_code
        else:
            possible=NEW_DISTRICTS if county in REORGANIZED else {county}
            matched=[c for c,d,_ in candidates if d in possible]
            if len(matched)!=1:
                unmatched.add((raw_county,raw_name,old_code))
                continue
            code,=matched
        if row['geometry']:
            groups[code].append(row['geometry'])
    print('Unmatched historical community groups:',len(unmatched),sorted(unmatched))
    print('Registered names missing from village data:',[(c,register[c]) for c in sorted(register.keys()-groups.keys())])
    model={}
    for c,shapes in sorted(groups.items()):
        geoms=shapely.from_wkb(shapes)
        geoms=shapely.transform(geoms,projection.transform,interleaved=False)
        g=polygon(shapely.union_all(shapely.make_valid(geoms)))
        if not g.is_empty:
            model[c]=g
    return model


def choose_towns(register,villages,osm,boundaries):
    by_name=defaultdict(list)
    for code,(_,name) in register.items():
        by_name[stem(name)].append(code)
    mapped={}
    for osm_id,name,code,g in osm:
        candidates=[c for c in by_name[stem(name)] if c in villages and villages[c].intersects(g)]
        if code in register and stem(register[code][1])==stem(name):
            expected=villages.get(code)
            if expected is None or expected.intersection(g).area/g.area>.5:
                candidates=[code]
        if not candidates:
            candidates=[c for c in by_name[stem(name)] if c not in villages and
                        boundaries[register[c][0]][1].intersection(g).area/g.area>.8]
        if len(candidates)!=1:
            continue
        c,=candidates
        expected=villages.get(c)
        if expected is not None:
            overlap=expected.intersection(g).area/expected.union(g).area
            if overlap<.60:
                continue
        # OSM relation 14077182 combines Longsha with a separately registered town.
        if osm_id==14077182:
            continue
        if c not in mapped or g.area>mapped[c][1].area:
            mapped[c]=(osm_id,g)
    print('OSM township matches:',len(mapped))
    print('OSM matches filling a missing town:',[(c,register[c]) for c in sorted(mapped.keys()-villages.keys())])
    return mapped


def geojson(geometry,tolerance):
    g=poly_geo(geometry.simplify(tolerance,preserve_topology=True))
    return json.loads(shapely.to_geojson(shapely.set_precision(g,.0000001)))


def poly_geo(geometry):
    return shapely.transform(geometry,lambda x,y:projection.transform(x,y,direction='INVERSE'),interleaved=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('villages',type=Path)
    args=parser.parse_args()
    with args.villages.open('rb') as file:
        actual=hashlib.file_digest(file,'sha256').hexdigest()
    if actual!=VILLAGE_SHA256:
        parser.error(f'社区村界归档校验失败，期望 {VILLAGE_SHA256}，实际 {actual}')
    _,boundaries,_,_,_,_,municipal,base=read_model()
    city=municipal[1]
    register=gazetteer()['townships']
    villages=group_communities(register,args.villages)
    mapped=choose_towns(register,villages,base['townships'],boundaries)
    print('Administrative names:',[(n,i,round(g.area/1e6,2)) for n,(i,g) in boundaries.items()])
    print('Township area before clipping',round(shapely.union_all(list(villages.values())).intersection(city).area/city.area*100,3))
    by_district=defaultdict(list)
    for code,(district,name) in register.items():
        if code in mapped or code in villages:
            by_district[district].append((code,name))
    features=[]
    for district,group in sorted(by_district.items()):
        limit=boundaries[district][1].intersection(city)
        priority=[(c,n,'OSM',mapped[c][1]) for c,n in group if c in mapped]
        priority.extend((c,n,'社区村界汇总',villages[c]) for c,n in group if c not in mapped)
        accepted=[]
        for code,name,source,geom in priority:
            g=geom.intersection(limit)
            overlap=[p for p in accepted if p.intersects(g) and p.intersection(g).area>25]
            if overlap:
                g=g.difference(shapely.union_all(overlap))
            g=polygon(g,1000)
            if g.is_empty:
                continue
            accepted.append(g)
            props={'name':name,'district':district,'source':source}
            if code in mapped:
                props['osm_relation']=mapped[code][0]
            features.append({'type':'Feature','id':int(code),'properties':props,'geometry':geojson(g,16)})
    collection={'type':'FeatureCollection','features':sorted(features,key=lambda f:f['id'])}
    file=folder/'township-supplement.geojson'
    staged=file.with_suffix('.tmp')
    if {str(f['id']) for f in features}!=register.keys():
        raise ValueError('生成的镇街底图与行政区划名录不一致')
    staged.write_text('{"type":"FeatureCollection","features":[\n'+
                      ',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':')) for f in collection['features'])+'\n]}\n',
                      encoding='utf-8',newline='\n')
    staged.replace(file)
    print('Exported',len(features),'townships;', file.stat().st_size,'bytes')
    print('Missing geometry',[(code,register[code]) for code in sorted(register.keys()-{str(f['id']) for f in features})])


if __name__=='__main__':
    main()

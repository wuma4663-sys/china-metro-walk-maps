"""Build a dated township layer using the gazetteer and OSM relations."""

import json
import re
from collections import defaultdict

from common import folder, gazetteer, projection, read_model
from coverage import pieces
import shapely


ALIASES={'柏杨河乡':'柏杨河哈萨克族乡','和田街街道':'和田街道'}
HISTORICAL={'八家户片区':'天津路街道','机场街道':'天山机场街道'}


def normalized(name):
    return re.sub(r'办事处$|街道$', '',ALIASES.get(name,name).strip())


def main():
    _,districts,_,_,_,_,(_,city),base=read_model()
    register=gazetteer()['townships']
    candidates=defaultdict(list)
    for oid,name,_,g in base['townships']:
        source='历史边界参考' if name in HISTORICAL else 'OSM'
        candidates[normalized(HISTORICAL.get(name,name))].append((oid,source,g))
    rows=[]
    for code,(district,name) in sorted(register.items()):
        limit=districts[district][1]
        matched=[(oid,source,g) for oid,source,g in candidates[normalized(name)]
                 if g.intersection(limit).area/g.area>.53]
        if matched:
            oid,source,g=max(matched,key=lambda item:(item[1]=='OSM',item[2].intersection(limit).area))
            rows.append((source!='OSM',code,district,name,oid,source,g))

    claimed=defaultdict(list)
    features=[]
    for _,code,district,name,oid,source,geometry in sorted(rows):
        g=geometry.intersection(districts[district][1]).intersection(city)
        overlap=[old for old in claimed[district] if g.intersects(old) and g.intersection(old).area>20]
        if overlap:
            g=g.difference(shapely.union_all(overlap))
        g=shapely.union_all([p for p in pieces(shapely.make_valid(g),'Polygon') if p.area>1000])
        if g.area<15000:
            continue
        claimed[district].append(g)
        geographic=shapely.transform(g.simplify(9,preserve_topology=True),
            lambda x,y:projection.transform(x,y,direction='INVERSE'),interleaved=False)
        coords=json.loads(shapely.to_geojson(shapely.set_precision(geographic,.0000001)))
        props={'name':name,'district':district,'source':source,'osm_relation':oid}
        features.append({'type':'Feature','properties':props,'id':int(code),'geometry':coords})

    features.sort(key=lambda f:f['id'])
    print('Township geometries',len(features))
    print('Missing', [register[c] for c in sorted(register.keys()-{str(f['id']) for f in features})])
    target=folder/'township-supplement.geojson'
    target.write_text('{"type":"FeatureCollection","features":[\n'+
        ',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':')) for f in features)+'\n]}\n',
        encoding='utf-8',newline='\n')


if __name__=='__main__':
    main()

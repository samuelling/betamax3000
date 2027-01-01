import duckdb, pyproj, json, math
from shapely import wkb
from shapely.ops import transform
T=pyproj.Transformer.from_crs('EPSG:4326','+proj=tmerc +lat_0=42 +lon_0=-70.65 +k=1 +x_0=0 +y_0=0 +ellps=WGS84',always_xy=True)
c=duckdb.connect(); L=[]
E0,S0=35807,28545
for t in ('water','land','land_use','infrastructure'):
    f=f'/home/claude/geo/pq/ne_{t}.parquet'
    for s,k,n,g in c.execute(f"select subtype,class,name,geometry from '{f}' where name is not null and name<>''").fetchall():
        try: q=transform(T.transform, wkb.loads(bytes(g)))
        except Exception as e: continue
        p=q.representative_point() if q.geom_type!='Point' else q; e,s_=p.x-E0,-p.y-S0
        if max(abs(e),abs(s_))>13600: continue
        b=q.bounds; L.append((t,s,k,n,round(e),round(s_),round(max(b[2]-b[0],b[3]-b[1]))))
import collections
print(len(L)); C=collections.Counter((a,b,c_) for a,b,c_,*_ in L); print(C.most_common(60))
json.dump(L,open('/tmp/betamax/names_raw.json','w'))

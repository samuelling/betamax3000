import json,math,collections
L=json.load(open('/tmp/betamax/names_raw.json')); K={'beach':1,'bay':1,'cape':1,'island':1,'river':1,'pond':1,'lake':1,'reservoir':1,'golf_course':1,'peak':1,'observation':1,'marina':1,'harbour':1,'ferry_terminal':1,'airport':1,'wetland':1}
best={}
for t,s,k,n,e,z,sz in L:
    if k not in K: continue
    if k in('pond','lake','reservoir') and sz<260: continue
    if k=='island' and sz<220: continue
    if k=='river' and sz<700: continue
    if k=='beach' and sz<60: continue
    if len(n)>26 or '(' in n or n.isupper(): continue
    r=min(900,max(170,sz*.5+(90 if k=='beach' else 0))); r={'cape':260,'bay':min(900,max(300,sz*.45)),'peak':200,'observation':160,'marina':200,'ferry_terminal':220,'river':260}.get(k,r)
    q=best.get(n)
    if q is None or sz>q[4]: best[n]=[n,e,z,round(r),sz,k]
B=sorted(best.values(),key=lambda q:math.hypot(q[1],q[2])); print(len(B))
for q in B: print(q[0],q[1],q[2],q[3],q[5],end=' | ')
json.dump(B,open('/tmp/betamax/names_b.json','w'))
import json
B=json.load(open('/tmp/betamax/names_b.json')); E0,S0=35807,28545
SKIP={'Dunes Landing Beach','Bayview Beach','Mayflower Beach','Dennis Fire Tower','Marsh','craigs bogs #4','craigs bog #3','craigs bog #2','craigs bogs','Seymoor pond beach',"Old Man Jenkin's Pond",'Halls Island Marshes','Grass Pond Bog','Sunset Hill','Lewis Island','Mill Pond Marshes','East Bells Neck Road Pond','Hy-Line','Cat Swamp Pond','Robbins Hill Beach','Slough Point','Keyes Beach'}
REN={'Grays Beach':"Gray's Beach",'Steamship Authority':'Hyannis Docks','Dennis Pines Golf Course':'Dennis Pines Golf Course','Aunt Bettys Pond':"Aunt Betty's Pond",'Kelleys Bay':"Kelley's Bay",'Cummaquid Golf Club':'Cummaquid Golf Club'}
O=[[REN.get(n,n),e+E0,s+S0,r] for n,e,s,r,sz,k in B if n not in SKIP]
for n,e,s,r in [('Chapin Beach',-760,640,300),('Sandy Neck',-8400,1700,800),('Barnstable Harbor',-7300,2850,600),('Cape Cod Bay',0,-5600,2600),('Cape Cod Bay',-7000,-4000,2600),('Cape Cod Bay',7000,-7000,2600),('Scargo Tower',3150,560,170),('Brewster Flats',9300,-3300,900)]: O.append([n,e+E0,s+S0,r])
json.dump(O,open('/home/claude/betamax3000/public/a/c/ne/names.json','w'),separators=(',',':')); print(len(O))

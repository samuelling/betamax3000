import json,sys,base64,numpy as np,cv2
d=json.load(open(sys.argv[1])); d=d.get('r',d) if isinstance(d,dict) else d
if isinstance(d,str): d=json.loads(d)
L=d['out']; cols=int(sys.argv[3]); w=int(sys.argv[4]); ims=[]
for i,(q,t) in enumerate(zip(L,d['log'])):
    im=cv2.imdecode(np.frombuffer(base64.b64decode(q.split(',')[1]),'u1'),1); h=int(im.shape[0]*w/im.shape[1]); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{i}: '+t[:60],(6,14),0,.4,(0,255,255),1,cv2.LINE_AA); ims.append(im)
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,90]); print('\n'.join(d['log']))

"""Contact sheet: python sheet.py out.jpg cols width file..."""
import sys,cv2,numpy as np,os
out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for f in sys.argv[4:]:
    a=cv2.imread(f,-1)
    if a.shape[2]==4:
        k=a[...,3:]/255.; a=np.uint8(a[...,:3]*k+215*(1-k))
    a=cv2.resize(a,(w,round(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    cv2.rectangle(a,(0,0),(130,20),(255,255,255),-1)
    cv2.putText(a,os.path.basename(f)[:-4],(3,15),0,.45,(0,0,200),1,cv2.LINE_AA); T.append(a)
while len(T)%c: T.append(np.full_like(T[0],255))
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))

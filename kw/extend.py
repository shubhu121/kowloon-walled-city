import cv2 as cv
import numpy as np
import onnxruntime as ort
from pathlib import Path
import os

os.chdir(Path(__file__).parent)
cv.setNumThreads(6)
new=cv.imread('plates/wider.jpg')
im=cv.imread('plates/12.jpg')
h,w=im.shape[:2]
new=cv.resize(new,(w,h))
scale=w/2000
def uv(a):
    return np.round(np.array(a).reshape(-1,2)*scale).astype('i')
patch=np.zeros((h,w),np.uint8)
cv.fillPoly(patch,[uv([1011,642,1145,642,1142,802,1011,810])],255)
a=cv.GaussianBlur(patch,(0,0),9).astype('f')[:,:,None]/255
clean=cv.imread('plates/set12.jpg')
new=np.uint8(new*(1-a)+a*clean)
cv.imwrite('plates/yard.jpg',new,[cv.IMWRITE_JPEG_QUALITY,98])
door=np.zeros((h,w),np.uint8)
cv.fillPoly(door,[uv([0,0,2000,0,2000,1125,1510,1125,1382,998,1371,184,629,184,615,932,523,1040,465,1125,0,1125])],255)
door=cv.GaussianBlur(door,(0,0),1.7)
small=cv.resize(np.dstack([im,door]),(3584,2016),interpolation=cv.INTER_AREA)
small[small[:,:,3]==0,:3]=0
cv.imwrite('plates/threshold.png',small)
model=ort.InferenceSession('depth/lama.onnx')
im=cv.imread('plates/set11.jpg')
for tag,polygon in [('noodles',[476,250,724,255,724,395,473,389]),('dentist',[1244,401,1400,403,1401,500,1243,503])]:
    alpha=np.zeros((h,w),np.uint8)
    cv.fillPoly(alpha,[uv(polygon)],255)
    x,y,b,t=cv.boundingRect(alpha)
    roi=np.s_[y-6:y+t+6,x-6:x+b+6]
    cv.imwrite(f'plates/{tag}.png',np.dstack([im[roi],cv.GaussianBlur(alpha[roi],(5,5),1.15)]))
    np.save(f'depth/{tag}.npy',[x-6,y-6,x+b+6,y+t+6,w,h])
    k=b//2
    area=np.s_[y-k:y+t+k,x-k:x+b+k]
    o=im[area]
    a=cv.dilate(alpha[area],np.ones((21,21),np.uint8))
    mk=cv.resize(a,(512,512))
    thumb=cv.resize(o,(512,512),interpolation=cv.INTER_AREA)
    inp=np.float32(thumb[:,:,::-1].transpose(2,0,1)[None])/255.
    fill=model.run(None,{'image':inp,'mask':np.float32(mk[None,None]>0)})[0][0]
    fill=np.uint8(np.clip(fill.transpose(1,2,0)[:,:,::-1],0,255))
    fill=cv.resize(fill,(o.shape[1],o.shape[0]),interpolation=cv.INTER_CUBIC)
    a=cv.GaussianBlur(a,(15,15),4)[:,:,None].astype('f')/255
    im[area]=np.uint8(fill*a+(1-a)*o)
cv.imwrite('plates/grocer.jpg',im,[cv.IMWRITE_JPEG_QUALITY,98])

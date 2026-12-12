from pathlib import Path
import os,sys,cv2 as cv,numpy as np,time,json,subprocess as sp
from collections import Counter
root=Path(__file__).resolve().parent
os.chdir(root)
cv.setNumThreads(1)
stage=sys.argv[1]
fps=24
if stage=='walk' and '--encode' in sys.argv:
    path=Path('dailies/motion')
    names=[path/f'{f:04d}.jpg' for f in range(1,1441)]
    assert all(p.exists() for p in names)
    vid='dailies/technical.mp4'
    sp.run(['ffmpeg','-v','error','-y','-threads','3','-framerate','24','-i',str(path/'%04d.jpg'),'-vcodec','libx264','-pix_fmt','yuv420p','-crf','13','-preset','medium','-threads','3','-movflags','+faststart',vid],check=True)
elif stage=='walk':
    vid='delivery/kowloon-south-walk-preview.mp4'
else:
    vid='../kw/output/kowloon-walled-city-4k.mp4'
v=cv.VideoCapture(vid,cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,5])
assert v.get(cv.CAP_PROP_FPS)==fps
out=Path('audit')/stage
out.mkdir(exist_ok=True)
frames=[]
start=time.monotonic()
for i in range(1440):
    ok,x=v.read()
    assert ok,i
    sm=cv.resize(x,(448,252),interpolation=cv.INTER_AREA)
    wait=start+i/24-time.monotonic()
    if wait>0:time.sleep(wait)
    gray=cv.cvtColor(sm,cv.COLOR_BGR2GRAY)
    frameTime=time.monotonic()-start
    if i==0:
        prev=gray
    if i%120==0:
        print('start',i,'wall',round(frameTime,3),flush=True)
    if i%12==0:
        cv.imwrite(str(out/f'sample-{i:04}.jpg'),sm,[cv.IMWRITE_JPEG_QUALITY,94])
    delta=cv.absdiff(gray,prev).mean()
    flow=cv.calcOpticalFlowFarneback(prev,gray,None,.5,3,17,3,5,1.1,0)
    px,py=np.median(flow[::3,::3],axis=(0,1))
    mag=cv.magnitude(*cv.split(flow))
    x2,y2=np.meshgrid(np.arange(448,dtype='f'),np.arange(252,dtype='f'))
    px2=x2+flow[:,:,0];py2=y2+flow[:,:,1]
    res=cv.absdiff(prev,cv.remap(gray,px2,py2,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE))
    region=(px2>2)&(py2>2)&(px2<445)&(py2<249)
    frames.append([i,i/24,frameTime,gray.mean(),np.std(gray),delta,px,py,np.median(mag),np.percentile(mag,90),np.mean(res[region])])
    prev=gray
assert not v.read()[0]
elapsed=time.monotonic()-start
v.release()
arr=np.array(frames)
np.savetxt(out/'temporal.csv',arr,delimiter=',',fmt='%.5f',header='frame0,time,wall,mean_gray,contrast,abs_change,flow_x,flow_y,median_flow,p90_flow,warp_error',comments='')
print('elapsed',elapsed,'max clock delay',np.max(arr[:,2]-arr[:,1]),'hitch frames',np.sum((arr[:,2]-arr[:,1])>1/24),'duplicates',np.count_nonzero(arr[1:,5]==0))
print('strongest transitions',np.argsort(-arr[:,5])[:12])
for i in range(12):
    a=arr[i*120:i*120+120]
    print(i+1,'gray',np.round(np.percentile(a[:,3],[0,50,100]),1),'mean flow, p90, max delta, resid',np.round([a[:,8].mean(),np.percentile(a[:,8],90),np.max(a[:,5]),np.mean(a[:,10])],3))
    imgs=[cv.imread(str(out/f'sample-{i*120+12*j:04}.jpg')) for j in range(10)]
    cv.imwrite(str(out/f'interval-{i+1:02d}.jpg'),np.vstack([np.hstack(imgs[j:j+2]) for j in range(0,10,2)]),[cv.IMWRITE_JPEG_QUALITY,94])

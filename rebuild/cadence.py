from pathlib import Path
import numpy as np
import cv2 as cv
import os,time,sys
os.chdir(Path(__file__).parent)
cv.setNumThreads(1)
stage=sys.argv[1]
out=Path('audit')/stage
out.mkdir(exist_ok=True)
vid='delivery/kowloon-south-walk-preview.mp4' if stage=='walk' else '../kw/output/kowloon-walled-city-4k.mp4'
v=cv.VideoCapture(vid,cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,5])
assert v.get(cv.CAP_PROP_FPS)==24
frames=np.empty((1440,252,448),np.uint8)
for n,a in enumerate(frames):
    ok,x=v.read()
    assert ok
    a[:]=cv.cvtColor(cv.resize(x,(448,252),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
assert not v.read()[0]
v.release()
times=[]
print('Cadence start',vid,flush=True)
begin=time.monotonic()
for n,a in enumerate(frames):
    due=begin+n/24
    dt=due-time.monotonic()
    if dt>0:time.sleep(dt)
    t=time.monotonic()-begin
    prev=frames[max(0,n-1)]
    diff=cv.absdiff(a,prev)
    times.append([n,t,t-n/24,a.mean(),diff.mean(),np.max(diff)])
time.sleep(max(0,begin+60-time.monotonic()))
print('Elapsed',time.monotonic()-begin)
data=np.array(times)
print('All frames',len(data),'behind by more than one frame',sum(data[:,2]>(1/24)),'worst lateness s',max(data[:,2]),'identical pairs',sum(data[1:,5]==0))
np.savetxt(out/'cadence.csv',data,delimiter=',',fmt='%.6f',header='frame0,replay_s,drift_s,luma,abs_change,largest_pixel_step',comments='')

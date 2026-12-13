import json,time,subprocess as sp,os,sys
from pathlib import Path
import cv2 as cv,numpy as np
cv.setNumThreads(2)
os.chdir(Path(__file__).resolve().parent)
fn='../delivery/kowloon-south-walk-4k.mp4'
if '--motion' in sys.argv:
    os.chdir('motion')
    fn='../../delivery/kowloon-motion-walk-4k.mp4'
joinpoints=[x['first']-1 for x in json.load(open('parts.json'))][1:]
args=['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','json',fn]
times=np.sort(np.array([float(v['pts_time']) for v in json.loads(sp.check_output(args))['packets']]))
assert len(times)==1440 and np.allclose(times,np.arange(1440)/24,rtol=0,atol=1e-6)
print('1440 equally spaced presentation timestamps',flush=True)
proc=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','10','-i',fn,'-an','-filter_threads','3','-vf','scale=672:378:flags=area,format=bgr24','-vsync','0','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
frames=np.empty((1440,378,672,3),np.uint8)
for f in frames:
    assert proc.stdout.readinto(f)==f.nbytes
assert not proc.stdout.read(1) and proc.wait()==0
print('decoded all video frames',flush=True)
clock=time.monotonic()
diff=[]
previous=None
for i,f in enumerate(frames):
    wait=clock+i/24-time.monotonic()
    if wait>0:time.sleep(wait)
    now=time.monotonic()-clock
    g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
    d=cv.absdiff(g,previous) if previous is not None else g*0
    diff.append([i+1,i/24,now,now-i/24,g.mean(),g.std(),d.mean(),d.max()])
    previous=g
time.sleep(max(0,clock+60.-time.monotonic()))
print('cadence duration',time.monotonic()-clock,flush=True)
q=np.array(diff)
np.savetxt('timing.csv',q,delimiter=',',header='blender_frame,seconds,clock_seconds,delay,mean_luma,contrast,mean_change,peak_change',comments='',fmt='%.6f')
print('late beyond one frame',int((q[:,3]>1/24).sum()),'repeat pairs',int((q[1:,7]==0).sum()),'luma range',q[:,4].min(),q[:,4].max())
print('largest differences',[(i+1,round(q[i,6],2)) for i in np.argsort(-q[:,6])[:12]])
print('join checks',[(j+1,round(q[j,6],2),round(np.median(q[j-4:j+5,6]),2)) for j in joinpoints])
assert not (q[1:,7]==0).any()
assert np.min(q[:,5])>4.
for start in [0,480,960]:
    panel=np.vstack([np.hstack([cv.resize(frames[start+i*120+10+j*28],(400,225),interpolation=cv.INTER_AREA) for j in range(4)]) for i in range(4)])
    cv.imwrite(f'timeline-{start}.jpg',panel,[cv.IMWRITE_JPEG_QUALITY,92])
for k in range(0,len(joinpoints),7):
    panel=np.vstack([np.hstack([cv.resize(frames[j+h],(352,198),interpolation=cv.INTER_AREA) for h in [-2,-1,0,1]]) for j in joinpoints[k:k+7]])
    cv.imwrite(f'joins-{k}.jpg',panel,[cv.IMWRITE_JPEG_QUALITY,92])

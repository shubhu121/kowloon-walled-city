import cv2 as cv,numpy as np
from pathlib import Path
import os,csv
os.chdir(Path(__file__).parent)
cv.setNumThreads(1)
ref=cv.VideoCapture('archive/ho1991.mp4',cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
framerate=ref.get(cv.CAP_PROP_FPS)
samples=[(8,15,'packing room'),(37,41,'folding gate'),(69,77,'workbench'),(95,100,'parts'),(138,147,'low light'),(163,168,'processing'),(211,216,'shop threshold'),(253,258,'passage'),(310,316,'tube light'),(338,344,'lane'),(349,354,'children'),(378,386,'pipes')]
with open('audit/archive.csv','w') as output:
    writer=csv.writer(output)
    writer.writerow(['view','start_s','end_s','luma_p10','luma_p50','luma_p90','dark_pct','bright_pct','red_green','blue_green','median_frame_motion_pct_s','p90_frame_motion_pct_s'])
    for a,b,tag in samples:
        ref.set(cv.CAP_PROP_POS_FRAMES,int(a*framerate))
        values=[];flow=[];rgb=[];last=None
        for i in range(round((b-a)*framerate)):
            ok,img=ref.read()
            if not ok:break
            img=cv.resize(img[200:742,484:1436],(320,182),interpolation=cv.INTER_AREA)
            gray=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
            rgb.append(img.mean(axis=(0,1)))
            values.append(gray.ravel()[::13])
            if i%4:continue
            if last is not None:
                mv=cv.calcOpticalFlowFarneback(last,gray,None,.5,3,18,3,5,1.1,0)
                flow.append(float(np.median(np.linalg.norm(mv,axis=2))*framerate*25/320))
            last=gray
        samples1=np.concatenate(values)
        B,G,R=np.mean(rgb,axis=0)
        row=[tag,a,b,*np.percentile(samples1,[10,50,90]),round(float((samples1<30).mean()*100),2),round(float((samples1>230).mean()*100),2),round(R/G,3),round(B/G,3),*np.percentile(flow,[50,90]).round(2)]
        print(row,flush=True)
        writer.writerow(row)

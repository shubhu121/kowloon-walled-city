from pathlib import Path
import os
import subprocess as sp
import sys

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

here=Path(__file__).resolve().parent
project=here.parents[1]
sys.path.insert(0,str(project/'rebuild'))
from walk import cadence

rate=48000
N=60*rate
rng=np.random.default_rng(365)
output=np.zeros((N,2),dtype=np.float64)

def filt(x,low,high):
    return signal.sosfilt(signal.butter(2,[low,high],btype='bandpass',fs=rate,output='sos'),x,axis=0)

def put(x,t,db,fade,end,pan=0,wet=0):
    start=round(t*rate)
    x=x[:N-start].copy()
    t0=np.arange(len(x))/rate
    env=np.sin(np.pi/2*np.clip(np.minimum(t0/fade,(len(x)/rate-t0)/end),0,1))**2
    if x.ndim==1:x=np.stack((x,x),axis=1)
    x*=10**(db/20)/(1e-12+np.mean(x**2)**.5)
    x*=env[:,None]*np.sqrt([1-pan,1+pan])
    output[start:start+len(x)]+=x
    if not wet:return
    for j,ms in enumerate([.0213,.0383,.0617,.0952,.1415,.1692,.2424,.2913,.369]):
        i=start+int(rate*ms)
        if i>=N:continue
        z=x[:N-i]
        if j%2:z=z[:,::-1]
        output[i:i+len(z)]+=z*wet*.305*np.exp(-ms*8.8)

def raw(code,at,d):
    src=next((project/'kw/audio').glob(f'{code}_*.mp3'))
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-ss',str(at),'-i',str(src),'-t',str(d),'-ac','2','-ar',str(rate),'-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),dtype='f').reshape(-1,2)

def take(code,t,stop,at,db,fade,end,band,pan=0,wet=0):
    put(filt(raw(code,at,stop-t),*band),t,db,fade,end,pan,wet)

def clock(duration):return np.arange(round(duration*rate))/rate
def hiss(d,a,b):return filt(rng.standard_normal(round(d*rate)),a,b)

take(360778,0,13.5,10,-30.5,.25,8,(51,2700),-.18)
take(501179,0,7.8,27.2,-36.6,.28,4.5,(567,9190),.37)
take(648468,0,10.2,10.7,-31.7,.72,5.1,(44,3200),-.29)
take(563718,1,17.1,12.1,-39,4.8,6,(155,1100),.29,.61)
take(135150,4.65,17.4,23,-37.8,4,3.6,(158,4920),.56,.67)
take(620682,7.3,27,2,-36.9,4.3,5.8,(161,1860),-.12,.78)
take(19316,9.41,15.78,4,-34.7,1.63,2.19,(159,3950),-.47,.64)
take(360778,7.8,33,60,-36.9,4.7,3.3,(38,540),-.23,.54)
take(91392,17.31,26.6,4.64,-37.6,2.8,2.6,(183,1610),.25,.84)
take(135150,18.78,34.3,52.6,-36.5,5.48,5,(153,4420),-.39,.84)
take(563718,24.3,52.82,14,-32.4,7,5.55,(100,4900),.23,.66)
take(620682,26.83,50.03,31,-30.1,9.24,3.73,(142,6220),-.23,.49)
take(19316,29.14,42.78,21,-35.3,5.97,3.2,(127,3690),-.45,.64)
take(91392,37.9,49.2,2.3,-29.62,3.79,2.13,(165,7090),.32,.38)
take(585516,39.76,44.28,.013,-34.45,1.21,.96,(498,7138),.27,.46)
take(19316,42.05,50.55,10,-32.8,1.8,2.31,(151,6400),-.17,.41)
take(135150,46,56.34,3,-37.2,4,3.91,(246,6020),-.48,.92)
take(620682,47.5,60,65,-36,2.6,1.0,(100,2321),.14,.54)
take(501179,51.7,60,34,-33.3,3.5,1.3,(433,9100),.39)
take(360778,49.5,60,43.6,-30.8,4.9,1.6,(52,2563),-.27)

for t,stop,f,level,p in [(4.01,15.62,100,-47,.28),(12.84,26.39,99.5,-47.5,-.11),(23.86,38.8,100,-46,.22),(37.85,48.31,100.6,-46,.13),(49.89,56.87,100.2,-47,-.31)]:
    x=clock(stop-t)
    y=(1+.10*np.sin(x*4))*(.88*np.sin(2*np.pi*f*x)+.13*np.sin(4*np.pi*f*x+.15)+.07*np.cos(6*np.pi*f*x))
    put(y,t,level,1.95,2.16,p,.38)

footage=filt(raw(334457,0,33).mean(axis=1),94,2400)
power=np.sqrt(np.mean(footage[:len(footage)//480*480].reshape(-1,480)**2,axis=1))
peaks=signal.find_peaks(power,distance=34,height=np.percentile(power,89))[0]
hits=[footage[(i-4)*480:(i+19)*480] for i in peaks if 4<i<len(power)-20]
ts=np.linspace(0,60,60001)
feet=np.interp(np.arange(.49,111,1),cadence(ts),ts)
for j,t in enumerate(feet):
    stair=5.32<t<12.25 or 14.21<t<21.19 or 23.53<t<30.91
    enclosed=4.32<t<55.55
    level=-40.4+rng.uniform(-2.25,1.2)+(1.81 if stair else 0)
    pan=(-1)**j*.085
    x=clock(.226)
    thump=hiss(.226,rng.uniform(58,89),rng.uniform(154,225))*(np.exp(-x*25)+.32*np.exp(-np.abs(x-.059)*48))
    put(thump,t,level,.004,.055,pan,.85 if enclosed else .13)
    y=hits[rng.integers(len(hits))]
    put(y,t+.006,level-.95,.019,.105,pan,.75 if enclosed else .18)

for t,f,db,p in [(1.24,1805,-48,-.51),(4.37,870,-46,.38),(11.81,1150,-45,-.42),(12.22,733,-45,-.54),(17.37,1175,-48,.45),(20.64,1246,-45,.15),(21.44,1823,-46,.35),(31.41,1187,-46,.25),(34.75,926,-44,-.45),(39.3,1356,-43,.48),(40.91,1690,-40,.39),(41.21,1250,-41,.24),(42.49,900,-42,-.17),(44.92,1532,-43,.2),(48.32,1866,-45,.37),(57.38,1116,-49,-.4)]:
    x=clock(.42)
    ring=sum(amp*np.sin(2*np.pi*x*f*_ratio)*np.exp(-x*decay) for _ratio,amp,decay in [(1,1,16),(1.78,.49,18),(2.2,.28,14),(3.401,.16,27)])
    ring+=hiss(.42,1757,6680)*2.5*np.exp(-x*166)
    put(ring,t,db,.001,.094,p,.67)

for t in [1.04,1.76,34.47,35.26,35.7,36.86,46.69]:
    put(hiss(.41,504,4700),t,-46,.146,.229,-.49,.14)
put(hiss(5.72,2357,7703),32.26,-41,2.06,1.61,-.43,.32)
put(hiss(7.48,596,5700),38.04,-35.7,2.55,2.66,.26,.47)
output=filt(output,36,17800)
output*=np.minimum(1,np.arange(N)[::-1]/(rate*.52))[:,None]
output=.91*np.tanh(output*2.2/.91)
print('seconds',len(output)/rate,'peaks',len(hits),'footfalls',len(feet),'peak',abs(output).max(),'RMS',np.sqrt(np.mean(output**2)))
write(here/'walk.wav',rate,np.rint(output*32767).astype('<i2'))

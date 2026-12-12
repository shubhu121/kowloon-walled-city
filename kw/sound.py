from pathlib import Path
from scipy import signal
import numpy as np
import os,subprocess as sp
os.chdir(Path(__file__).parent)
R=48000
out=np.zeros((60*R,2),np.float64)
rng=np.random.default_rng(1989)

def band(a,low,high):
    return signal.sosfilt(signal.butter(2,[low,high],btype='bandpass',fs=R,output='sos'),a,axis=0)

def mix(a,t,level,attack,release,pan=0,echo=0):
    n=round(R*t)
    a=a[:len(out)-n].copy()
    f=np.arange(len(a))/R
    q=np.clip(np.minimum(f/attack,(len(a)/R-f)/release),0,1)
    w=np.sin(np.pi/2*q)**2
    if a.ndim==1:a=np.column_stack([a,a])
    a=a/np.sqrt(np.mean(a*a)+1e-14)*10**(level/20)
    a*=np.column_stack([np.sqrt(1-pan)*w,np.sqrt(1+pan)*w])
    out[n:n+len(a)]+=a
    if echo:
        for m,(delta,amount) in enumerate([(.032,.26),(.063,.21),(.091,.13),(.148,.08),(.191,.045),(.273,.022)]):
            k=n+round(delta*R)
            buf=a[:len(out)-k]
            if m%2==0:buf=buf[:,::-1]
            out[k:k+len(buf)]+=buf*(echo*amount)

def clip(id,t,stop,at,level,attack,release,lo,hi,pan=0,echo=0):
    src=next(Path('audio').glob(str(id)+'_*.mp3'))
    args=['ffmpeg','-loglevel','error','-ss',str(at),'-i',str(src),'-t',str(stop-t),'-ar',str(R),'-ac','2','-f','f32le','-']
    a=np.frombuffer(sp.check_output(args),dtype='f').reshape(-1,2)
    print(id,len(a)/R,t,stop,flush=True)
    mix(band(a,lo,hi),t,level,attack,release,pan,echo)

clip(360778,0,16.8,7,-32.4,.48,6,59,2810,-.15)
clip(501179,0,11.9,30,-36,.6,3.1,505,8700,.32)
clip(648468,0,14.2,9.65,-26.8,1.7,2.3,43,4800,-.19)
clip(19316,6.9,23.4,19,-38,5,4,150,1530,.35,.67)
clip(135150,11.92,36.89,4,-34,5,5,175,6290,-.27,.68)
clip(334457,17.81,26.3,1.7,-30,.69,.78,85,5760,-.05,1)
clip(620682,17.6,43.7,67,-33,8,5,190,2640,.39,.85)
clip(19316,25.8,38.52,32,-35,1.1,1.8,140,3800,-.39,.62)
clip(334457,31.48,39.92,24.23,-32,.55,2.54,108,5240,.25,.86)
clip(563718,33.48,51.29,2.17,-29,2.6,2.9,129,9340,-.21,.48)
clip(620682,34.5,42.5,35.3,-28,1.4,2.7,68,7130,.14,.46)
clip(19316,35.34,40.62,13.09,-31,.98,.78,80,8570,-.58,.51)
clip(91392,38.97,50.36,2.1,-29,1.6,3.1,162,6800,.32,.7)
clip(585516,40.67,45.2,0,-31.2,.4,.69,486,9430,.26,.52)
clip(334457,45.23,54.76,14.2,-33,.79,1.1,94,4930,-.07,.67)
clip(135150,45.98,55.12,52.07,-36,2.7,1.72,285,6200,-.29,.61)
clip(620682,46.1,60,13,-34.5,2.9,2.25,149,1804,-.18,.42)
clip(501179,49.59,60,6.28,-34,3.78,1.41,411,9160,.39)
clip(360778,51,60,35.48,-31,2.62,2.02,50,3770,.02)

def noise(sec,lo,hi):
    return band(rng.standard_normal(round(R*sec)),lo,hi)
def tone(f,x):
    return np.sin(x*2*np.pi*f)
def clock(sec):
    return np.arange(round(R*sec))/R
def clink(t,f,level,pan):
    x=clock(.7)
    a=sum(tone(f*b,x)*np.exp(-x*r)*k for b,r,k in [(1,11,1),(1.78,16,.66),(2.15,14,.28),(3.39,19,.09)])
    a+=noise(.7,2010,8600)*4*np.exp(-x*191)
    mix(a,t,level,.0008,.1,pan,.72)
for t,f,g,p in [(6.6,1102,-48,-.44),(6.76,1375,-52,-.35),(15.75,1517,-44,.58),(16.05,1380,-40,.59),(26.61,1020,-47,.19),(29.18,1204,-45,.04),(31,1460,-48,.11),(34.55,764,-43,-.58),(35.1,890,-47,-.5),(38.29,760,-40,.19),(38.32,866,-41,.27),(40.93,1260,-44,.58),(41.44,1230,-43,.31),(42.9,815,-40,-.11),(43.1,1682,-42,.18),(43.24,1707,-43,.21),(44.85,1109,-41,-.1),(47.62,1251,-43,-.43),(54.2,966,-46,.42),(56.68,1533,-45,-.35)]:
    clink(t,f,g,p)

x=clock(18)
mix((tone(100,x)+tone(150,x)*.18+tone(249.8,x)*.09)*(1+tone(.3,x)*.06),17.47,-43,1.3,2.65,.19,.44)
mix(noise(18,53,165),12.2,-38,3.73,4,-.1)
mix(noise(6.25,2751,9872),25.63,-40,.83,.73,-.28,.7)
x=clock(5.5)
mix((tone(72,x)+tone(144,x)*.33+noise(5.5,161,693)*1.2)*(.46+.36*tone(2.7,x)**4),30.93,-34,.59,.82,-.4,.75)
x=clock(6.11)
mix(noise(6.11,820,5690)*(1+.18*tone(4.1,x)+.16*tone(2.5,x)),39.67,-33,.69,.94,.3,.58)
for t in (27.52,28.24,29.73,30.84):
    mix(noise(.37,3500,11500),t,-44,.038,.27,.4,.14)
for at in [16.8,17.83,19.7,20.25,23.26,23.42,24.86,28.3,34.73,47.05,51.54]:
    x=clock(.42)
    f=rng.uniform(578,1184)
    drop=tone(f,x+2.71*x*x)*np.exp(-58*x)+noise(.42,1410,5600)*np.exp(-88*x)
    mix(drop,at,rng.uniform(-47,-39),.002,.15,rng.uniform(-.83,.83),1.16)

out=band(out,33,17700)
out*=np.minimum(1,np.arange(len(out))[::-1]/(R*.94))[:,None]
out=.94*np.tanh(out*1.85/.94)
print('peak, rms',np.max(abs(out)),np.sqrt(np.mean(out**2)))
out.astype('f').tofile('audio/mix.f32')

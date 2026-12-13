from pathlib import Path
import os
import subprocess as sp
import numpy as np
from scipy.io import wavfile
from scipy import signal

root=Path(__file__).resolve().parent
os.chdir(root)
audio=root.parents[2]/'kw/audio'
rate,orig=wavfile.read(root.parent/'walk.wav')
assert rate==48000 and orig.shape==(2880000,2)
mix=orig.astype('f')/32768
rng=np.random.default_rng(198912)
def band(x,lo,hi):
    return signal.sosfilt(signal.butter(3,[lo,hi],fs=rate,btype='bandpass',output='sos'),x)

data=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss','5','-i',str(next(audio.glob('334457_*.mp3'))),'-t','18','-ac','1','-ar','48000','-f','f32le','-']),dtype='f')
env=np.sqrt((data.reshape(-1,480)**2).mean(axis=1))
peaks=signal.find_peaks(env,distance=64,height=np.percentile(env,93))[0]
peaks=peaks[(peaks>5)&(peaks<len(env)-30)]
for i,frame in enumerate([1063,1074,1085,1096,1107,1118,1130]):
    j=peaks[i]
    x=band(data[(j-3)*480:(j+23)*480],100,2550)
    t=np.arange(len(x))/rate
    x=x/np.std(x)
    body=band(rng.normal(size=x.size),80,188)
    x+=body/np.std(body)*np.exp(-np.abs(t-.04)*25)*1.33
    x*=np.minimum(1,t/.016)*np.minimum(1,(t[-1]-t)/.107)
    x*=10**([-40,-39,-37,-34,-33,-35,-39][i]/20)
    pan=[.05,.25,.42,.53,.55,.44,.17][i]
    j=round(((frame-1)/24-.031)*rate)
    for lag,level,d in [(0,1,1),(.044,.24,-1),(.081,.133,-1),(.138,.063,1)]:
        n=j+round(rate*lag)
        mix[n:n+len(x)]+=level*x[:,None]*np.sqrt([1-d*pan,1+d*pan])
for at in [.37,1.02,1.73,2.46]:
    x=band(rng.normal(size=27360),500,5400)
    x*=np.hanning(len(x))**1.5
    n=int(at*rate)
    mix[n:n+len(x)]+=x[:,None]*np.array([.023,.012])
print('Peak',abs(mix).max(),'Frames',len(mix))
assert abs(mix).max()<1
wavfile.write('walking-mix.wav',rate,np.rint(mix*32767).astype('<i2'))

import numpy as np
from scipy.interpolate import PchipInterpolator
from math import pi,sin,cos,radians,atan2

FPS=24
FRAMES=1440
elevation=.03
ang=radians(-12)
off=np.array([6-4.58*cos(ang)+39.48*sin(ang),-6-4.58*sin(ang)-39.48*cos(ang),elevation])
R=np.array([[cos(ang),-sin(ang),0],[sin(ang),cos(ang),0],[0,0,1]])
def world(x,y,z):return R@np.array((x,y,z))+off
def local(x,y,z):return (np.array((x,y,z))-off)@R

runs=[(-5.62,-11.24,8.36,0,2.7,5.34,12.25),(-4.76,-6.48,5.66,-pi/2,2.7,14.23,21.16),(0,-5.62,2.96,0,2.96,23.54,30.89)]
marks=[
(0,-5.84,-17.27,8.36,-41,3,0),
(1.2,-5.735,-16.12,8.36,-32,-1,0),
(3.32,-5.6,-13.32,8.36,-3,-10,.35),
(4.52,-5.61,-12.1,8.36,1,-17,.65),
(5.34,-5.62,-11.24,8.31,0,-23,1.05),
(8.8,-5.635,-9.29,7.01,2,-23,1.22),
(12.25,-5.62,-7.34,5.71,-24,-9,1.47),
(13.32,-5.44,-6.57,5.66,-60,-4,1.56),
(14.23,-4.76,-6.48,5.61,-86,-14,1.53),
(17.69,-2.81,-6.48,4.31,-90,-21,1.5),
(21.16,-.86,-6.48,3.01,-85,-6,1.64),
(22.15,-.157,-6.34,2.96,-54,-6,1.65),
(23.54,0,-5.62,2.915,-6,-17,1.72),
(27.26,.014,-3.67,1.47,2,-22,2.04),
(30.89,0,-1.72,.05,2,-13,2.17),
(32.68,-.075,.14,0,-3,-5,2.21),
(34.57,.015,2.1,0,16,-4,2.16),
(36.13,.106,3.24,0,51,-8,1.64),
(37.22,.077,3.99,0,42,-9,1.68),
(39,-.11,5.41,0,1,-5,1.97),
(40.74,-.108,7.01,0,-19,-5,1.76),
(42.19,-.17,7.92,0,-48,-8,1.39),
(43.57,-.136,8.65,0,-31,-7,1.45),
(45.58,.054,10.04,0,10,-9,1.52),
(47.18,.191,11.59,0,34,-10,1.45),
(48.57,.092,12.85,0,4,-7,1.55),
(50.87,-.164,15.12,0,-3,-2,1.57),
(53.31,-.13,17.95,0,1,-3,1.32),
(55.68,-.041,20.86,0,-1,-4,.74),
(57.38,.16,22.86,0,-9,-1,.25),
(59.05,.57,24.76,0,-21,5,-.03),
(60,1.1,25.59,0,-27,10,-.08)]
knots=np.asarray(marks)
guide=PchipInterpolator(knots[:,0],knots[:,1:],axis=0)
cadence=PchipInterpolator([0,4.5,5.34,12.25,14.23,21.16,23.54,30.89,33,39,43.5,49,56,60],[0,9,10.4,26.4,29.4,45.4,48.4,64.4,68,77,83,92,104,111])
def at(t):
    x,y,z,yaw,pitch,e=guide(t)
    stair=0
    for x0,y0,z0,a,h,t0,t1 in runs:
        if t0<=t<=t1:
            u=(t-t0)/(t1-t0)
            q=u+.0055*sin(4*pi*u)
            stair=min(1,10*u,10*(1-u))
            x=x0-3.9*q*sin(a)
            y=y0+3.9*q*cos(a)
            z=z0-.05-(h-.1)*q
    theta=pi*float(cadence(t))
    weight=.69+.31*cos(t*1.14)**2
    sway=(.032*sin(theta)+.0035*sin(2.12*theta))*weight
    yaw+=.45*sin(theta-.9)+.77*cos(1.66*t)+.16*sin(t*6.04)
    roll=.43*sin(theta+.68)+.28*sin(.92*t)-.21*cos(t*2.39)
    pitch+=.22*sin(2*theta+.61)+.65*sin(2.2*t)+.044*sin(t*20.08)
    yaw=radians(yaw)
    x+=sway*cos(yaw)
    y+=sway*sin(yaw)
    z+=1.579+weight*(.012+.006*stair)*cos(2*theta-.27)+.0064*cos(1.3*t)+.0022*sin(3*theta)
    return (x,y,z),(pi/2+radians(pitch),radians(roll),yaw+ang),e
if __name__=='__main__':
    co=np.array([at(i/24)[0] for i in range(FRAMES)])
    np.savetxt('audit/route.csv',co,header='x,y,z',delimiter=',',comments='')
    dx=np.linalg.norm(np.diff(co,axis=0),axis=1)
    print('path metres',dx.sum(),'speed quantiles',np.percentile(dx*24,[0,5,50,95,100]),'start',world(*co[0]),'end',world(*co[-1]))

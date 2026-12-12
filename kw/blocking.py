from math import pi,sin,cos
import numpy as np

dur=[0,138,102,96,90,96,108,120,108,108,120,108,108,138]
cuts=np.cumsum(dur)
names=['','Aerials • 天台','Laundry • 晾衫','Lightwell • 天井','Balconies • 露台','Stairs • 樓梯','Passage • 巷仔','The repairman • 電器','Noodle works • 製麵','Wet market • 街市','Egg noodles • 雲吞麵','Grocer • 士多','Daylight • 出口','Courtyard • 衙門']
near=[0,9.8,2.15,4.4,5.2,1.3,1.0,.72,1.02,1.15,.98,1.22,1.5,3.45]
focal=[0,.69,.75,.58,.86,.60,.58,.84,.65,.68,.86,.61,.60,.54]
far=[0,.054,.035,.085,.30,.085,.035,.101,.06,.085,.192,.07,.057,.105]
depth_factor=[0,1,1,1,1,1,1,1,1,1,1,1,1,1]
walk={5,6,8,9,11,12,13}
start=[
None,
(-.042,0,.025,1.11,1.0, .9,-.8),
(-.048,0,-.002,1.387,.35,3.35, .38),
(-.018,0,.021,1.105,-1, .0, .9),
(-.035,0,.071,1.344,.2,3.7,-.75),
(-.01,0,.002,1.095,-.3,-.4,.05),
(.025,0,.006,1.08,.15,-.1,.29),
(.074,0,.006,1.23,-.8,-.4,-.68),
(.005,0,.005,1.075,.0,.3,-.5),
(-.01,0,-.01,1.095,.2,.6,-.7),
(-.047,0,.008,1.125,.26,.7,.55),
(.045,0,0,1.15,.05,-1.5,.45),
(-.02,0,.0,1.085,-.4,-.15,-.25),
(-.039,.0,-.02,1.342,-4.29,1.8,-1.)]
end=[
None,
(.105,.437,-.055,1.205,-5.32,-2.5,1.65),
(.063,.155,.006,1.34,1.03,-1.2,-.48),
(.03,.84,-.24,1.32,-5.85,-.20,-1.85),
(.048,.045,-.081,1.395,-1.02,-4.7,.54),
(.025,.788,-.195,1.27,-2.1,.8,-.65),
(-.06,2.20,-.035,1.20,.75,1.75,-.68),
(-.07,.60,.003,1.47,-2.7,-4.95,.38),
(-.088,.86,-.016,1.22,-.93,5.9,-.8),
(.038,.747,.022,1.193,.36,-.8,.34),
(.029,.138,.009,1.24,.26,-1.1,-.15),
(-.10,.999,.04,1.20,.48,4.15,-.26),
(.061,2.62,.05,1.19,1.62,-.78,.25),
(.11,.341,.124,1.334,4.5,-2.15,.62)]

def move(i,t):
    mix=(.3 if i in (2,7,10,13) else .07)
    v=t*(1-mix)+mix*t*t*(3-2*t)
    x,y,z,l,p,a,r=np.array(start[i])*(1-v)+np.array(end[i])*v
    sec=t*dur[i]/24
    wave=sin(t*pi)
    if i in walk:
        x+=.015*sin(5*sec+i)+.024*wave
        z+=.0075*cos(9.4*sec)+.012*wave
        r+=.13*sin(5*sec+i)
        a+=.36*sin(sec*2)
        p+=.13*sin(6.7*sec)
    else:
        z+=wave*.012
        x+=wave*.014
        r+=.17*sin(sec*2+i)
    x+=.0015*cos(8*sec)
    z+=.0012*sin(sec*11)
    a+=.09*sin(4*sec+i)+.031*cos(10.8*sec)
    p+=.11*cos(sec*3.5)+.018*cos(17*sec)
    return (x*near[i]+i*450,y*near[i],z*near[i]),(pi/2+p*pi/180,r*pi/180,a*pi/180),l*focal[i]*36

def waves(i,x,y,person):
    def ramp(a,b,t):
        f=np.clip((t-a)/(b-a),0,1)
        return f*f*(3-2*f)
    def zone(cx,cy,w,h):
        return np.exp(-((x-cx)/w)**2-((y-cy)/h)**2)
    def freq(k,p=0):
        return lambda s:sin(s*k+p)
    def arc(s):
        return (s*24/dur[i])-.5
    pulse=lambda s:.64*sin(s*3.25)+.32*cos(s*5+.7)
    flex=lambda s:.64*sin(s*2.55+1.8)+.31*cos(s*5.55)
    if person:
        if i==2:
            grip=ramp(817,716,x)*ramp(676,550,y)
            yield 'Reach',grip*11,grip*-13,flex
            yield 'Second peg',zone(678,393,63,94)*-10,zone(660,395,71,98)*9,freq(5)
            yield 'Shift weight',ramp(948,500,y)*10,zone(873,431,73,102)*6,pulse
            yield 'Shirt hem',zone(675,590,81,140)*23,zone(656,582,86,155)*8,freq(3.42)
        if i==7:
            gaze=ramp(672,543,y)*ramp(1510,1395,x)
            yield 'Watch the tip',gaze*-13,gaze*12,flex
            yield 'Adjust joint',zone(1202,682,100,52)*11,zone(1203,676,105,53)*-18,lambda s:.66*sin(4.33*s+1)+.30*cos(8.4*s)
            yield 'Steady board',zone(1216,764,112,53)*4,zone(1240,757,80,39)*3,pulse
            yield 'Breathe',zone(1440,670,170,216)*-5,zone(1470,570,150,153)*-6,freq(2.65)
        if i==10:
            arm=ramp(728,974,x)*ramp(628,548,y)*ramp(330,399,y)
            arm=np.maximum(arm,ramp(1051,1100,x)*ramp(708,470,y))
            yield 'Lift and drain',arm*-13,arm*-59,lambda s:.65*sin(2.43*s-1.3)+.18*sin(4.86*s-1.)+.08
            yield 'Turn wrist',arm*11,arm*10,lambda s:.65*sin(6*s)+.35*sin(10.4*s)
            yield 'Noodle sway',zone(1169,590,97,78)*11,0,freq(5.15)
            gaze=ramp(452,322,y)*ramp(624,757,x)
            yield 'Glance at pot',gaze*14,gaze*17,lambda s:.71*sin(s*2.43+.88)+.24*sin(s*4.24)
            yield 'Shift',zone(695,564,192,234)*10,zone(634,487,102,160)*-5,flex
        if i in [8,9,11,12]:
            cx,cy,h,q={8:(1029,555,86,.8),9:(961,518,302,-.46),11:(893,602,152,-.89),12:(1089,664,124,0)}[i]
            leg=ramp(.54,1.,(y-cy)/h)
            side=np.tanh((x-cx)*49/h)
            speed={8:5.39,9:4.48,11:5.09,12:4.05}[i]
            yield 'Weight',h*.018*(1-leg),h*.011*(1-leg),freq(speed)
            yield 'Step',leg*side*h*.017,leg*side*h*.029,freq(speed,.75)
            yield 'Rise',0,-h*.010*ramp(.92,.65,(y-cy)/h),freq(speed*2)
            yield 'Bag swing',zone(cx-h*.13,cy+h*.64,h*.095,h*.19)*h*.035,0,freq(speed,1.9)
            if q:
                yield 'Walk',q*(x-cx)*.31-h*.092,q*(y-cy)*.31,arc
            else:
                yield 'Cross',-h*.84,0,arc
                yield 'Stride',-h*.052*leg,0,freq(speed*2,-.5)
    else:
        if i==1:
            yield 'Washing',zone(1258,536,54,35)*3,zone(1304,532,71,35)*4,flex
        if i==2:
            yield 'Breeze',zone(541,552,84,133)*14+zone(353,497,81,85)*11,zone(311,529,60,110)*6,freq(3)
            yield 'Cotton',zone(955,572,62,118)*13,-zone(993,570,61,99)*8,freq(3.8)
        if i==3:
            yield 'Hems',zone(1460,366,78,93)*7,zone(1405,351,77,75)*6,freq(3.47)
        if i==4:
            yield 'Breakfast',zone(1543,604,34,32)*5,zone(1660,595,33,27)*5,pulse
            yield 'Eating',zone(1601,949,45,37)*-4,zone(1510,948,41,43)*9,flex
            yield 'Washing',zone(1294,454,54,48)*8,zone(1272,450,47,59)*3,freq(3.23)
        if i==7:
            yield 'Rosin',zone(1171,570,60,90)*12,zone(1171,559,57,82)*-9,flex
        if i==8:
            for n,(cx,cy) in enumerate([(415,717),(497,686)]):
                yield f'Roll {n}',zone(cx,cy,63,36)*18,zone(cx,cy,51,40)*8,freq(4.5+n,n)
                yield f'Lean {n}',zone(cx-18,cy-137,56,95)*7,zone(cx-9,cy-139,65,61)*8,freq(4.5+n,n-1)
        if i==9:
            for n,(cx,cy,w,h) in enumerate([(650,555,43,64),(807,577,48,59),(1095,562,32,46),(1172,555,38,51),(1330,568,46,44),(1048,573,40,69),(870,562,24,52)]):
                yield f'Talk {n}',zone(cx,cy,w,h)*7,zone(cx,cy,w,h)*6,freq(2.5+.37*n,n*1.9)
            yield 'Weigh',zone(680,615,56,23)*10,zone(668,616,64,26)*8,freq(5)
            yield 'Choose',zone(1294,618,42,24)*-13,zone(1301,620,53,29)*7,flex
            yield 'Striped bag',zone(1081,779,48,69)*12,zone(1065,766,44,54)*6,pulse
        if i==10:
            yield 'Steam',zone(1246,344,106,152)*21,zone(1236,322,85,172)*20,pulse
            yield 'Diners',zone(1523,582,99,67)*-7,zone(1469,563,75,71)*11,flex
        if i==11:
            yield 'Reader',zone(1624,686,78,80)*6,zone(1624,694,66,69)*7,pulse
            yield 'Paper',zone(1702,830,100,52)*6,zone(1747,806,76,47)*-16,flex
            yield 'Buyer',zone(950,629,21,38)*4,zone(953,657,26,20)*3,freq(3.4)
        if i==12:
            yield 'Rinse',zone(1199,747,28,14)*5,zone(1194,745,22,20)*6,freq(4.93)
            yield 'Linen',zone(1284,666,63,66)*8,zone(1284,667,45,56)*5,flex
            yield 'Leaves',zone(830,648,99,91)*6,zone(816,646,81,65)*4,freq(3.7)
        if i==13:
            yield 'Chatter',zone(924,963,27,30)*4,zone(981,980,29,36)*4,pulse
            yield 'Canopy',zone(397,598,193,137)*6,zone(389,628,184,136)*4,flex
            yield 'Laundry',zone(782,680,41,26)*4,zone(750,673,34,37)*4,freq(3)

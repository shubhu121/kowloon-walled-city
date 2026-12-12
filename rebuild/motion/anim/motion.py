import bpy,sys,os,random
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from math import sin,cos,pi,exp,sqrt,radians
from collections import defaultdict
import numpy as np
wd=Path(__file__).resolve().parent
library=wd.parents[2]/'components/residents'
sys.path.insert(0,str(library))
import props,groom
os.chdir(wd)
I=M.Identity(3)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
R=lambda angle,axis: M.Rotation(radians(angle),3,axis)
RX=lambda angle:R(angle,X)
RY=lambda angle:R(angle,Y)
RZ=lambda angle:R(angle,Z)
def basis(primary,secondary):
    a=V(primary).normalized()
    c=a.cross(V(secondary)).normalized()
    b=c.cross(a)
    return M((a,b,c)).transposed()

def clamp(f):
    return min(1,max(f,0))

def smooth(f):
    f=clamp(f)
    return f*f*(3-2*f)

def pulse(t,start,span,rise=.45,fall=.54):
    return smooth((t-start)/rise)*smooth((start+span-t)/fall)

def pause(t,start,length,ramp):
    def ramp_integral(x):
        if x<0:return 0
        if x>ramp:return x-.5*ramp
        a=x/ramp
        return ramp*a*a*a*(1-a*.5)
    return ramp_integral(t-start)-ramp_integral(t-start-length)

def remap(t,segments):
    j=0
    while j+1<len(segments)-1 and t>segments[j+1][0]:
        j+=1
    a,p=segments[j];b,q=segments[j+1]
    return p+(q-p)*smooth((t-a)/(b-a))

class Tracks:
    def __init__(self,ob):
        self.ob=ob
        self.frames=defaultdict(list)
        self.last={}
    def put(self,id,t,value):
        if isinstance(value,M):
            value=value.to_quaternion()
            if id in self.last and value.dot(self.last[id])<0:value.negate()
            self.last[id]=value
        self.frames[id].append((t,*value))
    def bake(self,title):
        ob=self.ob
        anim=ob.animation_data_create()
        anim.action=action=bpy.data.actions.new(title)
        for id,frames in self.frames.items():
            if ob.type=='ARMATURE':
                if id.startswith('move:'):path=ob.pose.bones[id[5:]].path_from_id('location')
                elif id in ('rotation_quaternion','location'):path=id
                else:path=ob.pose.bones[id].path_from_id('rotation_quaternion')
            else:
                path=id
            v=np.array(frames,dtype=np.float32)
            if np.max(np.ptp(v[:,1:],axis=0))<1e-5:
                v=v[:1]
            for i in range(v.shape[1]-1):
                fc=action.fcurves.new(path,index=i,action_group=id)
                keys=fc.keyframe_points
                keys.add(len(v))
                keys.foreach_set('co',v[:,[0,i+1]].ravel())
                keys.foreach_set('interpolation',[1]*len(v))
                fc.update()
        print(title,'curves',len(action.fcurves),'total keys',sum(len(c.keyframe_points) for c in action.fcurves))

class Puppet:
    def __init__(self,col):
        self.col=col
        self.name=col.name[3:]
        self.r=r=next(ob for ob in col.objects if ob.type=='ARMATURE')
        for pb in r.pose.bones:pb.rotation_mode='QUATERNION'
        self.pose=Tracks(r)
        self.h=col['height_m']
        self.p={b.name:r.matrix_world@b.head_local for b in r.data.bones}
        self.tail={b.name:r.matrix_world@b.tail_local for b in r.data.bones}
        self.parent={b.name:b.parent.name if b.parent else None for b in r.data.bones}
        self.rot={b.name:b.matrix_local.to_3x3() for b in r.data.bones}
        groom.strands(col,r,self.name)
        self.prop=props.build(col)
        if self.prop:self.object=Tracks(self.prop)
        if self.name=='Lam':
            self.drape()
        self.seed=['Chau','Yan','Ming','Lam','Wai'].index(self.name)
        self.rng=random.Random(342+self.seed)
        self.errors=defaultdict(list)
        self.durations=[]
        for i in range(27):
            if not self.durations:t=-self.rng.uniform(0,2)
            dur=self.rng.uniform(2.5,4.6)
            self.durations.append((t,dur,self.rng.uniform(-1,1)))
            t+=dur
        self.looks=[]
        start=self.rng.uniform(3,8)
        while start<60:
            dur=self.rng.uniform(1.1,3.7)
            side=self.rng.choice([-1,1])
            self.looks.append((start,dur,side*self.rng.uniform(14,36)))
            start+=dur+self.rng.uniform(5.,11.)
        self.bl=[]
        t=self.rng.uniform(.4,3.2)
        while t<60:
            self.bl.append(round(t*24))
            if self.rng.random()<.13:self.bl.append(round(t*24)+8)
            t+=self.rng.uniform(1.85,5.9)
        self.finger={}

    def drape(self):
        mesh=self.prop
        data=bpy.data.armatures.new('Lam · cotton drape')
        r=bpy.data.objects.new('Lam · hem controls',data)
        self.col.objects.link(r)
        bpy.context.view_layer.objects.active=r
        r.select_set(True)
        r.rotation_mode='QUATERNION'
        r.hide_render=True
        data.display_type='STICK'
        bpy.ops.object.mode_set(mode='EDIT')
        parent=None
        for i in range(6):
            b=data.edit_bones.new('fold '+str(i))
            b.head=(0,0,-.066*i)
            b.tail=(0,0,-.066*(i+1))
            if parent:b.parent=parent
            parent=b
        bpy.ops.object.mode_set(mode='OBJECT')
        groups=[mesh.vertex_groups.new(name=b.name) for b in data.bones]
        for v in mesh.data.vertices:
            idx=max(0.,min(5.,-v.co.z/.066-.5))
            j=int(idx)
            groups[j].add([v.index],1-idx+j,'REPLACE')
            if j<5:groups[j+1].add([v.index],idx-j,'REPLACE')
        mesh.parent=r
        mesh.modifiers.new('Hanging cotton','ARMATURE').object=r
        self.object=Tracks(r)
        self.fabric=Tracks(r)
        self.drape_basis=data.bones[0].matrix_local.to_3x3()
        r.select_set(False)

    def stance(self,t,weight,slow,breath):
        shift=V((.026*weight+.012*slow,.008*breath,-.016+.0029*breath+.002*weight))
        self.pose.put('move:root',self.frame,self.rot['root'].transposed()@shift/self.r.scale.x)
        self.state['root']=(self.p['root']+shift,I)
        for side,k in [('L',1),('R',-1)]:
            suffix='.'+side
            self.pose_bone('pelvis'+suffix,I,False,False)
            yaw=k*(8+6*sin(self.seed*2+k))
            rot=RZ(yaw)
            hip=self.p['upperleg01'+suffix]
            knee=self.p['lowerleg01'+suffix]
            ankle=self.p['foot'+suffix]
            thigh=knee-hip
            shank=ankle-knee
            stance=[(.147,.055),(.111,-.035),(.146,-.088),(.119,.041),(.155,.057)][self.seed]
            target=V((k*stance[0],ankle.y+k*stance[1],ankle.z))
            d=target-(hip+shift)
            distance=d.length
            if distance>=thigh.length+shank.length:raise ValueError((self.name,self.frame,side,distance))
            axis=d.normalized()
            pole=V((k*.21,-1.,0.))
            perp=(pole-axis*axis.dot(pole)).normalized()
            a=(distance*distance+thigh.length_squared-shank.length_squared)/(2*distance)
            upper=axis*a+perp*sqrt(max(0,thigh.length_squared-a*a))
            lower=d-upper
            self.pose_bone('upperleg01'+suffix,(rot@thigh).rotation_difference(upper).to_matrix()@rot,True)
            self.pose_bone('upperleg02'+suffix,I,False,False)
            self.pose_bone('lowerleg01'+suffix,(rot@shank).rotation_difference(lower).to_matrix()@rot,True)
            self.pose_bone('lowerleg02'+suffix,I,False,False)
            self.pose_bone('foot'+suffix,rot,True)

    def pose_bone(self,b,delta,absolute=False,save=True):
        par=self.parent[b]
        p=self.p[b]
        if par in self.state:
            h,d=self.state[par]
            p=h+d@(p-self.p[par])
        else:d=I
        rot=self.rot[b]
        if absolute:
            rel=d.transposed()@delta
            world=delta
        else:
            rel=delta
            world=d@delta
        if save:
            self.pose.put(b,self.frame,rot.transposed()@rel@rot)
        self.state[b]=(p,world)
        return p

    def pose_hand(self,side,target,fwd,back,bend,pole=.65,grip=True):
        k=1 if side=='L' else -1
        dot='.'+side
        p=lambda n:self.p[n+dot]
        wrist=p('wrist')
        mid=p('finger3-1')
        a=(p('finger5-1')-p('finger2-1'))*k
        f=(mid-wrist).normalized()
        n=f.cross(a).normalized()
        a=n.cross(f)
        bind=basis(f,n)
        palm=basis(fwd,back)
        hand=palm@bind.transposed()
        dist=(mid-wrist).length
        if grip:
            ctl=V(target)-palm@V((dist+.001,-(.016+.019*bend),0))
        else:ctl=V(target)-palm@V((dist*.93,0.,0.))
        upper='upperarm01'+dot
        lower='lowerarm01'+dot
        s0=self.p[upper];e0=self.p[lower]
        u=e0-s0;l=wrist-e0
        parent=self.parent[upper]
        head,d=self.state[parent]
        shoulder=head+d@(s0-self.p[parent])
        aim=ctl-shoulder
        reach=min(u.length+l.length-.0015,aim.length)
        self.errors[side].append(aim.length-reach)
        aim.normalize()
        elbow_offset=(reach*reach+u.length_squared-l.length_squared)/(2*reach)
        ortho=V((k*pole,.87,-.89))
        ortho=(ortho-aim*ortho.dot(aim)).normalized()
        elbow=shoulder+aim*elbow_offset+ortho*sqrt(max(0,u.length_squared-elbow_offset**2))
        fore=shoulder+aim*reach-elbow
        arm=elbow-shoulder
        up=basis(arm,fore)@basis(u,l).transposed()
        lo=basis(fore,arm)@basis(l,u).transposed()
        ref=lo@n
        dest=hand@n
        axis=fore.normalized()
        nr=(ref-axis*ref.dot(axis)).normalized()
        nd=(dest-axis*dest.dot(axis)).normalized()
        from math import atan2
        twist=atan2(axis.dot(nr.cross(nd)),nr.dot(nd))
        self.pose_bone(upper,up,True)
        self.pose_bone('upperarm02'+dot,up,True)
        self.pose_bone(lower,Q(axis,twist*.2).to_matrix()@lo,True)
        self.pose_bone('lowerarm02'+dot,Q(axis,twist*.78).to_matrix()@lo,True)
        self.pose_bone('wrist'+dot,hand,True)
        t=self.frame/24
        for i in (2,3,4,5):
            amount=bend*(.95+.025*(i-2))+.016*sin(2.5*t+i*1.4+k)
            spread=k*[5,-5.5,-7,-5.5][i-2]*(.67+.31*amount)
            flex=[-16+amount*52,-9+amount*62,-7+amount*39]
            for j in (1,2,3):
                angle=flex[j-1]+[0,.5,3,5][i-2]*(.5+amount*.4)
                rot=R(angle,a)
                if j==1:rot=R(spread,n)@rot
                self.pose_bone(f'finger{i}-{j}'+dot,rot)
        thumb=(self.tail['finger1-3'+dot]-p('finger1-1'))
        thumb_tgt=f*(.068-.022*bend)-a*k*(.033-.041*bend)-n*(.009+.035*bend)
        delta=thumb.rotation_difference(thumb_tgt).to_matrix()
        self.pose_bone('finger1-1'+dot,delta)
        self.pose_bone('finger1-2'+dot,R(k*14*bend,n))
        self.pose_bone('finger1-3'+dot,R(k*23*bend,n))

    def frame_pose(self,frame):
        self.frame=frame
        self.state={}
        t=(frame-1)/24
        seed=self.seed
        name=self.name
        beat=t
        if name!='Ming':
            for when,howlong,direction in self.looks:
                beat-=.85*pause(t,when+.04,howlong-.48,.39)
        act=next((i for i in range(len(self.durations)) if sum(self.durations[i][:2])>beat),len(self.durations)-1)
        start,duration,bias=self.durations[act]
        tau=(beat-start)/duration
        phase=2*pi*tau
        look=turn=leading=0
        for when,howlong,direction in self.looks:
            level=pulse(t,when,howlong,.5,.68)
            look+=level
            turn+=level*direction
            leading+=.26*direction*(pulse(t+.10,when,howlong,.22,.4)-level)
        breath=sin(2*pi*t/(3.86+.14*seed)+.54*cos(.6*t)+seed)
        weight=sin(.93*t+1.1*seed+.42*sin(.42*t))
        slow=sin(.38*t+seed-1.4)
        swing=sin(1.52*t+seed)
        pitch=4.
        roll=1.54*weight
        yaw=1.3*slow
        head_yaw=turn+3.3*weight
        head_pitch=24-19*look
        head_tilt=2*slow-1
        talk=0
        gaze=7.-look*8
        hands={}
        prop_pos=prop_rot=None
        if name=='Chau':
            scrub=2*pi*(beat*.435+.092*sin(1.54*beat)+.064*sin(.53*beat)+.021*sin(beat*3.17))
            effort=1-.89*look
            spot=pulse(t,12.4,3.7,.63,.58)+pulse(t,28.1,2.8)+pulse(t,48.5,3.9)
            dx=(-.116+.028*slow)+(.11+.028*cos(.84*t))*sin(scrub)*effort
            dy=-.39-.037*cos(scrub-.32)*effort+.020*weight
            dx=dx*(1-spot)+spot*(-.183+.026*sin(beam:=beat*6.15))
            dy=dy*(1-spot)+spot*(-.383+.026*cos(beam))
            angle=16+8*weight+7*sin(scrub-.28)*effort
            pitch=20.7+(-dy-.38)*58+1.4*breath-5*look
            yaw=3+37*dx+4*weight
            roll=-2.85+dx*9+weight
            head_yaw+=dx*37+5
            head_pitch=21-34*look+1.1*swing
            prop_pos=V((dx,dy,.84))
            prop_rot=RZ(angle)
            hands['R']=((dx,dy,.882),prop_rot@V((0,-1,.002)),Z,.044,.62,False)
            regrip=pulse(t,34.13,1.48,.38,.69)
            hands['L']=((.212+.024*regrip,-.319-.061*regrip,.871+.022*regrip),(-.15,-1,.002),Z,.058+.2*regrip,.48,False)
        elif name=='Yan':
            lift=remap(tau,[(0,0),(.14,.065),(.38,1),(.61,.9),(.82,.20),(1,0)])
            if act%4==1:lift*=.53
            if act%5==2:lift*=.25
            inspect=pulse(tau,.13,.77,.23,.19)
            tilt=sin(phase-.3)*lift
            pitch=15.4-8*lift-3*look
            yaw=-3+8*tilt+3*slow
            roll=-2+2.7*weight
            head_yaw+=-3+5*tilt
            head_pitch=28-7.4*lift-27*look+.7*breath
            prop_pos=V((-.073+.018*weight+.022*lift,-.384+.039*lift+.012*swing,.94+(.13+.037*bias)*lift))
            prop_rot=RZ(-8+tilt*15+6*bias*lift)@RY(-12*lift+5*weight)@RX(tilt*28)
            hands['R']=(prop_pos,(.37,-1,-.32+lift*.29),(-.48,-.19,1),.86+.035*weight,.74)
            left=prop_pos+prop_rot@V((.101+.024*tilt,0,.018))
            left=V((.131,-.391,.972+.058*lift)).lerp(left,inspect)
            hands['L']=(left,(-.53,-1,-.42+.28*lift),(.56,-.21,1),.43+.4*inspect,.72)
        elif name=='Ming':
            chat=pulse(tau,.023,.89,.12,.18) if act%4!=2 else 0
            if act%4==0:wave=remap(tau,[(0,0),(.20,.62),(.42,1),(.61,.76),(.75,.84),(1,0)])
            elif act%4==1:wave=remap(tau,[(0,0),(.28,.41),(.6,.25),(.77,.62),(1,0)])
            elif act%4==2:wave=.06*sin(phase)**2
            else:wave=remap(tau,[(0,0),(.2,.18),(.63,.91),(.76,.88),(1,0)])
            spread=wave*(.65+.30*bias)
            talk=chat*(1.3+1.7*abs(sin(12.2*t+cos(t*4.1)))+.7*sin(t*7.51))
            pitch=1.5+1.8*chat+1.4*weight
            roll=1.22-2.45*slow
            yaw=6+6.2*weight+1.1*sin(t*1.42)
            head_pitch=-1.+3.5*weight+chat*(1.8+1.4*sin(6.4*t))
            head_yaw=4.9+2.4*weight+turn*.56
            head_tilt=-3+4*slow+wave*2
            gaze=-1.4+.95*weight
            p=V((-.197-.029*weight,-.215,.965+.022*slow))
            p+=V((.094*wave+.058*sin(phase)*wave,-.152*wave+.036*weight*wave,(.14+.064*bias)*wave+.021*wave*sin(phase*2+.65)))
            hands['R']=(p,(.42+.52*spread,-1.,-.68+wave*.74),(-1,-.18,.25-spread*1.18),.41-.26*wave,.72,False)
            second=.6*wave if act%3==0 else 0
            hands['L']=((.256-.044*second,-.123-.140*second+.016*weight,.823+.203*second+.019*slow),(-.14-second,-.35-.7*second,-1+second*.61),(1,-.15,-.13),.34-.14*second,.57,False)
        elif name=='Lam':
            lift=remap(tau,[(0,.13),(.22,.92),(.42,.84),(.54,1),(.80,.42),(1,.13)])
            if act%3==1:lift=remap(tau,[(0,.13),(.26,.39),(.69,.48),(.85,.63),(1,.13)])
            if act%3==2:lift=remap(tau,[(0,.13),(.44,.86),(.54,.72),(.67,.9),(1,.13)])
            flick=sin(phase*2.53)*sin(phase*.5)**2
            flick2=pulse(t,.31,.53,.24,.27)-.63*pulse(t,.817,.398,.16,.188)
            if t<3:
                lift=remap(t,[(0,.16),(.27,.28),(.614,1.23),(.905,.58),(1.09,.76),(1.58,.175),(1.98,.41),(2.38,.94),(2.82,.64),(3.,.25)])
            pitch=13-9*lift+1.5*slow
            yaw=-2.4+6*weight+4*flick2
            roll=1.23+1.7*slow
            head_pitch=21-7*lift-19*look+2*breath
            head_yaw+=-5+5*weight
            prop_pos=V((.05*weight,-.348-.09*lift+.029*flick,1.003+.233*lift+.026*bias*(lift-.13)+.022*flick))
            prop_rot=RZ(10.4*weight+6*swing)@RY(6.2*slow+7.8*flick-10*flick2)@RX(-7+10.*flick+3*breath+16*flick2)
            for j in range(1,6):
                snap=10*pulse(t,.39+j*.053,.55,.23,.26)-8*pulse(t,.92+j*.047,.52,.23,.24)
                flex=RX(-1.6+4.9*sin(t*4.2-j*.56)+.92*j*sin(6.1*t-j*.78)+snap)@RY(1.78*sin(t*2.2+j*.23))
                self.fabric.put('fold '+str(j),frame,self.drape_basis.transposed()@flex@self.drape_basis)
            for side,k in [('R',-1),('L',1)]:
                q=prop_pos+prop_rot@V((.159*k,-.005,-.005))
                hands[side]=(q,(-.14*k,-1,.09+.13*lift),(k*.86,-.08,.62),.86+.024*weight*k-.14*pulse(t,1.5+.13*k,.295,.12,.13),.62)
        else:
            twist=beat-1.84*pause(beat,7.,5.3,.8)-1.96*pause(beat,25.47,8.2,.91)-1.73*pause(beat,44.8,5.05,.62)
            phi=twist*4.16+.55*sin(1.1*beat)+.33*sin(.58*beat)+.19*cos(2.9*beat)
            activity=1-look*.71
            pitch=15.+1.66*weight-4.2*look+1.5*sin(phi)
            yaw=2.4+3.5*slow+3.3*cos(phi)
            roll=-2.3+1.45*weight
            head_pitch=23+1.6*swing-29*look
            head_yaw+=-3.85+cos(phi-.74)*2.0
            prop_pos=V((.005+.065*cos(phi)*activity,-.401+.061*sin(phi)*activity,.88+.014*sin(phi+.8)+.014*look))
            direction=V((-.50+.08*weight+.20*cos(phi-.74),.225+.078*swing+.20*sin(phi-.38),1)).normalized()
            prop_rot=Z.rotation_difference(direction).to_matrix()
            grasp=prop_pos+direction*.145
            hands['R']=(grasp,(.55,-1,.13),(-.93,-.26,.36),1.02+.025*breath,.62)
            hands['L']=((.126,-.387,.918),(-.32,-1,-.43),(.91,-.41,.23),.67+.022*weight,.55)
        pitch+=.48*breath;roll+=.45*breath
        self.stance(t,weight,slow,breath)
        for i,coeff in enumerate([.27,.27,.21,.14,.11]):
            self.pose_bone('spine0'+str(5-i),RZ(yaw*coeff)@RY(roll*coeff)@RX(pitch*coeff))
        for k,coeff in [('neck01',.19),('neck02',.24),('neck03',.22),('head',.35)]:
            self.pose_bone(k,RZ(head_yaw*coeff)@RY(head_tilt*coeff)@RX(head_pitch*coeff))
        for side,k in [('R',-1),('L',1)]:
            self.pose_bone('clavicle.'+side,RZ(-k*(4+1.4*weight))@RY(k*(3.1+.64*breath+.48*weight)))
            self.pose_bone('shoulder01.'+side,RY(k*(3.7+.82*swing)))
            self.pose_hand(side,*hands[side])
            self.pose_bone('eye.'+side,RZ(-1.3*k+.75*sin(t*4)+weight*.84+leading)@RX(gaze+sin(1.37*t)*.73))
            self.pose_bone('oculi02.'+side,RX(-.91-.7*breath-.72*talk))
            self.pose_bone('levator05.'+side,RX(-1.1+1.9*weight+talk*.85))
        self.pose_bone('jaw',RX(.13+.21*breath+talk))
        if self.prop:
            self.object.put('location',frame,prop_pos)
            self.object.put('rotation_quaternion',frame,prop_rot)
    def animate(self):
        for frame in [*range(1,1440,2),1440]:
            self.frame_pose(frame)
        for side in ('R','L'):
            for frame in self.bl:
                for offset,amount in [(-2,0),(0,.92),(1,1),(3,.26),(5,0)]:
                    self.frame=frame+offset
                    if self.frame not in range(1,1441):continue
                    self.state={}
                    self.pose_bone('orbicularis03.'+side,RX(13.5*amount))
                    self.pose_bone('orbicularis04.'+side,RX(-4*amount))
        print(self.name,'overreach mm',*[round(max(self.errors[k])*1000,2) for k in ('L','R')])
        title=['Wipe counter','Sort greens','Talk and listen','Shake out towel','Stir broth'][self.seed]
        self.col['gesture']=title
        self.pose.bake(self.name+' · '+title)
        if self.prop:
            if self.name=='Lam':self.object.frames.update(self.fabric.frames)
            self.object.bake(self.name+' · '+self.prop.name.split(' · ')[-1])

def build():
    bpy.ops.wm.open_mainfile(filepath=str(library/'wardrobe.blend'))
    s=bpy.context.scene
    s.frame_start=1
    s.frame_end=1440
    s.render.fps=24
    for col in list(bpy.data.collections):
        if col.name.startswith('WK_'):Puppet(col).animate()
    s.frame_set(1)
    bpy.context.view_layer.update()
    print('collections',list(bpy.data.collections))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(wd/'study.blend'),compress=True)
if __name__=='__main__':build()

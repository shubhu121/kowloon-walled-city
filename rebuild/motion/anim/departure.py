import os,sys,math
from pathlib import Path
from collections import defaultdict
wd=Path(__file__).resolve().parent
os.chdir(wd)
sys.path.insert(0,str(wd.parents[2]/'components/residents'))
from motion import bpy,V,M,I,Q,pi,cos,sin,sqrt,RX,RY,RZ,X,Y,Z,Puppet,Tracks,smooth,pulse,remap,np
from scipy.interpolate import PchipInterpolator,CubicHermiteSpline
from scipy.optimize import minimize
os.chdir(wd)

bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(wd.parents[1]/'library/residents.blend'),link=False) as (src,loaded):
    loaded.collections=['WK_Ming']
scene=bpy.context.scene
scene.render.threads_mode='FIXED'
scene.render.threads=1
scene.render.fps=24
scene.frame_end=1440
scene.unit_settings.system='METRIC'
col=loaded.collections[0]
scene.collection.children.link(col)
scene.frame_set(1076)

steps=[
    ('R',1081,1093,.510,.100,5.0,11.8,7.9),
    ('L',1093,1104,1.105,.085,3.1,25.3,10.8),
    ('R',1104,1115,1.724,.087,4.4,28.1,10.4),
    ('L',1115,1126,2.366,.081,3.4,29.6,11.3),
    ('R',1126,1137,2.977,.090,4.8,30.7,9.7),
    ('L',1137,1148,3.503,.111,5.2,27.5,8.4),
    ('R',1148,1160,3.396,.139,8.2,14.2,4.0)]

def spline(t,x):
    return PchipInterpolator(t,x)

def sway(t,points):
    return float(spline(*zip(*points))(t))

def transition(t,a,b):
    return smooth((t-a)/(b-a))

def contact_shape(shoes,side,ankle,rot):
    verts=np.asarray([shoes.matrix_world@v.co for v in shoes.data.vertices])
    p=(verts[verts[:,0]*side>0]-np.array(ankle))@np.array(rot)
    p=p[p[:,2]<-.042]
    support=[];roll=[]
    angles=np.linspace(-17.,47.,257)
    for angle in angles:
        projected=p@np.array(RX(angle)).T
        zmin=projected[:,2].min()
        support.append(-zmin)
    for i,a in enumerate(angles):
        if a<0:
            roll.append(np.trapz(support[i:69],np.deg2rad(angles[i:69])))
        else:roll.append(-np.trapz(support[68:i+1],np.deg2rad(angles[68:i+1])))
    return spline(angles,support),spline(angles,roll)

class Walk(Puppet):
    def __init__(self):
        self.col=col
        self.name='Ming'
        self.r=r=bpy.data.objects['Ming · armature']
        self.p={b.name:r.matrix_world@b.head_local for b in r.data.bones}
        self.tail={b.name:r.matrix_world@b.tail_local for b in r.data.bones}
        self.parent={b.name:b.parent.name if b.parent else None for b in r.data.bones}
        self.rot={b.name:b.matrix_local.to_3x3() for b in r.data.bones}
        self.original=r.animation_data.action
        self.start={b.name:b.rotation_quaternion.copy() for b in r.pose.bones}
        self.start_pos=self.rot['root']@r.pose.bones['root'].location*r.scale.x
        self.pose=Tracks(r)
        self.state={}
        self.errors=defaultdict(list)
        self.feet={}
        self.soles={}
        shoes=bpy.data.objects['Ming · Shoes'].evaluated_get(bpy.context.evaluated_depsgraph_get())
        for side,k in [('L',1),('R',-1)]:
            pb=r.pose.bones['foot.'+side]
            rot=pb.matrix.to_3x3()@self.rot[pb.name].transposed()
            loc=r.matrix_world@pb.head
            self.feet[side]=(loc.x,-loc.y,math.degrees(rot.to_euler().z))
            self.soles[side]=contact_shape(shoes,k,loc,rot)
        self.drive=CubicHermiteSpline(
          [1076,1081,1087,1093,1104,1115,1126,1137,1148,1155,1160,1164,1440],
          [-self.start_pos.y,.008,.101,.297,.802,1.416,2.045,2.677,3.211,3.38,3.443,3.45,3.45],
          [0,.005,.026,.037,.053,.057,.057,.055,.033,.017,.004,0,0])
        self.weight=spline(
          [1076,1080,1086,1093,1099,1104,1110,1115,1121,1126,1132,1137,1143,1148,1154,1161,1164,1440],
          [self.start_pos.x,.014,.066,.018,-.030,-.002,.030,.002,-.028,-.001,.030,.001,-.032,-.004,.049,.021,.012,.012])
        self.cycle=spline(
          [1076,1082,1093,1104,1115,1126,1137,1148,1160,1166,1440],
          [-.81,-.05,1.,2.,3.,4.,5.,6.,7.,7.56,29.])
        self.clearance=defaultdict(list)
        self.records=[]
    def foot(self,side,t):
        k=1 if side=='L' else -1
        x,dist,yaw=self.feet[side]
        angle=0.;height=0.
        mode='flat'
        for which,release,land,to,wide,toyaw,push,heel in steps:
            if which!=side:continue
            if t<release-2:break
            if t<land:
                rate=(t-release)/(land-release)
                u=max(0.,rate)
                v=transition(rate,.045,1.)
                arch=sin(pi*u)**2
                x+=(k*wide-x)*v+k*.024*arch
                dist+=(to-dist)*v
                yaw+=(k*toyaw-yaw)*transition(u,.07,.86)
                angle=push*transition(t,release-2,release+3.5)-(push+heel)*transition(u,.31,.86)
                height=(.031+(.012 if which=='R' else 0))*sin(pi*u)**1.4+.009*sin(2*pi*u)*sin(pi*u)
                mode='swing' if t>release+.5 else 'toe'
                break
            x,dist,yaw=k*wide,to,k*toyaw
            if t<land+3:
                angle=-heel*(1.-transition(t,land,land+3))
                mode='heel'
                break
        elev,roll=self.soles[side]
        rot=RZ(yaw)
        target=V((x,-dist,float(elev(angle))+height))+rot@V((0,float(roll(angle)),0))
        return target,rot@RX(angle),rot,mode,angle,height

    def upper(self,t,shift,theta,speed,tilt):
        b=self.pose
        q=sin(.061*t)+.1*sin(.18*t)
        breath=cos(.068*t+.33*sin(t*.09))
        look=pulse(t,1076.,14.,4.5,7.)
        glance=pulse(t,1121.,15.,5.,7.)
        returnlook=pulse(t,1157.,48.,12.,15.)
        gaze=look*(-16.5)+glance*12.+returnlook*21.5+8.*pulse(t,1284.,54.,9.,16.)-16.*pulse(t,1351.,49.,12.,14.)
        eye_lead=-4.5*pulse(t,1076.,7.,2.2,4.)+4.6*pulse(t,1155.,11.,3.,6.)
        arm=cos(theta-.16)
        twist=5.6*speed*arm
        pitch=2.3+3.*speed+.38*breath+2.*pulse(t,1076.,19.,5.5,8.)-1.5*pulse(t,1147.,14.,4.,8.)
        yaw=twist+1.5*q+returnlook*5.
        roll=tilt*.4+1.3*q
        for i,coeff in enumerate([.24,.24,.2,.18,.14]):
            self.pose_bone('spine0'+str(5-i),RZ((yaw-self.pelvis_yaw)*coeff)@RY((roll-self.pelvis_roll)*coeff)@RX(pitch*coeff))
        for n,coeff in [('neck01',.19),('neck02',.24),('neck03',.22),('head',.35)]:
            self.pose_bone(n,RZ((gaze-.8*yaw+2.5*q)*coeff)@RY((-.77*roll+.65*breath)*coeff)@RX((1.4+.85*q+1.15*speed*cos(theta*2)+5.1*look-2.*returnlook)*coeff))
        for side,k in [('R',-1),('L',1)]:
            self.pose_bone('clavicle.'+side,RZ(-k*(2.6+.55*breath)+1.75*speed*arm)@RY(k*(3.4+.71*breath+.38*q)))
            self.pose_bone('shoulder01.'+side,RY(k*(4.7+.8*q)))
            swing=arm*speed*k
            arm_back=.175*swing+.009*breath
            p=V((k*(.249-.015*abs(swing)+.006*q),-.110+arm_back,.800+.054*swing*swing-.025*swing))
            p+=shift
            p.x+=roll*.006
            p.y+=.006*k*yaw
            self.pose_hand(side,p,(-.093*k,-.34+.48*swing,-1.),(k,-.11,.08),.30+.014*breath+.027*swing,.35,False)
            self.pose_bone('eye.'+side,RZ(-k*1.3+eye_lead+q*1.4+.63*sin(.52*t))@RX(-.24+.63*breath+1.3*speed))
            self.pose_bone('oculi02.'+side,RX(-.85-.56*breath-.53*look))
            self.pose_bone('levator05.'+side,RX(-.55+1.4*q+returnlook*.68))
        self.pose_bone('jaw',RX(.12+.24*breath))

    def frame_pose(self,t,scan=False):
        self.frame=t
        self.state={}
        phase=self.cycle(t)*pi
        f=transition(t,1076,1093)*(1.-transition(t,1147,1163))
        settled=transition(t,1164,1181)
        tilt=1.65*math.sin(phase)*f
        root_shift=V((self.weight(t)+settled*(.009*sin(.092*t)+.005*cos(.033*t)),-self.drive(t),0))
        self.pelvis_yaw=-5.8*cos(phase)*f
        self.pelvis_roll=-tilt
        rot=RZ(self.pelvis_yaw)@RY(self.pelvis_roll)
        center=self.p['spine05']
        root=self.p['root']
        targets={}
        zbase=(self.start_pos.z*(1.-transition(t,1076,1084))-.013*transition(t,1076,1084)
             -.006*pulse(t,1076.,15.,6.,5.)-.026*(.5+.5*cos(phase*2-.42))*f
             -.008*pulse(t,1156.,11.,4.,7.)+.002*settled*cos(.068*t))
        zlimit=.1
        for side,k in [('L',1),('R',-1)]:
            suffix='.'+side
            target,anklerot,yaw,mode,angle,height=self.foot(side,t)
            hip=self.p['upperleg01'+suffix]
            knee=self.p['lowerleg01'+suffix]
            ankle=self.p['foot'+suffix]
            thigh=knee-hip;shank=ankle-knee
            rotated_hip=center+rot@(hip-center)+root_shift
            diff=target-rotated_hip
            limit=sqrt(max(0,(thigh.length+shank.length-.0038)**2-diff.x**2-diff.y**2))+diff.z
            zlimit=min(zlimit,limit)
            targets[side]=target,anklerot,yaw,mode,angle,height,thigh,shank,rotated_hip
        if scan:return zbase,zlimit
        z=self.bob[t-1076]
        root_shift.z=z
        pivot=root_shift+(center-root)-rot@(center-root)
        self.pose.put('move:root',t,self.rot['root'].transposed()@pivot/self.r.scale.x)
        self.pose_bone('root',rot)
        self.state['root']=(root+pivot,rot)
        for side,k in [('L',1),('R',-1)]:
            target,anklerot,yaw,mode,angle,height,thigh,shank,hip=targets[side]
            suffix='.'+side
            self.pose_bone('pelvis'+suffix,I,False,False)
            d=target-hip-Z*z
            distance=d.length
            assert distance<thigh.length+shank.length,(t,side,distance)
            axis=d.normalized()
            pole=V((k*(.21-.071*f),-1.,0.))
            perp=(pole-axis*axis.dot(pole)).normalized()
            a=(distance*distance+thigh.length_squared-shank.length_squared)/(2*distance)
            upper=axis*a+perp*sqrt(max(0,thigh.length_squared-a*a))
            lower=d-upper
            self.pose_bone('upperleg01'+suffix,(yaw@thigh).rotation_difference(upper).to_matrix()@yaw,True)
            self.pose_bone('upperleg02'+suffix,I,False,False)
            self.pose_bone('lowerleg01'+suffix,(yaw@shank).rotation_difference(lower).to_matrix()@yaw,True)
            self.pose_bone('lowerleg02'+suffix,I,False,False)
            self.pose_bone('foot'+suffix,anklerot,True)
            self.records.append([t,side,mode,angle,height,*target,*root_shift])
        self.upper(t,root_shift,phase,f,tilt)

    def animate(self):
        preferred,limit=np.array([self.frame_pose(t,True) for t in range(1076,1441)]).T
        smoothness=np.diff(np.eye(len(limit)),2,axis=0)
        cost=23.*(smoothness.T@smoothness)
        def obj(z):
            d=z-preferred
            penalty=cost@z
            return d@d+z@penalty,2.*(d+penalty)
        bounds=[(self.start_pos.z,self.start_pos.z)]+[(-.25,m) for m in limit[1:]]
        solution=minimize(obj,np.minimum(preferred,limit),jac=True,bounds=bounds,method='L-BFGS-B',options={'ftol':1e-13,'gtol':1e-10})
        self.bob=solution.x
        print('pelvis smoothing',solution.success,solution.message,self.bob.min(),self.bob.max())
        for t in range(1076,1441):self.frame_pose(t)
        for id,data in self.pose.frames.items():
            if id=='move:root':continue
            if id.startswith(('upperleg','lowerleg','foot','root')):continue
            for i,row in enumerate(data):
                t=row[0]
                dur=7 if id.startswith(('neck','head','eye')) else 12 if id.startswith(('spine','clavicle','shoulder')) else 15
                if t>1076+dur:break
                q=self.start[id].slerp(Q(row[1:]),transition(t,1076,1076+dur))
                if q.dot(Q(row[1:]))<0:q.negate()
                data[i]=(t,*q)
        curves=self.original.fcurves
        for group in self.original.groups:
            key=group.name
            channels=list(group.channels)
            if key not in self.pose.frames:
                if not key.startswith('orbicularis'):print('unhandled',key)
                times=[p.co.x for p in channels[0].keyframe_points]
                self.pose.frames[key]=[(x,*[fc.evaluate(x) for fc in channels]) for x in times]
                continue
            times=[p.co.x for p in channels[0].keyframe_points if p.co.x<1076]
            pre=[(x,*[fc.evaluate(x) for fc in channels]) for x in times]
            self.pose.frames[key][0]=(1076,*[fc.evaluate(1076) for fc in channels])
            self.pose.frames[key]=pre+self.pose.frames[key]
        if self.pose.frames['root'][0][0]!=1:self.pose.frames['root'].insert(0,(1,1.,0.,0.,0.))
        self.pose.bake('Ming · conversation, departure and stop')
        for side,errs in self.errors.items():print(side,'max arm extension beyond target',round(max(errs),4))
        with open('trajectory.csv','w') as fh:
            import csv
            csv.writer(fh).writerows(self.records)

walker=Walk()
walker.animate()
scene.frame_set(1)
bpy.data.orphans_purge(do_recursive=True)
col['gesture']='Conversation at entrance, then forward departure and stop'
col['travel_m']=3.45
col['source']='MakeHuman Community CC0 1.0 system assets and MPFB 2.0.18 bundled data. Custom adult Ming; baked movement.'
scene.name='Ming · shop departure'
scene.timeline_markers.new('Release',frame=1077)
for side,start,land,*_ in steps:
    scene.timeline_markers.new(side+' toe off',frame=start)
    scene.timeline_markers.new(side+' heel strike',frame=land)
scene.timeline_markers.new('Stationary',frame=1164)
text=bpy.data.texts.new('README · Ming')
text.write('Adult customer. Link WK_Ming at grade, facing -Y. No parent translation. 1–1076 converse, 1077–1164 walk 3.45 m, then standing. Same wardrobe as residents.blend. Baked articulated walk, not motion capture. Shoes roll on a flat plane; not terrain adaptive.\nMakeHuman system assets CC0 (Data Collection AB, Joel Palmius, Jonas Hauquier), MPFB v2.0.18 built-in assets CC0. https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/LICENSE.md\nToe off / heel strike frames: R1081/1093, L1093/1104, R1104/1115, L1115/1126, R1126/1137, L1137/1148, R1148/1160. Flat contact follows each heel strike by 3 frames. Example full stride: R heel strike f1115 to R heel strike f1137, 22 frames and 1.253 m between flat plants. Root motion is baked in the root bone. Do not add an extra backward or forward translation during playback.\n')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        reg=space.region_3d
        reg.view_location=(0,-1.7,.9)
        reg.view_distance=5.8
        reg.view_rotation=V((-.77,.65,-.31)).to_track_quat('-Z','Y')
        space.overlay.show_bones=False
        space.shading.color_type='TEXTURE'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(wd/'ming-departure.blend'),compress=True,relative_remap=False)

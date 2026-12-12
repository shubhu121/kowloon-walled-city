import bpy,math,random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,sqrt
from props import paint

def strands(col,r,name):
    hair=bpy.data.objects[name+' · Hair']
    dg=bpy.context.evaluated_depsgraph_get()
    bvh=BVHTree.FromObject(hair,dg)
    eye=r.data.bones['eye.R'].head_local
    center=V((0,eye.y+.086,eye.z+.017))
    rng=random.Random(sum(map(ord,name)))
    dark=paint('Dressed hair · umber',(.013,.010,.009),.43)
    neutral=paint('Dressed hair · lampblack',(.006,.005,.005),.37)
    warm=paint('Dressed hair · chestnut',(.032,.022,.016),.49)
    grey=paint('Dressed hair · silver',(.174,.154,.139),.5)
    curve=bpy.data.curves.new(name+' · wisps','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=.000139
    curve.bevel_resolution=0
    curve.resolution_u=1
    for mat in (dark,neutral,warm,grey):curve.materials.append(mat)
    for i in range(580):
        angle=rng.uniform(-pi,pi)
        z=rng.uniform(-.12,.99)
        u=V((cos(angle)*sqrt(1-z*z),sin(angle)*sqrt(1-z*z),z))
        def cast(direction):
            pos=center+direction*.215
            pt,normal,idx,d=bvh.ray_cast(pos,-direction,.190)
            return pt
        pt=cast(u)
        if pt is None:continue
        if name=='Lam':
            flow=V((-.95,.12,-.41)) if u.y<-.25 else V((-.17,.45,-1))
        elif name=='Yan':
            flow=V((-.1,.89,.27))
        elif name=='Wai':
            flow=V((.5,.54,-.57 if u.y>-.1 else .53))
        else:
            flow=V((.25,.91,.08 if u.y<-.2 else -.49))
        flow+=V((rng.uniform(-.25,.25),rng.uniform(-.25,.25),rng.uniform(-.28,.28)))
        flow=(flow-u*flow.dot(u)).normalized()
        cross=u.cross(flow)
        length=rng.uniform(.11,.31)
        wave=rng.uniform(-.046,.046)
        height=rng.uniform(.00056,.0037)
        if i%29==0:height*=1.8
        pts=[]
        for j in range(8):
            t=j/7
            dr=(u+flow*length*t+cross*wave*t*t).normalized()
            loc=cast(dr)
            if loc is None or (pts and (loc-pts[-1]).length>.012):break
            pts.append(loc+dr*(height*sin(t*pi*.83)-.00059))
        if len(pts)<5:continue
        spline=curve.splines.new('POLY')
        spline.material_index=rng.choice([0,1,1,2])
        if (name=='Wai' and rng.random()<.25) or (name in ('Chau','Lam') and rng.random()<.044):spline.material_index=3
        spline.points.add(len(pts)-1)
        for j,p in enumerate(pts):
            spline.points[j].co=(*p,1.)
            spline.points[j].radius=(1.-.82*j/len(pts))*rng.uniform(.65,1.2)
    ob=bpy.data.objects.new(name+' · fine groom',curve)
    col.objects.link(ob)
    ob.parent=r
    ob.parent_type='BONE'
    ob.parent_bone='head'
    bpy.context.view_layer.update()
    ob.matrix_world=r.matrix_world.copy()
    print(name,len(curve.splines),'wisps')

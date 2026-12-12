import math as m
import random
from shapely import Polygon, MultiPolygon, Point, LineString, box, unary_union, get_parts
from shapely.affinity import rotate, translate
from shapely.geometry.polygon import orient

def P(x,y):
    return ((x-575)*.27,(305-y)*.27)
def line(*coords):
    return LineString([P(*pt) for pt in zip(coords[::2],coords[1::2])])
site=orient(Polygon(line(202,128,218,62,351,90,437,106,497,114,544,115,602,107,661,94,752,73,824,60,868,57,888,67,905,120,914,181,929,252,937,355,945,444,948,553,908,560,778,547,668,540,564,536,469,540,373,530,316,526,221,516,224,489,239,488,222,412,211,342,207,241,207,166,194,160,199,132).coords))
court=orient(Polygon(line(546,217,690,250,677,379,664,439,505,404,510,354).coords))
routes=[
    line(255,54,239,115,227,134,224,186,239,188,237,305,232,324,230,367,249,367,252,425,269,425,268,530),
    line(227,153,320,155,340,153,345,128,454,144,459,161,452,177,436,187,428,249,371,241,367,290,312,284,308,308,331,310),
    line(441,86,426,147,413,239,315,222,309,256,237,248),
    line(237,304,310,308,401,324,415,296,430,248,463,253,472,226,542,235,553,237),
    line(430,248,438,214,453,214,459,169,505,175,518,108),
    line(249,352,283,356,322,372,364,386,397,390,401,324,458,337,467,306,497,311,490,339,517,345),
    line(249,425,285,420,390,438,400,390,437,399,448,374,514,394),
    line(305,539,309,492,378,498,390,438,462,447,465,430,520,441,531,406),
    line(379,550,384,500,417,503,425,468,457,475,447,556),
    line(567,555,578,483,586,422),
    line(544,235,556,201,607,211,613,166,634,169,626,212,698,224),
    line(529,150,628,154,671,149,743,139,751,165,769,165,759,60),
    line(654,76,678,154,696,210,686,276,677,379,665,434,646,502,636,558),
    line(725,68,738,141,746,199,762,224,767,265,819,264),
    line(697,205,783,199,780,172,803,168,801,146,881,139),
    line(803,48,812,104,811,173,820,267,832,354,839,411,829,501,819,570),
    line(874,52,883,126,901,229,912,312,921,408,925,480,906,539,905,569),
    line(686,283,738,279,745,305,825,297,910,286),
    line(680,351,747,350,842,355,919,352),
    line(661,444,718,456,748,464,805,471,834,479,866,491,889,489,909,512),
    line(840,421,923,427),
    line(574,483,617,493,622,454,658,461,695,470,689,534),
]
minor=[
    line(203,183,267,189,266,199,325,204,320,225),
    line(221,132,258,134,271,67),
    line(345,126,353,84),line(384,135,372,232),
    line(238,275,314,280,318,226),line(372,286,444,302,463,251),
    line(237,393,250,393,267,357),line(270,484,311,491,319,427),
    line(352,433,344,495),line(401,395,462,409,438,534),
    line(487,444,481,537),line(471,225,477,169),line(538,109,525,229),
    line(602,107,602,149,591,206),line(652,215,660,173,683,169),
    line(599,426,588,472,538,462,529,500,480,496),
    line(637,500,594,493,588,540),line(679,307,744,305,747,350,736,416,739,464,724,552),
    line(688,174,745,177),line(653,461,721,476),line(473,430,480,449),line(723,553,739,457),
    line(676,542,690,544),line(366,450,350,436),
    line(765,225,817,216,835,211,840,190,894,181),
    line(826,311,880,304,881,288),line(792,201,796,263),
    line(914,311,940,309),line(923,430,945,429),line(885,135,918,130),
    line(681,405,836,417),line(836,386,918,381),line(839,445,879,451,880,424),
    line(765,542,772,469),line(830,495,862,498,852,554),
]
def polys(shape,area=0):
    return [orient(p) for p in get_parts(shape) if p.geom_type=='Polygon' and p.area>area]
open_space=unary_union([court]+[q.buffer(.84 if q in routes else .52,join_style=2) for q in routes+minor])
blocks=sorted(polys(site.difference(open_space).buffer(-.12,join_style=2).simplify(.25),9),key=lambda p:(-p.centroid.y,p.centroid.x))
r=random.Random(89)
def edges(poly):
    s=list(poly.exterior.coords)
    return list(zip(s,s[1:]))
def long_axis(poly):
    p,q=max(edges(poly.minimum_rotated_rectangle),key=lambda x:m.dist(*x))
    return m.atan2(q[1]-p[1],q[0]-p[0])
def split(p):
    direction=long_axis(p)
    for i,s in enumerate((.012,.035,-.038,.0,.09,.03,.05,.08,.03,.06)):
        if i==5: direction+=m.pi/2
        a=direction+r.uniform(-s,s)
        mid=p.centroid
        x,y=mid.x,mid.y
        c=rotate(p,-a,origin=(x,y),use_radians=True)
        xmin,ymin,xmax,ymax=c.bounds
        t=(x*.75+(xmin+xmax)*.125)+r.uniform(-.11,.11)*(xmax-xmin)
        cut=rotate(box(t,-180,200,180),a,origin=(x,y),use_radians=True)
        parts=polys(p.intersection(cut),.4)+polys(p.difference(cut),.4)
        if 2<=len(parts)<=4 and min(q.area/(q.length**2) for q in parts)>.014 and min(q.area for q in parts)>12:
            return parts
    return [p]
def divide():
    parts=[(p.area*r.uniform(.8,1.25),i,p) for i,p in enumerate(blocks)]
    while len(parts)<335:
        w,i,p=max(parts,key=lambda x:x[0])
        if w==0: break
        parts.remove((w,i,p))
        result=split(p)
        for z in result: parts.append((z.area*r.uniform(.74,1.25) if len(result)>1 else 0,i,z))
    lots=[]
    for _,i,p in sorted(parts,key=lambda x:(x[1],x[2].centroid.x)):
        ps=polys(p.buffer(-r.uniform(.027,.13),join_style=2).simplify(.12),8)
        if ps: lots.append((i,max(ps,key=lambda p:p.area)))
    return lots
lots=divide()
if __name__=='__main__':
    from PIL import Image,ImageDraw
    print(len(blocks),len(lots),site.area,site.bounds,court.area,sum(p.area for i,p in lots))
    print('areas',sorted(round(p.area) for i,p in lots)[::10])
    print('holed lots',sum(bool(p.interiors) for i,p in lots))
    img=Image.new('RGB',(1800,1300),'#303438')
    pen=ImageDraw.Draw(img)
    def pos(p): return (int(900+p[0]*8),int(650-p[1]*8))
    def draw(p,fill):
        pen.polygon([pos(pt) for pt in p.exterior.coords],fill=fill,outline='#2b3040')
    draw(site,'#706d64')
    draw(court,'#ada369')
    for k,(i,p) in enumerate(lots):
        draw(p,r.choice(['#bbad94','#dad0bf','#ccc4ae','#9c9d92','#c4c0b4','#dac6aa']))
        pen.text(pos((p.centroid.x,p.centroid.y)),str(k),anchor='mm',fill='#343434')
    img.save('plan.png')

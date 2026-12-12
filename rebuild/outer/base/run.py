from precinct import *
from sys import argv
from mathutils import Vector

def distant(name,az,el,lens,ratio=.895):
    z=m.radians(el);a=m.radians(az)
    aim=Vector((0,0,14))
    v=Vector((sin(a)*cos(z),-cos(a)*cos(z),sin(z)))
    cam=camera(name,aim+v*420,aim,lens)
    q=cam.rotation_euler.to_quaternion().inverted()
    samples=[Vector((x,y,-1.82)) for x,y in offsets(11.81).exterior.coords]
    for s in structures:
        samples+=[Vector((x,y,s.H+2.8)) for x,y in s.p.exterior.coords]
    for i in range(5):
        pairs=[q@(p-cam.location) for p in samples]
        cx=[p.x/-p.z*lens/36 for p in pairs];cy=[p.y/-p.z*lens/36*2400/1620 for p in pairs]
        zoom=max(max(cx)-min(cx),max(cy)-min(cy))/ratio
        cam.data.lens/=zoom
        lens=cam.data.lens
    cam.data.shift_x=(max(cx)+min(cx))*.5
    cam.data.shift_y=(max(cy)+min(cy))*.5*1620/2400
    return cam
def views():
    cams=[]
    cams.append(distant('01   •   Southeast  /  whole site',22,40,57,.889))
    cams.append(distant('02   •   Southwest  /  south frontage',-29,39,52,.89))
    cams.append(distant('03   •   Tung Tau Tsuen Road  /  north arc',167,34,51,.89))
    cams.append(distant('04   •   Yamen  /  high oblique',-9,59,51,.88))
    cams.append(camera('05   •   Roof plan   /   north up',(0,0,340),(0,0,0),50,255))
    cams.append(camera('06   •   The old halls',local(Mesh()).at(3,-16.7,1.62),local(Mesh()).at(-1,-5.5,4.1),19))
    cams.append(camera('07   •   South elevation',(-24,-74,3.6),(3,-61,12),30))
    cams.append(camera('08   •   Under the pipes',(*P(317,492),1.63),(*P(372,497),1.85),21))
    cams.append(camera('09   •   Between the aerials',(-40,-45,42),(9,8,22),43))
    return cams
def info():
    t=bpy.data.texts.new('START HERE   •   九龍城寨')
    t.write(f"""KOWLOON WALLED CITY  /  九龍城寨
Hong Kong  •  c. 1989

An interpretive architectural reconstruction. Metric scale: 1 Blender unit = 1 metre.
North is +Y, ground is Z=0, and the original precinct is centred near world origin.
Tung Tau Tsuen Road follows the curved northern face. The Yamen is the group of low
halls between the taller tenements. Roads beyond the footprint are a presentation
edge, not a reconstruction of surrounding neighbourhoods.

NAVIGATE
Open the Views & light collection. Select a camera and press Ctrl+Numpad 0 to use it.
Numpad 0 exits a camera. Select a tenement and press Numpad . to orbit around it.
Shift+` starts first-person navigation: WASD moves and the wheel adjusts speed.
Use Material Preview or Cycles Rendered for the packed surface maps. Across the full
site, solid mode is the lightest way to navigate. F12 renders the active camera.

The nine sectors use a matching K number on parent tenement and rooftop assembly.
Select an individual building for storey count, roof level, cluster and footprint area
in Object Properties > Custom Properties. Rooftops, alley links, precinct, street
furniture and backdrop can be toggled in the Outliner. All light sources and maps
are stored in this file. The central halls and the side annexes are separate objects.

MODEL
{len(structures)} tenements in {len(blocks)} plan clusters, {stats['Balconies']:,} projecting balcony bays, {stats['Windows']:,} other
window bays, {stats['Footbridges']} elevated passage spans, {stats['Roof rooms']} roof rooms, {stats['Cisterns']} water tanks and
{stats['Television spines']} aerials. Small parts are batched within their neighbourhood or building.
The ground passages can be explored; dwellings and the halls are exterior volumes,
not interiors. Some very narrow paths, openings and roof connections are indicative.

SOURCES & LIMITS
The footprint, major alley traces and court placement are manually interpreted from
Suenn Ho's 1991 route drawing (M+), projected to an approximately 204 × 136 m site.
The parcel splits, storeys, frontage rhythms, bridges and fittings are inferred, not
a surveyed register. The supplied sectional drawing and period photographs informed
the high-rise profile, rooftop clutter and exterior detail; none are embedded here.
Window, grille and door textures use crops of the supplied original synthetic film
art. Plaster, sheet metal, signage and shutters use purpose-made maps. Business names
and street activity are illustrative, not historical claims about specific addresses.
""")
    sc['About']='See Text Editor → START HERE   •   九龍城寨'
    sc['Model scale']='1:1  /  metres'
    sc['Buildings']=len(structures)
    sc['Storeys · min / max']=f'{min(s.f for s in structures)}–{max(s.f for s in structures)}'
    sc['Extent']='203.58 × 135.81 m excluding road model'
def render(cams):
    size=int(os.environ.get('RES','40'))
    samples=int(os.environ.get('SPP','4'))
    for i in argv[1:]:
        sc.camera=cams[int(i)-1]
        sc.render.resolution_percentage=size
        sc.cycles.samples=samples
        sc.render.filepath=str(base/f'look_{i}.png')
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    from layout import P
    build()
    yamen_quarter()
    street()
    fittings()
    sun=illumination(m.radians(-119),m.radians(43))
    cams=views()
    sc.camera=cams[0]
    info()
    if 'SAVE' in os.environ:finish(cams[0])
    render(cams)

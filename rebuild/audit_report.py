from pathlib import Path
from PIL import Image
import json,io,base64,html,os,re,sys
import numpy as np
import csv
os.chdir(Path(__file__).parent)
a=Path('audit')
o=Path('delivery')
esc=html.escape
source=json.loads((a/'sources.json').read_text())
previous=json.loads((a/'blind.json').read_text())
second=json.loads((a/'motion.json').read_text()) if (a/'motion.json').exists() else ['Not yet assessed.']*12
def picture(p,caption,limit=820):
    im=Image.open(p).convert('RGB')
    im.thumbnail((limit,850))
    buf=io.BytesIO()
    im.save(buf,'WEBP',quality=87,method=6)
    code=base64.b64encode(buf.getvalue()).decode()
    return f'<figure class="shot block"><img alt="{esc(caption)}" style="width:100%;height:auto" src="data:image/webp;base64,{code}"><figcaption>{esc(caption)}</figcaption></figure>'
def sample(f,label):return picture(f'dailies/verify/{f:04}.jpg',f'{(f-1)/24:.2f} s. '+label)
def pair(a,b):return '<div class="shot-pair block">'+a+b+'</div>'
def ref(url,name):return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(name)}</a>'
def timed(t,name):return ref('https://archive.org/details/youtube-_reCv-ix-So?start='+str(t),name)
def line(cells,head=False):
    tag='th' if head else 'td'
    return '<tr>'+''.join('<'+tag+'>'+str(x)+'</'+tag+'>' for x in cells)+'</tr>'
def tab(head,rows):return '<div class="table block"><table><thead>'+line(head,True)+'</thead><tbody>'+''.join(line(x) for x in rows)+'</tbody></table></div>'
def oldscore(i):
    return re.findall(r'^.+?([0-9](?:\.[0-9])?)/10',previous[i],flags=re.M)[-7:]
def newscore(i):
    t=second[i].split('\n')[0]
    return re.findall(r'\d+(?:\.\d+)?|N/A',t,re.I)[:7]
labels=['Wash roof','Upper flight','First turn','Between flats','Second landing','Bottom flight','Workshop entry','Radio bench','Cookshop','Produce and grocery','Covered exit','Courtyard']
causes=[
'The straight pipe gained roughly 14 px of bow by the end of the move. The opening was not exempt.',
'A peg passed through the hanger alignment instead of making contact. The hands never released.',
'The ends and centre of one supposed bridge rail differed by about 20 m in modeled depth.',
'The diner’s hand stayed close to the face, and the visible stair slopes had no physical risers.',
'At 21.75 s the camera changed sets. The central figure enlarged without taking a step.',
'The head and smoke used the same deformation timing. The bench was not a separate room.',
'A tracked roller widened then contracted with the person working beside it.',
'The counter bent with the hands, and a shopper’s shoes never exchanged the lead.',
'A basket handle developed a roughly 50 px gap. The rear diner held the same mouthful.',
'A shopper’s raised sole stayed exposed. Neon varied without comparable spill on an adjacent pipe.',
'The young shopper’s entire mesh was above the paving; the court changed at a cut.',
'Moving the laundry displaced a window corner by about 16 native pixels.'
]
def chrono(i):return f'{5*i:02}–{5*i+5:02}'
def scores():
    def block(q0,q1):
        data=[]
        for i in range(12):
            before=oldscore(i)
            after=newscore(i)
            assert len(before)==7 and len(after)==7
            data.append([chrono(i)]+[f'{b} → {c}' for b,c in zip(before[q0:q1],after[q0:q1])])
        return tab(['Seconds']+['Photo','Temporal','Architecture','Materials','Human motion','Light','Camera'][q0:q1],data)
    return block(0,4)+block(4,7)
def text(s):
    return ''.join(f'<p>{esc(p.strip())}</p>' for p in s.split('\n') if p.strip())
def evidence():
    parts=[]
    for i in range(12):
        e=f'<details><summary>{chrono(i)} s: {labels[i]}</summary><h3>Original film</h3>'+text(previous[i])+'<h3>New route, diagnostic only</h3>'+text(second[i])+'</details>'
        parts.append(e)
    return ''.join(parts)
def elevation():
    motion=np.loadtxt('audit/body.csv',delimiter=',',skiprows=1)
    p=motion[:,2]
    y=p-motion[:,6]
    def project(z):
        return ' '.join(f'{50+798*i/1440:.2f},{205-16.7*z[i]:.2f}' for i in range(len(z)))
    drawing='<figure class="block"><svg viewBox="0 0 888 258" role="img" aria-label="The camera follows three flights of stairs with level landings, then stays at street height." width="100%" fill="currentColor" font-size="16">'
    for t in [0,2,4,6,8,10]:
        ty=205-16.7*t
        drawing+=f'<text x="36" y="{ty+5}" text-anchor="end">{t}</text><path stroke="currentColor" opacity="0.18" d="M50 {ty}H848"/>'
    for sec in range(0,61,5):
        x=50+798*sec/60
        drawing+=f'<text x="{x:.1f}" y="229" text-anchor="middle">{sec}</text>'
    return drawing+f'<text x="50" y="19">Metres above datum</text><text x="848" y="251" text-anchor="end">Seconds</text><polyline points="{project(y)}" fill="none" stroke="currentColor" opacity=".53" stroke-width="2.4"/><polyline points="{project(p)}" fill="none" stroke="var(--accent,currentColor)" stroke-width="2.4"/></svg><figcaption>Upper trace: camera height. Lower trace: surfaces directly below it, from 1,440 Blender ray probes. Heights use the model datum, not surveyed elevations.</figcaption></figure>'
def report():
    body=np.loadtxt('audit/body.csv',delimiter=',',skiprows=1)
    speed=np.linalg.norm(np.diff(body[:,:3],axis=0),axis=1)*24
    walk=np.loadtxt('audit/walk/temporal.csv',delimiter=',',skiprows=1)
    actual=np.loadtxt('audit/walk/cadence.csv',delimiter=',',skiprows=1)
    real=np.loadtxt('audit/old/cadence.csv',delimiter=',',skiprows=1)
    obs={row['view']:row for row in csv.DictReader(open('audit/archive.csv'))}
    assert len(walk)==len(actual)==len(real)==len(body)==1440
    checks=[['Operator height above support',f'{body[:,6].min():.2f}–{body[:,6].max():.2f} m','Every frame had a surface below it.'],['Clearance above camera',f'{body[:,7].min():.2f} m minimum','Vertical ray, not the shape of a shoulder rig.'],['Clearance around the path',f'{body[:,8].min():.2f} m minimum','12 directions at four heights on a fixed evaluation of the geometry.'],['Travel speed',f'{np.median(speed):.2f} m/s median, {speed.max():.2f} peak','The fastest angular change fell from 73.9 to 65.5°/s.'],['Moving shopper’s hand','54 mm before correction','The route and shopper were moved apart and nearby poses rechecked.'],['Neighbouring buildings','317 stair cores','137 supported links serve buildings that share access.']]
    print('Model QA',len(actual),np.max(actual[:,2]))
    covers=[v for v in second if len(v)<85]
    assert not covers
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kowloon Walled City: reconstruction audit</title>
    <style>/* capy:page */
    details{{margin:1em 0}}summary{{cursor:pointer;font-weight:600}}details p{{max-width:72ch}}
    </style></head><body><main class="page">
    <header class="doc-head"><p class="kicker">Blender production review</p><h1 class="title">Kowloon Walled City: reconstruction audit</h1>
    <p class="lede"><strong>No 4K release.</strong> All 12 intervals of the first film failed. Rebuilding the route in one 3D scene corrected the false depth, but the new motion tests still look computer-generated.</p></header>
    <section id="diagnosis"><h2>Why the image broke down</h2>
    <p>The first film moved between 13 image-based sets. At a distance a narrow range of viewpoints hid the problem. Up close, foreground rails, shop tools, hands and people needed different depths and independent movement. They shared surfaces instead. Moving the camera exposed missing sides and stretched textures, and a gesture could bend the bench itself.</p>
    <p>Every original interval scored below 9 in all seven categories. The opening scored 7.5 for photorealism but 1 for human movement. The biggest twelve changes in adjacent-frame brightness differences fall on the twelve edits. No frame was simply duplicated: camera movement was disguising stationary figures.</p>
    {tab(['Original seconds','Representative finding'],[[chrono(i),causes[i]] for i in range(12)])}
    </section>
    <section id="rebuild"><h2>What changed in the world</h2>
    <p>The new project uses one fixed 22.5 mm camera, one metre scale and a continuous {speed.sum()/24:.1f} m walk with no camera switches. It starts on a lower roof, about 8.4 m above the lane. Descending from the top of a 12-storey building would consume the minute before reaching the market. The roof is now enclosed by taller neighbours; it is not an aerial panorama.</p>
    {elevation()}
    {pair(sample(1,'Cloth and a rigged resident share the roof.'),sample(397,'Individual treads, handrails and a landing.'))}
    <p>The operator descends 48 steps past two furnished rooms. The ground lane opens into a radio workshop, a cookshop, a vegetable stall and a grocery, then narrows beneath a short roof before reaching the outer court. The district around this route contains 329 contextual tenements. The 3D geometry extends beyond the camera, but most off-route homes are not furnished or individually partitioned.</p>
    {pair(sample(503,'An occupied-looking room on the second turn.'),sample(847,'A cleared work area at the electronics counter.'))}
    <p>Five fictional adults have skeletal animation and separate props. Their shoes stay planted; nobody has a complete walking performance. The technician wipes a bench rather than repairing a circuit. A resident shakes a towel without actually pegging it. These are still authored, limited gestures. The four businesses do not constitute a convincing crowd.</p>
    {pair(sample(1007,'The cook stirs a fitted bowl.'),sample(1123,'The vendor handles greens above the tray.'))}
    <p>Cycles calculates light bounce and camera shutter blur. The rig has no stock bloom, full-frame neon pulse, overlaid steam or grading pass. Concrete, plaster, enamel, steel and wood have independent surface response. Damp marks are localized near drains. Skin, fabric and roughness still need work; the proof’s few samples also cause denoising instability.</p>
    {pair(sample(1277,'Covered exit approaching the court.'),sample(1440,'Looking up past the low hall.'))}
    <p class="caption">All figures here are diagnostic renders of the working file. They do not certify the motion or depict historical photography.</p>
    </section>
    <section id="geometry"><h2>Geometry and clearance tests</h2>
    {tab(['Check','Result','Scope'],checks)}
    <p>In a second test, Blender evaluated animated vertices 976 times across the residents’ five encounters. The closest moving mesh was 0.56 m from the operator horizontally, at torso height. Shoe minima stayed within about a millimetre of their nominal support levels. This confirms standing poses, not a walk cycle.</p>
    <p>The initial district audit found half-landings with just 1.17–1.49 m of headroom. Enlarging the opening raised the minimum measured turn clearance to 2.43 m. The lowest measured clearance above the surrounding stair treads was 2.10 m. The district-only test also reduced 15 blocked door centres and 26 unreachable stair approaches to zero using a 0.255 m radius. These are model tests, not a building-code certificate or proof of every possible route through the integrated scene.</p>
    <p>The first integration had a neighbour’s rail passing through a bunk, a crate covering a moving tray, double-stacked bowls and plants floating across the doorway. Enlarging the reserved footprint, clearing the worktops, matching hand and counter heights and grounding the props removed the large conflicts checked. There is still a small cloth contact at the worktop. We did not solve or verify full-body collision for every moving mesh on every frame.</p>
    <p>A separate inspection found two side staircases blocked by the slab above the market. Those openings were repaired after the motion test was launched. The updated project had 2.28 m minimum headroom over 1,102 tread and landing probes on those two stairs. The camera path and the adjacent lane were checked again. A short opening to the sky remains at the cross lane, before the last covered passage.</p>
    </section>
    <section id="scores"><h2>Blind reviews by five-second interval</h2>
    <p>Each pair reads <strong>original → rebuilt motion test</strong>, out of 10. Photo means photorealism. A missing or unobservable performance is not a pass. Nothing is averaged to qualify an interval.</p>
    {scores()}
    <p>The two timelines contain different actions at the same times. The first scores cover the original 4K file. The second are provisional judgments on 448 × 252 motion tests and selected higher-resolution views, not 4K scores. The proof uses three Cycles samples, reduced bounce limits and camera shutter blur. It cannot establish fine texture stability, contact accuracy or high-resolution temporal fidelity.</p>
    <p>Temporal consistency improved in {sum(float(newscore(i)[1])>float(oldscore(i)[1]) for i in range(12))} intervals. Photorealism did not improve across the whole film. In the opening interval it fell from 7.5 to 5.5. A real roof and a rigged actor hold together in motion, but the original photograph-like appearance is missing. The new lighting, geometry and movement need to work together at this closer distance.</p>
    <p>Separate reviewers inspected the intervals without a preferred verdict. Their notes follow. Original frame indices start at 0; the new Blender timeline starts at 1.</p>
    {evidence()}
    </section>
    <section id="comparison"><h2>The archival comparison</h2>
    <p>The moving reference was {ref(source['hovid'],'Suenn Ho’s walk, dated 20 November 1991 on the tape')}. It is late in the clearance period. It helps explain working distances, light and gestures, but does not establish 1989 occupancy. Its camera, lens and transfer are not a model for the precise optics of a professional late-1980s camera.</p>
    <p>Compare the {timed(8,'packing room at 0:08')}, {timed(95,'worker handling parts at 1:35')}, {timed(138,'dark turn at 2:18')}, {timed(338,'covered lane at 5:38')} and {timed(378,'pipes at 6:18')}. Median centre-crop brightness in the transfer was {float(obs['packing room']['luma_p50']):.0f} out of 255 in the packing room and {float(obs['low light']['luma_p50']):.0f} in the dark turn. That is a relative observation from video, not a lux reading. In the rebuilt lane the lights still fall too evenly and the shops look too arranged.</p>
    <p>Geometry references include {ref(source['map'],'Ho’s M+ route map')}, the {ref(source['sources'][3],'Japanese sectional survey')}, {ref(source['research'][1],'the City of Darkness architectural account')}, {ref(source['research'][2],'the account of pumps and rooftop tanks')} and {ref(source['research'][3],'Quiroga’s spatial analysis')}. Compare {ref(source['photos'],'Girard and Lambot’s prints')} 5–6 for cages, 7–9 for businesses, 11 for the staircase, 12–13 for roofs and 14–15 for lanes.</p>
    <p>The {ref(source['room'],'Lau et al. study, section 4')} reports flats of 280–450 square feet at 24 Tung Tau Tsuen Road, with kitchens and toilets. The fitted rooms here are about 14.35 m² each, approximately 154 square feet, and have no separate full bathroom. They depict compact domestic spaces, not verified replicas of those plans. The archive does not establish the individual addresses, stair alignments, family routines or complete internal service routes in this model.</p>
    </section>
    <section id="release"><h2>What the playback check proves</h2>
    <p>Both sequences were decoded in full. A clocked replay of their buffered frames processed 1,440 frames per sequence at 24 frames per second. The new test had {int((actual[1:,5]==0).sum())} identical adjacent pairs. During timed analysis {int((actual[:,2]>1/24).sum())} rebuilt frames and {int((real[:,2]>1/24).sum())} original frames ran more than one frame late. Separate optical-flow analysis covered consecutive frames, including interval boundaries.</p>
    <p><strong>This was computational playback analysis, not an uninterrupted human viewing.</strong> There was no perceptual sign-off at normal playback speed. Frame strips, test images and optical flow cannot certify convincing performance. The restored-documentary target still requires more natural faces and fabric, independent actions and crowd movement, historically supported interiors, and a full-resolution motion and playback review.</p>
    <p>The complete motion test predates the final side-stair, material and camera adjustments. After that review I changed the rail wear, variation in fabric and skin response, shop-light balance and turn speed. I rerendered three consecutive frames per five-second interval to spot-check these changes. Those short tests do not supersede the full review or constitute a new passing score.</p>
    <h3>Why more samples are not enough</h3>
    {picture('dailies/bench.png','Frame 1008. This 768 × 648 crop is from a 3840 × 2160 camera gate at 96 Cycles samples. It is not enlarged from a proxy.')}
    <p>Even at the intended sampling rate, the cook’s skin, neckline and apron still read as modeled surfaces. The crop alone took about 146 seconds on five CPU threads with other work running. No GPU was available. That measurement is not an estimate of total render time. Rendering 1,440 full-size frames would not repair the underlying performance or geometry.</p>
    </section>
    <footer>Working file: kowloon-south-walk.blend, Blender 4.3. The accompanying evidence archive contains the raw reviewer notes, measured path, timing records and asset credits. No archival footage is embedded.</footer></main></body></html>'''
if __name__=='__main__':
    (o/'kowloon-reconstruction-audit.html').write_text(report())

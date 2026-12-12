from pathlib import Path
import json,zipfile,csv,os,io,hashlib
import numpy as np
from audit_report import *
os.chdir(Path(__file__).resolve().parent)
text="""KOWLOON / Evidence and provenance

This is a production audit of a failed release gate. Nothing in this package is a finished film. The original and the current walk have different paths. Scores do not imply the same space at a given time. Read the HTML report for context and limitations.

original: First film. Every five-second interval was assigned to one independent reviewer. Frames 0–1439 on the originally delivered 24 fps timeline.
rebuilt: Additional independent reviewers, different from the first group. Diagnostic Cycles animation at 448×252 and 24 fps. Frames 1–1440 when discussing Blender, 0–1439 for analysis CSVs. The subsequent off-axis market stair openings were checked separately.
temporal: Grayscale arithmetic and flow computed on a 448×252 grid. Flow magnitudes are pixels per pair. Warp error is frame difference after estimating dense local flow; occlusions, blur and camera turns also affect it. The wall column includes analysis runtime, not evidence of real-time viewing. 
cadence: Buffered, clock-paced replay analysis. The intended period is 1/24 second. No human continuous visual playback is certified.
body: Camera path and sampled distances in metres, Blender axes; Euler angles in radians. The 3.2 m value is the range cap. One row per frame. Projection set IDs in the initial notes concern the earlier film only.
poses: Evaluation of resident meshes around the closest approaches. Sole offsets are calculated against nominal floor levels, not foot pressure or contact-solver data.
archive: Measurements of 12 selected intervals of the circulating 1991 video. Center crops exclude most overlays; readings are encoded image values, not linear lux or colorimetry. The motion is sampled every four reference frames and divided by crop width to yield a rough percent per second. Do not infer camera speed from this. 
geometry: Evidence from staged Blender builds. The district-only checks are not a whole-city occupancy test. All numerical counts are about the model rather than the demolished city.
sources: URLs and CC0 material and character credits. Archival material is linked, not redistributed.
"""
def pack():
    files=[('original','audit/blind.json'),('rebuilt','audit/motion.json'),('geometry','rechecked.log'),('geometry','audit/body.csv'),('geometry','audit/poses.csv'),('geometry','contacts.log'),('geometry','audit/sidestairs.log'),('geometry','outer/district/ground.log'),('geometry','outer/district/clearance.log'),('sources','library/residents.md'),('sources','audit/sources.json'),('sources','audit/archive.csv')]
    files.extend([('geometry','audit/working.log'),('geometry','audit/tested-path.csv'),('geometry','audit/spatial-reviews.json')])
    for original,kind in [('original','old'),('rebuilt','walk')]:
        for suffix in ['temporal.csv','cadence.csv']:
            files.append((original,'audit/'+kind+'/'+suffix))
    data=json.loads(Path('materials/index.json').read_text())
    labels=sorted({p.name[:-len('_Diffuse.jpg')] for p in Path('materials').glob('*_Diffuse.jpg')})
    meta=[f'{key} — {", ".join(data[key]["authors"])} — https://polyhaven.com/a/{key}' for key in labels]
    with zipfile.ZipFile('delivery/kowloon-audit-data.zip','w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        z.writestr('README.txt',text)
        z.writestr('sources/polyhaven.txt','Material reference set / CC0 — https://polyhaven.com/license\n'+'\n'.join(meta))
        for folder,p in files:
            if p.endswith('.json'):z.writestr(folder+'/'+Path(p).name,json.dumps(json.load(open(p)),ensure_ascii=False,indent=2))
            else:z.write(p,folder+'/'+Path(p).name)
        z.writestr('geometry/scene.sha256',hashlib.sha256(Path('delivery/kowloon-south-walk.blend').read_bytes()).hexdigest()+'  kowloon-south-walk.blend\n')
        out=io.StringIO()
        wr=csv.writer(out)
        wr.writerow(['stage','start_second','end_second','photorealism','temporal','architecture','material','human','light','camera','decision'])
        for i in range(12):
            for stage,v in [('original',oldscore(i)),('rebuilt',newscore(i))]:
                assert len(v)==7 and any(x.upper()=='N/A' or float(x)<9 for x in v)
                wr.writerow([stage,i*5,(i+1)*5,*v,'fail'])
        z.writestr('reviews.csv',out.getvalue())
if __name__=='__main__':pack()

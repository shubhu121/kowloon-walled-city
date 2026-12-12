import sys
from pathlib import Path
from PIL import Image,ImageDraw
path=Path('dailies')/sys.argv[1]
fs=sorted(path.glob('*.jpg'))
W=int(sys.argv[2]) if len(sys.argv)>2 else 416
H=round(W*9/16)
columns=max(1,min(4,1450//W))
out=Image.new('RGB',(columns*W,(H+15)*((len(fs)+columns-1)//columns)))
dr=ImageDraw.Draw(out)
for i,p in enumerate(fs):
    x=i%columns*W;y=i//columns*(H+15)
    out.paste(Image.open(p).resize((W-1,H)),(x,y))
    dr.text((x+4,y+H),str(round((int(p.stem)-1)/24,2)))
out.save(path.name+'.jpg',quality=92)

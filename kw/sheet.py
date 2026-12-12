from pathlib import Path
import cv2 as cv
import numpy as np
import sys
from blocking import dur
def rows(i):
    pp=[Path('frames')/f'{i:02d}-{j:03d}.jpg' for j in [0,dur[i]//2,dur[i]-1]]
    def load(p):
        a=cv.imread(str(p))
        print(p.name,(a[:,:,1]<=6).mean().round(3))
        return cv.resize(a,(512,288),interpolation=cv.INTER_AREA)
    return np.hstack([load(p) for p in pp])
for i in [1,5,9,13]:
    if len(sys.argv)>1 and str(i) not in sys.argv:continue
    cv.imwrite(f'grid{i}.jpg',np.vstack([rows(j) for j in range(i,min(i+4,14))]),[cv.IMWRITE_JPEG_QUALITY,94])

from pathlib import Path
import os
import numpy as np
import onnxruntime as ort
import cv2

os.chdir(Path(__file__).parent)
cv2.setNumThreads(4)
opt = ort.SessionOptions()
opt.intra_op_num_threads = 12
net = ort.InferenceSession('depth/model.onnx',opt)
out = []
for i in range(1,14):
    bgr = cv2.imread(f'plates/{i}.jpg')
    rgb = cv2.resize(bgr,(1120,630),interpolation=cv2.INTER_AREA)[:,:,::-1]
    if not Path(f'depth/{i}.npy').exists():
        t = ((rgb / 255. - [.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1).astype('f')
        z = net.run(None,{'pixel_values':t[None]})[0][0]
        z = cv2.bilateralFilter(z,9,.03*np.std(z),3)
        np.save(f'depth/{i}.npy',z)
    z = np.load(f'depth/{i}.npy')
    print(i,bgr.shape, np.percentile(z,[0,1,10,50,90,99,100]), flush=True)
    preview = cv2.resize(((z-z.min())/(z.max()-z.min())*255).astype('uint8'),(352,198))
    out.append(cv2.cvtColor(preview,cv2.COLOR_GRAY2BGR))
while len(out)%3: out.append(out[-1]*0)
cv2.imwrite('depth.jpg',np.vstack([np.hstack(out[i:i+3]) for i in range(0,len(out),3)]))

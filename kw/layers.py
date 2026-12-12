import os
from pathlib import Path
import cv2 as cv
import numpy as np
import onnxruntime as ort

os.chdir(Path(__file__).parent)
cv.setNumThreads(6)
subjects={
2:[
[599,473,628,382,638,380,637,366,648,350,659,352,672,361,688,363,707,353,710,338,727,342,744,358,776,403,810,443,819,430,821,399,829,391,872,379,897,386,903,401,914,434,914,469,895,486,901,519,894,604,889,655,903,696,894,755,904,887,901,963,894,966,899,993,881,1005,873,1009,875,1026,839,1043,793,1045,771,1036,778,1023,803,1019,823,1007,824,996,812,990,790,886,792,827,778,757,776,707,766,698,778,576,775,521,736,495,744,594,706,622,655,632,627,620,629,488,607,496],
[748,407,752,463,795,477,803,472]],
7:[
[1269,481,1288,456,1327,429,1376,427,1406,449,1422,481,1422,527,1462,556,1516,576,1540,612,1553,671,1564,742,1571,857,1566,909,1562,936,1554,958,1484,987,1426,1000,1337,1064,1308,1125,1189,1125,1211,1015,1265,947,1365,863,1371,836,1324,802,1259,777,1210,767,1197,746,1200,716,1220,710,1245,711,1210,695,1186,730,1180,730,1202,684,1203,666,1220,650,1230,649,1240,632,1252,638,1243,653,1260,665,1276,684,1355,699,1373,641,1373,608,1349,607,1317,592,1302,574,1288,568,1294,551,1281,544,1289,533,1276,521]],
8:[[1015,566,1020,556,1033,555,1035,568,1043,574,1049,601,1044,606,1039,598,1038,618,1034,640,1023,640,1017,605,1014,600,1010,598,1013,579]],
9:[[914,665,921,648,915,611,925,580,944,553,942,533,948,517,966,515,979,524,978,545,974,554,993,563,1004,583,1002,613,993,637,989,640,987,721,978,770,984,810,976,820,968,819,965,810,948,808,936,755,928,688,924,706,941,740,938,754,926,759,906,756,894,746,900,704,911,683]],
10:[
[580,939,585,839,601,782,589,758,586,693,580,603,575,509,579,456,608,403,684,360,709,333,721,311,715,253,729,202,758,170,797,153,840,151,875,163,911,201,917,243,909,260,905,297,888,320,879,350,866,383,848,406,824,399,799,389,788,414,816,448,840,536,906,494,944,458,917,456,917,446,946,447,925,441,925,433,971,439,1028,422,1037,439,1046,444,1050,452,1116,460,1147,447,1168,447,1199,466,1201,526,1192,571,1195,610,1203,696,1187,713,1104,713,1107,668,1110,618,1103,532,1103,475,1047,466,1042,495,1011,524,969,541,949,544,853,602,828,611,857,623,906,627,955,613,988,619,1014,634,1027,651,1041,660,1045,683,1019,690,975,694,944,689,931,679,870,688,826,691,836,743,848,777,853,881,846,987,722,987,645,985,633,946]],
11:[[863,716,875,688,871,665,867,654,867,637,879,621,882,605,893,602,903,610,901,622,911,629,920,651,918,678,922,717,916,722,905,717,905,739,899,753,878,751,878,720]],
12:[[1073,673,1076,664,1090,664,1098,673,1107,689,1109,718,1112,732,1119,753,1119,764,1104,765,1111,773,1104,785,1097,783,1093,769,1091,787,1075,788,1078,782,1085,781,1081,745,1081,715,1072,730,1067,733,1065,725,1079,696,1084,688,1077,684]]
}

def build(i,polys,model):
    im=cv.imread(f'plates/{i}.jpg')
    H,W=im.shape[:2]
    s=W/2000
    mask=np.zeros((H,W),np.uint8)
    cv.fillPoly(mask,[np.rint(np.array(p).reshape(-1,2)*s).astype('i') for p in polys],255)
    x,y,w,h=cv.boundingRect(mask)
    r=10 if i in (2,7,9,10) else 4
    pad=24
    L,T,R,B=max(0,x-pad),max(0,y-pad),min(W,x+w+pad),min(H,y+h+pad)
    region=np.s_[T:B,L:R]
    maskpart=mask[region]
    sil=maskpart.copy()
    if i in [2,7,10,9]:
        kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(2*r+1,2*r+1))
        trimap=np.where(maskpart>0,3,2).astype('uint8')
        trimap[cv.dilate(maskpart,kernel)==0]=0
        trimap[cv.erode(maskpart,kernel)>0]=1
        cv.grabCut(im[region],trimap,None,None,None,3,cv.GC_INIT_WITH_MASK)
        sil=np.uint8((trimap%2)*255)
        sil=cv.morphologyEx(sil,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
        if i==10:
            sil[round(470*s)-T:round(707*s)-T,round(1090*s)-L:]=maskpart[round(470*s)-T:round(707*s)-T,round(1090*s)-L:]
    alpha=cv.GaussianBlur(sil,(9,9),1.55)
    rgba=np.dstack([im[region],alpha])
    rgba[alpha==0,:3]=0
    cv.imwrite(f'plates/person{i}.png',rgba)
    np.save(f'depth/bounds{i}.npy',[L,T,R,B,W,H])
    mask[region]=cv.dilate(sil,np.ones((r*2+5,r*2+5),np.uint8))
    size=min(W,max(int(1.8*max(w,h)),500))
    X=min(max((L+R)//2-size//2,0),W-size)
    Y=min(max((T+B)//2-size//2,0),max(H-size,0))
    seg=np.s_[Y:Y+size,X:X+size]
    crop=im[seg]
    small=cv.resize(crop,(512,512),interpolation=cv.INTER_AREA)
    damage=cv.resize(mask[seg],(512,512),interpolation=cv.INTER_AREA)
    damage=cv.dilate(damage,np.ones((5,5),np.uint8))
    inp=np.float32(small[:,:,::-1].transpose(2,0,1)[None])/255.
    fill=model.run(None,{'image':inp,'mask':np.float32(damage[None,None]>0)})[0][0]
    fill=np.clip(fill.transpose(1,2,0)[:,:,::-1],0,255).astype('uint8')
    bg=cv.resize(fill,(crop.shape[1],crop.shape[0]),interpolation=cv.INTER_CUBIC)
    k=cv.GaussianBlur(mask[seg],(11,11),1.5).astype('f')[:,:,None]/255
    im[seg]=np.clip((1-k)*crop+bg*k,0,255)
    cv.imwrite(f'plates/set{i}.jpg',im,[cv.IMWRITE_JPEG_QUALITY,97])
    mask=cv.resize(mask,(1120,630),interpolation=cv.INTER_AREA)
    cv.imwrite(f'depth/mask{i}.png',mask)
    fg=rgba[:,:,:3].copy()
    fg[alpha<128]=[145,90,32]
    preview=np.hstack([fg,im[region]])
    preview=cv.resize(preview,(round(preview.shape[1]*440/preview.shape[0]),440),interpolation=cv.INTER_AREA)
    cv.imwrite(f'depth/puppet{i}.jpg',preview)
    print(i,(x,y,w,h),flush=True)

if __name__=='__main__':
    model=ort.InferenceSession('depth/lama.onnx')
    for i,p in subjects.items():build(i,p,model)

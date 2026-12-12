import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance

seed=np.random.default_rng(1898)
N=1024
def noise(x,y=None):
    if not y:y=x
    return np.asarray(Image.fromarray(seed.standard_normal((y,x),dtype='f')).resize((N,N),Image.Resampling.BICUBIC))
def store(name,arr):
    Image.fromarray(np.clip(arr,0,255).astype('uint8')).save(name+'.jpg',quality=94)
fb=sum(noise(x)*w for x,w in [(6,15),(23,11),(45,13),(120,12),(310,11),(860,8)])
sludge=noise(23,9)*.65+noise(80,15)*.4+noise(100,100)*.12
sludge=np.clip((sludge-.35)*1.2,0,1)
paint=np.minimum(240,214+fb*.63-50*sludge+noise(528,102)*6)
surface=paint-67*np.clip((noise(40,11)+noise(113,54)*.57+noise(220)*.4+noise(900)*.29-1.1)*3,0,1)
store('patina',np.stack((surface+sludge*4,surface,surface-sludge*9),-1))
store('cement',np.minimum(238,177+fb+noise(200,40)*5-38*sludge))
Y,X=np.mgrid[0:N,0:N]
cor=np.sin(np.pi*2*X/32)
oxide=np.clip((noise(75,11)*.3+fb/51+noise(520)*.2-.35)*3,0,1)
m=184+cor*30+fb*.45+noise(100,5)*8
store('zinc',np.stack([m-oxide*45,m-oxide*88,m-oxide*109],-1))
s=512
atlas=Image.new('RGB',(s*8,s*8))
def paste(i,im):
    atlas.paste(im.resize((s,s),Image.Resampling.LANCZOS),((i%8)*s,(i//8)*s))
def ref(index):
    return Image.open(Path(__file__).resolve().parents[3]/'kw'/'plates'/f'{index}.jpg').convert('RGB')
def quad(i,points,bright=1):
    coords=[]
    for p in [0,3,2,1]:
        coords+=list(np.asarray(points[p*2:p*2+2])*2.72)
    tex=src.transform((s,s),Image.Transform.QUAD,coords,Image.Resampling.BICUBIC)
    paste(i,ImageEnhance.Brightness(tex).enhance(bright))
src=ref(4)
quad(0,[54,0,252,20,260,162,54,123])
quad(1,[50,418,260,420,260,659,51,673])
quad(2,[1410,466,1737,448,1737,648,1410,631])
quad(3,[1792,95,1996,42,1997,223,1790,252])
quad(4,[57,970,258,917,263,1105,57,1124])
quad(5,[1795,449,1999,438,1999,654,1793,647])
quad(6,[1807,885,1998,923,1999,1089,1804,1032])
quad(7,[959,464,1122,482,1122,612,964,643])
quad(8,[1372,834,1741,867,1741,1034,1370,968])
quad(9,[847,498,924,506,921,607,845,606])
quad(10,[49,482,256,483,255,663,46,674],1.4)
quad(11,[960,166,1148,214,1148,316,959,301],.72)
quad(12,[386,25,748,72,746,316,379,286])
quad(13,[366,416,779,421,791,707,366,768])
quad(14,[1387,113,1734,22,1737,219,1385,285])
quad(15,[1397,460,1730,448,1730,640,1394,633])
quad(16,[1368,813,1730,866,1728,1030,1368,986])
quad(17,[457,478,767,469,770,684,454,709])
src=ref(3)
quad(18,[471,322,636,264,628,421,481,533],1.2)
quad(19,[1342,230,1554,304,1540,548,1320,412],1.15)
quad(20,[1588,433,1727,525,1708,758,1585,678],1.35)
quad(21,[503,605,605,528,620,752,529,799],1.4)
src=ref(1)
quad(22,[22,653,276,593,276,707,90,772])
quad(23,[351,222,570,220,562,333,360,357])
quad(24,[784,523,943,576,936,674,798,630])
quad(25,[1190,445,1383,457,1376,561,1181,533])
quad(26,[1525,347,1735,367,1736,454,1527,438])
quad(27,[1191,480,1348,494,1333,584,1180,556])
src=ref(13)
quad(28,[1197,890,1286,883,1283,1000,1198,1002],1.5)
quad(29,[1402,880,1474,865,1477,1002,1405,1007],1.6)
quad(30,[691,859,793,862,798,991,689,992],1.7)
quad(31,[1625,840,1761,819,1762,1001,1633,989],1.6)
signs='永興茶餐廳 成記牙科 新光理髮 美華冰室 昌記士多 鴻發五金 德成藥房 廣東麵家 九龍牙醫 益民辦館 金城餅家 聯合製衣 華生電器 榮興燒臘 和記魚蛋 光明印刷 永昌水電 裕興糧油 美都髮廊 同仁中醫 富華皮革 文記麵包 肇記雜貨 鴻利塑膠'.split()
colours=[('#f3dfb7','#a1190c'),('#891912','#eddcab'),('#134c4c','#e5d7b8'),('#dec48a','#19242a'),('#e8e0c6','#2d383c'),('#a83c21','#f9e4a1')]
for i,name in enumerate(signs):
    bg,fg=colours[(i*7+i//3)%6]
    im=Image.new('RGB',(1110,300),bg)
    d=ImageDraw.Draw(im)
    d.rectangle((13,13,1097,287),outline=fg,width=5)
    font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc' if i%3 else '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',int(928/len(name)),index=4)
    for j,c in enumerate(name): d.text((95+(j+.5)*924/len(name),131),c,font=font,anchor='mm',fill=fg)
    paste(i+32,im)
for i,tint in enumerate(((.83,.9,.84),(.36,.52,.52),(.62,.55,.49),(.47,.48,.46))):
    arr=166+fb*.65+noise(107,42)*4+np.sin(np.pi*2*Y/39)*21
    arr[Y%39<4]*=.4
    paste(56+i,Image.fromarray(np.clip(arr[:,:,None]*np.array(tint),0,255).astype('uint8')))
for i in range(60,64):
    arr=np.zeros((512,512,3),dtype='uint8')
    arr[:]=[123,119,104]
    arr[20:-18,20:490,:]=[55,58,56]
    arr[32:492:12,30:486,:]=[170,167,148]
    arr[:,357:364,:]=[120,120,112]
    arr[:,364:,:]=[185,181,161]
    paste(i,Image.fromarray(arr))
atlas.save('atlas.jpg',quality=95)
atlas.thumbnail((1000,1000))
atlas.save('thumb.jpg')

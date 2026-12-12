from PIL import Image
import os
os.chdir(os.path.dirname(__file__))
images=[Image.open('KWC_'+shop+'.png').convert('RGB') for shop in ['Radio','Noodles','Produce','Grocery']]
w,h=images[0].size
assert w==952 and all(im.size==(w,h) for im in images)
canvas=Image.new('RGB',(w*2+6,h*2+6),(24,24,21))
for i,im in enumerate(images):
 canvas.paste(im,((i%2)*(w+6),(i//2)*(h+6)))
canvas.save('shops-proof.jpg',quality=95,subsampling=0)

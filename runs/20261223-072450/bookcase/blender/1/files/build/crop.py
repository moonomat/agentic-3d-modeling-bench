import sys
from PIL import Image
# out, then file x0 y0 x1 y1 scale ...
out=sys.argv[1]; a=sys.argv[2:]; ims=[]
for i in range(0,len(a),6):
    f,x0,y0,x1,y1,s=a[i],*map(float,a[i+1:i+6])
    im=Image.open(f'/work/input/catalogue/{f}.jpg').convert('RGB').crop((int(x0),int(y0),int(x1),int(y1)))
    ims.append(im.resize((int(im.width*s),int(im.height*s)),3))
W=sum(i.width+8 for i in ims);H=max(i.height for i in ims)
o=Image.new('RGB',(W,H),(255,0,255));x=0
for i in ims:o.paste(i,(x,0));x+=i.width+8
o.save(out);print(o.size)

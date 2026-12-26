import sys
from PIL import Image
# view render out [crop]  -> photo | render | blend
k,rn,out=sys.argv[1:4];cr=list(map(float,sys.argv[4:8]))
a=Image.open(rn).convert('RGB');p=Image.open(f'/work/input/catalogue/{k}.jpg').convert('RGB')
if cr:
    z=p.height/2000;p=p.crop([int(c*z) for c in cr])
p=p.resize(a.size);o=Image.new('RGB',(a.width*3+16,a.height),(255,0,255))
for i,m in enumerate((p,a,Image.blend(p,a,.5))):o.paste(m,(i*(a.width+8),0))
o.save(out)

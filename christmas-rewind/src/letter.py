"""Gold-leaf lettering for the bauble: signed distance field of the greeting."""
import sys,struct,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt
font,out=sys.argv[1:3];S=2;W,H=2300*S,1380*S
im=Image.new('L',(W,H));d=ImageDraw.Draw(im)
f1=ImageFont.truetype(font,560*S)
for t,y in(('Merry',.335),('Christmas',.655)):
    d.text((W/2,H*y),t,font=f1,fill=255,anchor='mm',stroke_width=3*S)
def star(cx,cy,r):
    p=[]
    for k in range(8):
        a=np.pi*k/4-np.pi/2;q=r if k%2==0 else r*.26
        p.append((cx+np.cos(a)*q,cy+np.sin(a)*q))
    d.polygon(p,fill=255)
star(W*.5,H*.905,74*S);star(W*.5-185*S,H*.905,44*S);star(W*.5+185*S,H*.905,44*S)
a=np.asarray(im)>127;sd=(edt(a)-edt(~a))/S
sd=np.asarray(Image.fromarray(sd.astype('f4')).resize((W//S,H//S),Image.BOX))
v=np.clip(.5+sd/24,0,1);v=(v*255).astype('u1')
open(out,'wb').write(struct.pack('ii',W//S,H//S)+v.tobytes());Image.fromarray(v).save(out+'.png')

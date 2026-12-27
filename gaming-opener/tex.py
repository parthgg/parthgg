from PIL import Image,ImageDraw
import random,math
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';random.seed(4)
im=Image.new('RGB',(144,92),'#1b1464');d=ImageDraw.Draw(im)
for i,c in enumerate(('#1b1464','#3a1c8c','#7a26a0','#e0408a','#ff7a3c')):d.rectangle((0,i*13,144,92),fill=c)
d.ellipse((92,24,122,54),fill='#ffe07a')
for x in range(144):
    h=int(12+7*math.sin(x/11)+4*math.sin(x/5));d.line((x,72-h,x,92),fill='#2a1470')
for _ in range(26):d.point((random.randrange(144),random.randrange(30)),fill='#fff0d6')
for x in range(0,144,8):d.rectangle((x,76,x+6,82),fill='#1fe0b0');d.rectangle((x,84,x+6,91),fill='#0f8a80')
for x in(56,64,72,80):d.rectangle((x,52,x+6,57),fill='#ff4a0d')
for x in(57,67,77):d.rectangle((x,41,x+4,47),fill='#ffc414')
B=['..MMMM..','.MMMMMM.','.MKMMKM.','.MMMMMM.','..CCCC..','.CCCCCC.','..C..C..','.KK..KK.']
for y,r in enumerate(B):
    for x,c in enumerate(r):
        if c!='.':d.rectangle((24+x*2,60+y*2,25+x*2,61+y*2),fill={'M':'#fff0d6','K':'#0a0e2c','C':'#ff4a0d'}[c])
for i in range(3):d.rectangle((5+i*8,5,10+i*8,10),fill='#ff4a0d')
im.save(S+'screen.png')
W,H=1024,128
def strip(n,bg,fn):
    im=Image.new('RGB',(W,H),bg);fn(ImageDraw.Draw(im));im.save(S+n)
def chk(d):
    for x in range(64):
        for y in range(8):
            if (x+y)%2:d.rectangle((x*16,y*16,x*16+15,y*16+15),fill='#0a0e2c')
strip('chk.png','#fff0d6',chk)
def road(d):
    d.rectangle((0,6,W,10),fill='#fff0d6');d.rectangle((0,117,W,121),fill='#fff0d6')
    for x in range(0,W,40):d.rectangle((x,61,x+22,66),fill='#ffc414')
strip('road.png','#101a6e',road)
strip('stripe.png','#1a34e0',lambda d:[d.rectangle((0,y,W,y+1),fill='#fff0d6') for y in range(8,128,14)])
def arr(d):
    for x in range(0,W,48):d.polygon([(x,34),(x+14,34),(x+34,64),(x+14,94),(x,94),(x+20,64)],fill='#ff6a1a')
strip('arrow.png','#ffc414',arr)
def dots(d):
    for x in range(8,W,18):
        for y in range(10,128,18):d.rectangle((x,y,x+3,y+3),fill='#ffd9b0')
strip('dots.png','#f03c06',dots)

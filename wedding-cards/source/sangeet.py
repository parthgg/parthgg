from motif import *
import sys;S=float(sys.argv[1]);A=Art(1575,2175,S,23,'#f7ead8')
A.field([(0,'#232f55'),(.2,'#31426b'),(.42,'#5a5f8d'),(.58,'#9a7a9c'),(.67,'#d79d9c'),(.735,'#f3c9a4'),(.745,'#e6b3a0'),(.82,'#8d7b9d'),(.93,'#46557f'),(1,'#2c3b63')],.05)
R=A.R;c=787
for x,y,a,b in((250,1230,420,70),(1300,1150,460,80),(900,1330,520,55),(1420,620,300,50),(140,760,300,55)):A.bloom(x,y,a,b,'#f0c2b4',.3)
for _ in range(210):
    x,y=R.random()*1575,R.random()*1200
    if R.random()>y/1300:A.dot(x,y,.9+R.random()**3*3.2,'#fbe9bf',.45+.5*R.random(),wob=.1,edge=0)
A.bloom(c,645,720,720,'#f6dcc0',.42)
A.wash([ell(c,645,395,395,0,200)],'#fdf3df','#f3dcc0',g=((c-200,400),(c+300,1050)),edge=.22,ew=26,wob=.4,mott=.2,blend=.5)
for x,y,r in((c+230,475,70),(c-270,755,80),(c+210,835,60)):A.bloom(x,y,r*1.6,r,'#ecd2bd',.3)
A.gold(ell(c,645,416,416,0,200),2.4,closed=True)
for i in range(72):
    t=i*math.pi/36;A.dot(c+432*math.cos(t),645+432*math.sin(t),3.4 if i%2 else 5.5,'#e2bf78',wob=.1)
# far hills, palace, water
hills(A,1590,130,'#a586a6','#d9a9a5',2.,bot=1622);hills(A,1610,80,'#7e739b','#b18fa4',4.4,bot=1622)
st=dict(hi='#fbe6d2',sh='#c98f98',ln='#7a4b68',ac='#c07c88',gl='#ffcf83')
for x,h in((250,210),(330,150),(1325,210),(1245,150),(395,120),(1180,120)):cypress(A,x,1620,h,h*.26,('#3f5b70','#6d8a8c'))
for d in(-1,1):
    pavilion(A,c+d*410,1622,190,120,st,3,1);pavilion(A,c+d*235,1622,230,165,st,4,3)
T=pavilion(A,c,1622,330,150,st,5,0);pavilion(A,c,T+8,240,96,st,3,3)
for d in(-1,1):palm(A,c+d*560,1628,300,d*30,.9,('#3f6573','#7f9c93'),('#8d6b78','#55405f'))
# mirrored reflection
y0=int(1622*S);n=int(300*S);ref=A.img[y0-n:y0][::-1].copy();ref=cv2.GaussianBlur(ref,(0,0),sigmaX=5*S,sigmaY=3*S);f=(np.linspace(.62,0,n,dtype=np.float32)[:,None,None]);A.img[y0:y0+n]=A.img[y0:y0+n]*(1-f)+ref*np.array([.86,.84,.95],np.float32)*f
ripples(A,1632,1960,'#f9dfc4',90,.42);ripples(A,1660,1960,'#3b4672',50,.35)
for x,y,r in((930,1760,60),(1120,1800,80),(780,1850,86),(1010,1900,105),(1290,1860,92),(620,1770,58),(1480,1770,60)):
    pad(A,x,y,r,r*.3,'#7fa39a','#3c6474','#c9dcc4');
    if r>70:lotus(A,x+6,y+4,r*.68,DUSK)
for x,y,s in((700,1735,20),(1050,1725,20),(1210,1745,24),(860,1800,30)):diya(A,x,y,s)
# terrace
y=1975;A.wash([rect(-20,y,1595,2200)],'#e9c7bc','#a9728a',g=((0,y),(0,2175)),edge=.3,ew=8);A.wash([rect(-20,y-26,1595,y+14)],'#fbe6d6','#d9a7a4',g=((0,y-26),(0,y+14)),edge=.5);A.gold([(-10,y+18),(c,y+18),(1585,y+18)],3)
for i in range(16):
    X=50+i*98.5;D=archdoor(X,y+38,2200,39,46,3);A.wash([D],'#4a4776','#2b3560',g=((X,y+30),(X,2175)),edge=.3);A.gold(D,2.2,closed=True);lotus(A,X,y+150,34,DUSK)
# tabla & diyas
A.bloom(1240,1962,330,28,'#5a3355',.5);tabla(A,1345,1962,250,('#b05a50','#6d2a46'),.5,.42,.8);tabla(A,1130,1962,215,('#3f7f8d','#274a72'),.42,.36,.98)
for x,s in((985,52),(1500,50)):diya(A,x,1962,s)
for x,z in((1232,30),(1262,24),(1040,24)):marigold(A,x,1957-z*.3,z,ORANGE,.8)
# peacock
peacock(A,352,1952,455,-1,(56,66),10)
# frame
cl=A.fullmask([rect(-10,-10,1585,2185),archdoor(c,58,2400,690,560,5)]);yy=np.linspace(0,A.h,A.H)[:,None];cl=cl*np.clip((1150-yy)/260,0,1).astype(np.float32)
A.wash([rect(-10,-10,1585,1400)],'#2b2a52','#51365f',g=((0,0),(0,1200)),edge=0,clip=cl,mott=.5)
jaal(A,cl,'#c79d63','',gold='#c79d63',st=118,lp=dict(b='#a8708c',t='#7a4a78',bt='#69406f',ln='#d3a86c',s='#6a6f8a'),sc=.25,off=(20,10))
def arc(a,h,top):
    P=archdoor(c,top,1400,a,h,5);return P
fd=np.clip((1150-yy)/260,0,1).astype(np.float32)*np.ones((1,A.W),np.float32)
A.gold(arc(690,560,58)[1:],8,clip=fd);A.gold(arc(672,548,80)[1:],2.2,clip=fd)
for d in(-1,1):
    for x,y,s in((640,430,118),(528,300,88),(432,200,64)):lantern(A,c+d*x,0,y,s,('#fbdc97','#c9606b') if x!=528 else ('#fbe6ad','#3f8791'))
    for x,y1,r in((716,900,15),(586,330,13),(480,250,12)):strand(A,c+d*x,0,y1,r,9,end='lotus',p=DUSK)
for _ in range(60):
    x,y=R.random()*1575,1250+R.random()*650;A.bloom(x,y,9,9,'#ffe2a0',.8) if S<2 or 1 else 0
A.save(sys.argv[2])

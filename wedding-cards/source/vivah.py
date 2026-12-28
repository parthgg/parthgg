from motif import *
import sys;S=float(sys.argv[1]);A=Art(1575,2175,S,37,'#fdf6ea')
A.field([(0,'#fbeee0'),(.4,'#fdf6ea'),(.58,'#fcebdb'),(.70,'#f4cdb9'),(.76,'#dfe0c4'),(1,'#a9c2b0')],.08)
R=A.R;c=787
A.bloom(c,850,560,640,'#fffaf1',.7)
for x,y,a,b in((420,1290,330,40),(1130,1240,340,44),(800,1370,460,36)):A.bloom(x,y,a,b,'#eebfb4',.42)
hills(A,1530,150,'#c9cdbb','#e9d5c2',1.2,bot=1640);hills(A,1570,100,'#a9b89f','#cfd3b4',3.6,bot=1660)
st=dict(hi='#fff3e6',sh='#e3b7a4',ln='#a2675c',ac='#d08c82',gl='#efc08a')
for d in(-1,1):
    cypress(A,c+d*330,1625,230,62);cypress(A,c+d*395,1630,180,52);tree(A,c+d*480,1640,250,200,fl='#e8a79f',n=200);palm(A,c+d*405,1640,370,d*38,.86)
for d in(-1,1):pavilion(A,c+d*195,1625,170,120,st,3,1)
T=pavilion(A,c,1628,300,165,st,3,0,plinth=.1);pavilion(A,c,T+8,210,92,st,3,3)
# lawn + pond
hills(A,1650,34,'#a9bb8c','#c5cd9f',2.2,bot=1790)
for _ in range(90):tuft(A,R.random()*1575,1650+R.random()*60,20,4)
x=np.linspace(-20,1595,90);v=1712+16*np.sin(x/130)+10*np.sin(x/57);v+=np.abs(x-c)/c*88
A.wash([np.vstack([np.c_[x,v],[(1600,2200),(-20,2200)]])],'#cfe0d2','#6f9d97',g=((0,1700),(0,2175)),edge=.5,ew=12,wob=2,mott=.42)
ripples(A,1760,2175,'#f7f3df',80,.5);ripples(A,1760,2175,'#5c8a86',40,.3)
swan(A,c-88,1812,96,-1);swan(A,c+88,1812,96,1)
for sx in(-88,88):ripples(A,1808,1826,'#fffaf0',0)
# cows
for d in(-1,1):
    A.bloom(c+d*432,1822,190,22,'#5f7a58',.55);cow(A,c+d*432,1824,330,-d);
    for q in range(9):tuft(A,c+d*(300+q*34),1832,30,6)
# foreground lotus
for x,y,r in((c-260,1935,100),(c+250,1940,104),(c-60,1905,72),(c+90,1960,96),(c-150,2050,140),(c+190,2075,150),(c-420,2020,150),(c+430,2030,150),(c-620,1960,120),(c+630,1955,120),(c-640,2110,170),(c+640,2110,170),(c,2150,150)):pad(A,x,y,r,r*.32)
def stem(x,y,y1):A.line(cr([(x,y1),(x-8,(y+y1)/2),(x,y)],n=8),7,'#7f9a72',1,.1)
for x,y,s,p in((c-255,1925,88,BLUSH),(c+262,1928,88,BLUSH),(c-420,1990,130,PINK),(c+425,1995,130,PINK),(c-140,2040,122,PINK),(c+165,2060,126,PINK),(c-640,2085,165,PINK),(c+640,2085,165,PINK),(c+10,2150,150,BLUSH),(c-400,2170,150,BLUSH),(c+405,2170,150,BLUSH)):
    if s<130 or 1:lotus(A,x,y,s,p)
for x,y,s,y1,r in((c-520,1925,84,2050,-8),(c+520,1925,84,2050,8),(c-265,2040,80,2130,-6),(c+290,2050,80,2140,6),(c+40,1985,62,2060,4)):stem(x,y,y1);bud(A,x,y,s,PINK,r)
# frame
D=archdoor(c,96,2400,610,540,4);yy=np.linspace(0,A.h,A.H)[:,None];fd=np.clip((1790-yy)/210,0,1).astype(np.float32)*np.ones((1,A.W),np.float32)
cl=A.fullmask([rect(-10,-10,1585,2185),D])*fd
A.wash([rect(-10,-10,1585,2185)],'#c98482','#dba49a',g=((0,0),(0,1700)),edge=0,clip=cl,mott=.22)
jaal(A,cl,'','',gold='#ecc9a0',st=112,lp=dict(b='#f6dccb',t='#d99a90',bt='#c77f7d',ln='#a95b60',s='#a9b08a'),sc=.29,off=(-5,0))
A.gold(D[1:-1],9,clip=fd);A.wash([D[1:-1]],'#000000',a=0)
A.gold(archdoor(c,122,2400,590,526,4)[1:-1],2.4,clip=fd);A.gold(archdoor(c,64,2400,634,560,4)[1:-1],2.4,clip=fd)
# floral crown + hanging strands
for i,(x,y1,r,k) in enumerate(((560,1010,15,9),(500,760,14,9),(436,600,13,9),(366,470,12,9))):
    ytop=[430,300,235,200][i]
    for d in(-1,1):strand(A,c+d*x,ytop,y1,r,k,end='lotus',p=PINK if i%2 else BLUSH)
for d in(-1,1):
    for a,l in((62,190),(82,240),(102,230),(122,180),(40,130)):leaf(A,c+d*60,128,l,30,d*a,'#7f9a74','#b3c295','#eef0cd')
    for a,l,xx in((70,140,250),(96,150,250),(118,120,250)):leaf(A,c+d*xx,150,l,24,d*a,'#6f8f78','#a5b98e','#eef0cd')
    bud(A,c+d*300,168,92,PINK,d*78);bud(A,c+d*215,122,84,BLUSH,d*52);lotus(A,c+d*165,182,112,BLUSH,d*16)
lotus(A,c,206,168,PINK)
A.save(sys.argv[2])

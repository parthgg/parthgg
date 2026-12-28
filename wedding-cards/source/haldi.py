from motif import *
import sys;S=float(sys.argv[1]);A=Art(1575,2175,S,11,'#fdf5e2')
A.field([(0,'#fbe6b4'),(.22,'#fdf3d9'),(.55,'#fdf4df'),(.74,'#fae0ae'),(1,'#f0be86')],.16)
A.bloom(787,860,640,600,'#fffaf0',.85);A.bloom(150,1500,520,420,'#f6c98f',.4);A.bloom(1420,1420,520,460,'#f3bf9a',.34)
# rangoli on the floor
cx,cy=787,1985;q=.27
for R,n,l,w,c1,c2 in((700,40,128,44,'#fdeec4','#dd7f3d'),(562,34,128,46,'#fff3da','#cc6a58'),(425,26,130,46,'#fdf0c8','#e09a35')):
    A.gold(ell(cx,cy,R+2,(R+2)*q,0,140),2,closed=True)
    for i in range(n):
        t=2*math.pi*i/n;P=petal(l,w)+[0,-(R-l)];P=tf(P,0,0,1,math.degrees(t))*[1,q]+[cx,cy];A.wash([P],c1,c2,a=1,edge=.7,ew=4)
A.gold(ell(cx,cy,716,716*q,0,160),2,closed=True)
for i in range(64):
    t=2*math.pi*i/64;A.dot(cx+734*math.cos(t),cy+734*q*math.sin(t),5.5,'#d08a4a')
# banana leaves
for d in(-1,1):
    X=lambda x:787+d*x;f=lambda L:[(X(x),y) for x,y in L];g=('#8aa277','#b3c193','#6b8f7e');g2=('#6f9279','#93ad84','#557f75')
    banana(A,f([(560,2230),(660,1950),(745,1640),(700,1270)]),92,g2)
    banana(A,f([(520,2230),(545,1960),(560,1700),(455,1440)]),84,g)
    banana(A,f([(600,2240),(700,2090),(800,1930),(860,1740)]),84,g)
    banana(A,f([(470,2240),(480,2060),(440,1860),(300,1700)]),66,g2)
    for x,y,r in((700,2110,56),(610,2150,46),(770,2020,42),(520,2170,34)):marigold(A,X(x),y,r,ORANGE if d*x%4<2 else YELLOW,.9)
    marigold(A,X(690),2030,38,YELLOW,.9)
# urli
A.bloom(cx,2010,430,70,'#8a4f2a',.45);R=A.R
urli(A,cx,1800,600)
L=[(R.random(),R.random()) for _ in range(34)];fl=sorted([(cx+(a-.5)*2*235,1797+(b-.5)*56) for a,b in L],key=lambda z:z[1])
for i,(x,y) in enumerate(fl):marigold(A,x,y,20+R.random()*13,(ORANGE,YELLOW,CREAM,YELLOW)[i%4],.62)
lotus(A,cx,1806,112,PINK)
for i in range(26):
    t=math.pi*(i+.5)/26;marigold(A,cx-math.cos(t)*252,1806+math.sin(t)*42,23+R.random()*7,(ORANGE,YELLOW,ORANGE,CREAM)[i%4],.72)
parrot(A,cx-318,1795,190,-1);parrot(A,cx+318,1795,190,1)
# canopy
for i,(x,y1,r,k) in enumerate(((60,1060,25,0),(128,820,17,9),(196,900,23,1),(262,560,16,9),(326,640,21,2))):
    for d,X in((1,x),(-1,1575-x)):strand(A,X,0,y1,r,k,end='bell' if k==9 else 'lotus',p=PINK if k%2 else BLUSH)
for x,y1,r,k in((430,330,16,9),(1145,330,16,9)):strand(A,x,0,y1,r,k,end='bell')
swag(A,(-20,120),(400,60),130,27,YELLOW,ORANGE);swag(A,(1595,120),(1175,60),130,27,YELLOW,ORANGE)
swag(A,(380,60),(787,60),150,29,ORANGE,YELLOW);swag(A,(787,60),(1195,60),150,29,ORANGE,YELLOW)
swag(A,(-20,20),(1595,20),22,32,YELLOW,ORANGE,False)
for x in(385,787,1190):
    for a in(-60,-20,20,60):leaf(A,x,95,120,26,180+a,'#7d9468','#a9b984','#e6e6bd')
    lotus(A,x,150,96,PINK)
# falling petals
for _ in range(46):
    x,y=R.random()*1575,480+R.random()*1150
    if 330<x<1245 and y<1560:continue
    leaf(A,x,y,16+R.random()*10,6,R.random()*360,'#f3bb5c','#e58a45')
A.save(sys.argv[2])

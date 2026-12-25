import sys;sys.path.insert(0,'/tmp/claude-0/s/405145028845/scratchpad/work')
from city import *
from detail import *
reset();desk(lamp=False);lights(1.1,.22)
for o in list(D.objects):
    if o.name.startswith(('round_spec','pe')):o.location.x+=(-3.2 if o.location.x<0 else 2.6)
for o in D.objects:
    if o.name.startswith(('glass','gw')):o.location.x+=2.6;o.location.y+=2
sheet(paper_mat());lake();city()
pin((1.02,1.10,.02),(1.45,0,.6));pin((.86,1.22,.02),(1.5,0,2.2));shavings((1.16,1.16),4,4)
for o in D.objects:
    if o.name.startswith('pe') and o.parent is None and o.type=='EMPTY' and o.location.x>2:o.location=(.62,.98,.055);o.rotation_euler=(math.pi/2,.2,-.75);o.scale=(.8,)*3
q=float(sys.argv[1]) if len(sys.argv)>1 else 1
cam((1.78,.60,.64),(.42,2.3,.25),30,.6,(.75,2.05,.2))
render(R+'out/B.png',int(360*q),int(640*q),int(20*q),exp=.45)

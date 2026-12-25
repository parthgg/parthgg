import sys;sys.path.insert(0,'/tmp/claude-0/s/405145028845/scratchpad/work')
from lakeset import *
q=float(sys.argv[1]) if len(sys.argv)>1 else 1
reset();world('qwantani_dusk_2_puresky',.38,rot=2.0);water();hills();fog(.011,col=(1,.92,.84))
# far promenade lamps glowing across the water
g_=emis('globe',(1,.60,.27),60)
for i in range(16):x=-34+i*4.6;ball(g_,(x,62+.25*x,2.7),(.17,)*3);lathe('p',[(.05,-.6),(.05,2.6)],mat('ir',(.02,.02,.02)),8,(x,62+.25*x,0))
trees([(-30,66,2,0),(-22,66,2.6,1.3),(-13,69,2.2,2.6),(-4,70,2.7,4),(7,72,2.1,5),(16,75,2.5,.6),(26,78,2.3,2)])
b=pedalboat();b.location=(0,0,-.56);b.rotation_euler=(0,-.02,math.pi-.22)
gp=grandpa();pose(gp,**SIT);gp.parent=b;gp.location=(.29,.36,-.36)
g=girl();pose(g,**{**SIT,'head':(-4,0,22),'uaR':(-95,20,0),'faR':(-20,0,0)});g.parent=b;g.scale=(.84,)*3;g.location=(-.29,.33,-.24)
sun=D.lights.new('s','SUN');sun.energy=4;sun.angle=.10;sun.color=(1,.50,.26);o=link(D.objects.new('s',sun));o.rotation_euler=Vector((-.22,-1,-.12)).to_track_quat('-Z','Y').to_euler()
wake((0,0),math.pi-.22);leaves(120,(-3,3),(-5,6),-.615,4,.045);duck((-1.55,1.6,-.62),2.6,1);duck((-2.15,2.5,-.62),2.9,1);duck((2.1,4.6,-.62),2.4,1)
birds((.4,24,7.4),11,.55)
cam((-.75,-6.4,.55),(.12,0,1.0),44,1.8,(0,-.6,.7))
render(R+'out/D.png',int(360*q),int(640*q),int(18*q),exp=.6)

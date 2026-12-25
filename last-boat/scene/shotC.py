import sys;sys.path.insert(0,'/tmp/claude-0/s/405145028845/scratchpad/work')
from lakeset import *
q=float(sys.argv[1]) if len(sys.argv)>1 else 1
reset();world('qwantani_dusk_2_puresky',.42,rot=2.0);water();hills();promenade();fog(.015,col=(1,.93,.86))
trees([(-6.5,9,1.25,0),(-7.6,17,1.5,1.3),(-6.4,25,1.2,2.6),(-7.5,34,1.6,4),(-6.6,45,1.4,5),(-7.4,58,1.6,.6)])
g=girl();pose(g,**RUN);g.scale=(.84,)*3;g.location=(-.86,4.4,.055);g.rotation_euler=(0,0,math.pi-.05)
b=pedalboat();b.location=(3.15,11.2,-.56);b.rotation_euler=(0,.015,math.pi-.35)
gp=grandpa();pose(gp,**SIT);gp.parent=b;gp.location=(.29,.36,-.36)
sun=D.lights.new('s','SUN');sun.energy=3.2;sun.angle=.12;sun.color=(1,.52,.30);o=link(D.objects.new('s',sun));o.rotation_euler=Vector((-.55,-.80,-.16)).to_track_quat('-Z','Y').to_euler()
lifeC();wake((3.15,11.2),math.pi-.35)
birds((3.5,30,8.5))
cam((-.35,-.9,1.02),(.55,11,1.75),36,1.6,(-1,4.6,1))
render(R+'out/C.png',int(360*q),int(640*q),int(18*q),exp=.6)

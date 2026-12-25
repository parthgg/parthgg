import sys;sys.path.insert(0,'/tmp/claude-0/s/405145028845/scratchpad/work')
from desk import *
from detail import *
reset();desk();lights()
b=boat(paper_mat());b.rotation_euler=(0,0,-.42);b.location=(0,0,0);b.scale=(.95,)*3
dressdesk();rb=ribbon((0,0,1.045),1.15);rb.parent=b
q=float(sys.argv[1]) if len(sys.argv)>1 else 1
cam((.45,-6.3,2.45),(.05,-.12,.42),56,.45,(0,-.2,.55))
render(R+'out/A.png',int(360*q),int(640*q),int(20*q),exp=.55)

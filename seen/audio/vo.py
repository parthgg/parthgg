"""Voiceover lines -> audio/vo/*.wav. Needs kokoro-onnx and its model files (KOKORO_DIR)."""
import os, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=os.environ['KOKORO_DIR']; k=Kokoro(f'{D}/kokoro-v1.0.onnx',f'{D}/voices-v1.0.bin'); H=os.path.dirname(os.path.abspath(__file__))
V=os.environ.get('VOICE','am_michael')
L=[('a','Seen.',.9),('b','Yes, seen.',1.0),('c',"That's all your cold email gets",1.05),('d',"when it sounds like everybody else's.",1.05),
('e',"But you don't have to chase anymore.",1.0),('f','Because Wink writes every email for one person.',1.05),
('g',"So it's easy to send,",1.02),('h','and hard to ignore.',1.0),('i','It finds your people,',1.05),('j','reads up on them,',1.05),('k','writes the note,',1.05),('l','and picks the moment.',1.05),
('m','Try Wink now,',1.0),('n','and get more than seen.',.95)]
os.makedirs(H+'/vo',exist_ok=True)
for n,t,s in L:
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    a,sr=k.create(t,voice=V,speed=s,lang='en-us'); i=np.where(np.abs(a)>.012)[0]; a=a[max(0,i[0]-300):i[-1]+1500]
    sf.write(f'{H}/vo/{n}.wav',a,sr); print(n,round(len(a)/sr,2),t)

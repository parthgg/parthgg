"""Voiceover lines -> audio/vo/*.wav. Needs kokoro-onnx and its model files (KOKORO_DIR)."""
import os, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=os.environ['KOKORO_DIR']; k=Kokoro(f'{D}/kokoro-v1.0.onnx',f'{D}/voices-v1.0.bin'); H=os.path.dirname(os.path.abspath(__file__))
V=os.environ.get('VOICE','af_heart')
L=[('a','One customer has a problem.',1.0),('b','Then another.',1.0),('c','Soon, it is all just noise.',.92),('d','Purl finds the thread.',.95),
('e','It reads every message,',1.0),('f','and groups what belongs together.',1.0),('g','Three thousand people.',1.0),('h','One cause.',.95),
('i','Your pay button is hiding.',.98),('n','Behind the keyboard.',.97),('j','Fix it once.',.95),('k','Then tell everyone who asked.',1.0),('l','Purl.',.9),('m','Pull the thread.',.92)]
os.makedirs(H+'/vo',exist_ok=True)
for n,t,s in L:
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    a,sr=k.create(t,voice=V,speed=s,lang='en-us'); i=np.where(np.abs(a)>.012)[0]; a=a[max(0,i[0]-300):i[-1]+1500]
    sf.write(f'{H}/vo/{n}.wav',a,sr); print(n,round(len(a)/sr,2),t)

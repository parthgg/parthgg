"""Voiceover lines -> audio/vo/*.wav. Needs kokoro-onnx and its model files (KOKORO_DIR)."""
import os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=os.environ['KOKORO_DIR']; k=Kokoro(f'{D}/kokoro-v1.0.onnx',f'{D}/voices-v1.0.bin')
V=os.environ.get('VOICE','af_heart')
L=[('a1','Forty-seven approvals.',1.15),('a2','All waiting on you.',1.12),('b','One click.',.95),('c','And before your finger even lifts,',1.1),
('d',"it's been read.",1.0),('d2','Every line.',.95),('e','Is there budget?',1.05),('f','It fits.',.95),('g','Twenty-four checks.',1.05),('h','Clear.',.9),
('i1','Paid.',.95),('i2','Filed.',.95),('i3','Told.',.95),('i4','Shipped.',.95),('q','Twelve laptops, on their way.',1.02),('j','And nobody chased anybody.',1.1),('k','Approved.',.95),('l','Now do that for everyone.',1.1),
('m','You clicked once.',1.0),('n','Nod did the rest.',1.0),('o','Nod.',.9),('p','Work moves when you nod.',1.0)]
os.makedirs(os.path.dirname(__file__)+'/vo',exist_ok=True)
import sys
for n,t,s in L:
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    a,sr=k.create(t,voice=V,speed=s,lang='en-gb' if V[0]=='b' else 'en-us')
    i=np.where(np.abs(a)>.012)[0]; a=a[max(0,i[0]-300):i[-1]+1500]
    sf.write(os.path.dirname(__file__)+f'/vo/{n}.wav',a,sr); print(n,round(len(a)/sr,2),t)

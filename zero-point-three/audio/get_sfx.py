"""Downloads the film's sound effects from Mixkit into audio/sfx/. They are not in the repo: the Mixkit Sound Effects
Free License (https://mixkit.co/license/) allows use in projects but not redistributing the files themselves."""
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
SFX={166:'Fast small sweep transition',174:'Fast sweep transition',490:'Human single heart beat',563:'Drum deep impact',
756:'Falling hit on gravel',759:'Glass break with hammer',1104:'Page turn single',1125:'Typewriter soft click',
1143:'Cinematic whoosh deep impact',1490:'Fast whoosh transition',1492:'Cinematic whoosh fast transition',1493:'Swirling whoosh',
1530:'Paper slide',1564:'Car door slam',1617:'Truck accelerating',1621:'Truck driving steady',1626:'Stopping truck',
1993:'Clinking coins',2182:'Wood hard hit',2299:'Short bass hit',2354:'Message pop alert',2356:'Dry pop up notification',
2358:'Long pop',2364:'Hard pop click',2380:'Paper quick movement',2582:'Quick switch click',2585:'Light switch tap',
2604:'Deep air woosh',2608:'Air zoom vacuum',2625:'Fast air zoom',2858:'Gear metallic lock',2908:'Movie trailer epic impact',
2995:'Stapling paper',2998:'Pen marker line',3005:'Explainer video light pop',3115:'Fast transitions swoosh',3220:'Powerful air whooshes'}
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx'); os.makedirs(D,exist_ok=True)
def get(i):
    if os.path.exists(f'{D}/{i}.wav'): return
    for u in (f'{i}.wav',f'{i}-preview.mp3'):
        t=f'{D}/{i}.part'
        if subprocess.run(['curl','-sfS','-m','60','-o',t,f'https://assets.mixkit.co/active_storage/sfx/{i}/{u}'],capture_output=True).returncode==0:
            subprocess.run(['ffmpeg','-v','error','-y','-i',t,'-ar','48000','-ac','2',f'{D}/{i}.wav'],check=True);os.remove(t);return
    print('could not get',i,SFX[i])
if __name__=='__main__':
    with ThreadPoolExecutor(5) as p: list(p.map(get,SFX))
    print(len([f for f in os.listdir(D) if f.endswith('.wav')]),'of',len(SFX))

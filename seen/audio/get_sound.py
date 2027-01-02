"""Downloads the film's music and sound effects into audio/. None of them are in the repo.
Music: "I Got a Stick Arr Bryan Teoh" by Kevin MacLeod (incompetech.com), CC BY 4.0. Interface sounds, footsteps and paper: Kenney (kenney.nl), CC0.
The rest: Mixkit Sound Effects Free License (https://mixkit.co/license/), which allows use in projects but not redistributing the files."""
import os, subprocess, sys
D=os.path.dirname(os.path.abspath(__file__)); os.makedirs(D+'/sfx',exist_ok=True)
MIXKIT=[166,1490,1493,2299,2354,2356,2358,2364,2582,2604,3005,3115,563,1125,2182,2380]
def get(u,o): return subprocess.run(['curl','-sfS','-m','90','-o',o,u]).returncode==0
if not os.path.exists(D+'/music.mp3'): get('https://incompetech.com/music/royalty-free/mp3-royaltyfree/I%20Got%20a%20Stick%20Arr%20Bryan%20Teoh.mp3',D+'/music.mp3')
for i in MIXKIT:
    o=f'{D}/sfx/{i}.wav'
    if not os.path.exists(o) and get(f'https://assets.mixkit.co/active_storage/sfx/{i}/{i}.wav',o+'.part'):
        subprocess.run(['ffmpeg','-v','error','-y','-i',o+'.part','-ar','48000','-ac','2',o],check=True); os.remove(o+'.part')
# python3 get_sound.py DIR: DIR holds Kenney's "RPG Audio" and "Interface Sounds" packs, unzipped (kenney.nl/assets)
for r,_,fs in os.walk(sys.argv[1]) if sys.argv[1:] else []:
    for f in fs:
        if f.endswith('.ogg'): subprocess.run(['ffmpeg','-v','error','-y','-i',f'{r}/{f}','-ar','48000','-ac','2',f'{D}/sfx/{f[:-4]}.wav'],check=True)
print(len(os.listdir(D+'/sfx')),'effects')

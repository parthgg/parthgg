# PARTHGG gaming opener

A 12.5 second, 1080p 3D opener built with Blender (Python) and Pillow, with a synthesized soundtrack.

| File | What it does |
|---|---|
| `parthgg-gaming-opener.mp4` | The finished video |
| `comp.py` | Banner text, logo, colour grade and transitions |
| `audio.py` | Music and sound effects |
| `shots.py`, `lib.py`, `tex.py` | The four 3D scenes, props and textures |
| `frames/` | Rendered 3D frames (high-quality JPEG), so text edits need no re-render |

Needs Python 3.13 and ffmpeg.

```
pip install -r requirements.txt
./build.sh            # rebuild from saved frames, a few minutes
./build.sh --render   # re-render the 3D too, over an hour on 4 CPU cores
```

To change the banner, edit the text in `overlay()` in `comp.py`. If you edit a 3D scene, delete `fr/` before re-rendering.

Structure inspired by Mohammed Aso's Christmas opener for Rudaw Media Network. Font: Unbounded (SIL OFL, see `fonts/LICENSE`).

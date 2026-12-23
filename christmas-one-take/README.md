# One Take

A 16.5 s Christmas film, 1080x1350 at 60 fps, made entirely in code: no stock footage, no generated video.
One unbroken worm's-eye move: through an opening door, after a rolling bauble, under the tree, up through its lights to the star, and back to the whole room.

- `src/take.h` room, decorations, camera path, light cues
- `src/render.cpp` path tracer: materials with physical relief, moonlight, haze, near-bulb lighting (Embree, OIDN)
- `src/fire.cpp` 3D gas simulation for the hearth fire (590 MB cache, rebuilt by `make.sh`)
- `src/audio.py` synthesised score and sound
- `src/post.py` exposure, bloom, grade, title, ffmpeg encode

`./make.sh` renders everything; needs `work/GreatVibes.ttf`, `work/Cormorant.ttf` (OFL) and `work/letter.bin` from `christmas-rewind`.

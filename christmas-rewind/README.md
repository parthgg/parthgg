# Rewind: a Christmas film

`christmas-rewind.mp4`: 1080x1350 (4:5, LinkedIn feed), 60 fps, 14.8 s, stereo sound.

A glass bauble slips from the tree, shatters in ultra slow motion, and time runs
backwards until it is whole again, now carrying "Merry Christmas" in gold leaf.

No stock footage, no AI video, no 3D package: picture and sound are computed by `src/`.

- `sim.cpp`: impact physics. Spherical Voronoi fracture of a thin shell, rigid-body
  shards with frictional contact, air-dragged glitter, Verlet cord.
- `render.cpp`: path tracer. Layered GGX materials, thin lens, true motion blur,
  light-map and emitter sampling with MIS.
- `room.h`: the living room, path traced once to a light map that lights and is
  reflected by everything else.
- `mesh.h`, `shots.h`: procedural geometry and choreography.
- `post.py`: edit, time reversal, film finish, title, encode. `audio.py`: score and sound.

Libraries: Embree (ray intersection), Open Image Denoise, numpy/scipy/Pillow, ffmpeg.
Fonts: Great Vibes and Cormorant Garamond (SIL OFL). Melody: "Jingle Bells" (public domain).

Liberties: the bauble bursts more energetically than real glass would, and the rewind
reuses the rendered impact frames in reverse. Background bokeh is computed by blurring
the light map with the lens aperture instead of tracing it.

# Santa's CRM

Growth Natives Christmas film for LinkedIn. 1080x1350, 30 fps, 32 s, MP4.

Santa is the client with the world's messiest stack, told entirely on his screen.
Red means chaos. Logo green and blue mean order: the aurora lights up when Growth Natives joins.
It must make sense on mute.

| Time | Beat |
|---|---|
| 0-4.2 | Santa opens `nice_list_FINAL_v27.xlsx`; it freezes |
| 4.2-10 | Duplicates, `{FirstName}`, unread letters, missing chimney, error cascade |
| 10-13.5 | "Help." / Growth Natives joins / "On it." |
| 13.5-17.5 | Four Emmas merge into one, the greeting gets her name |
| 17.5-19.5 | Letters sort themselves to zero unread |
| 19.5-23.5 | The route draws around the globe |
| 23.5-27.5 | The map's lights become a tree; Santa's cursor lights the star |
| 27.5-32 | Greeting, logo, #GrowingTogether |

Approaches considered: generated video (UI text comes out garbled), a stock template
(not distinctive), and code-driven animation (chosen: crisp text, exact timing, easy edits).

## Render

    npm install
    node prep.mjs        # fonts, globe dots
    python3 audio.py     # needs numpy
    node render.mjs      # needs playwright + ffmpeg, writes santas-crm.mp4
    node render.mjs --stills 1,3.5,9   # check frames only

`film.html` draws any moment from `render(t)`. The music is an original synthesised
arrangement of "Jingle Bells" (1857, public domain).

## Realistic cut (`santas-crm-realistic.mp4`)

20 s, one unbroken camera move, 1080x1350 at 60 fps, ray-traced in Blender Cycles.
Everything is modelled in `realistic/scene.py`: no stock, no generated video.
`textures.mjs` draws the printed papers, `render.sh PYTHON` renders (resumable, needs
`pip install bpy opencv-python-headless`), `audio.py` makes the score, `finish.py` assembles.

About 490 frames are fully rendered: full resolution with 4-frame spacing where the camera is slow,
720x900 with 1-2 frame spacing where it is fast. `interp.py` fills the rest by optical flow
(37-42 dB against true renders).

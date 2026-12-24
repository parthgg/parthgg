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

20 s, one unbroken camera move, ray-traced in Blender Cycles. Everything is modelled in
`realistic/scene.py`: no stock, no generated video. `node textures.mjs` draws the printed
papers, `python scene.py ../build/real 720x900 12 0:480:1` renders (needs `pip install bpy`,
resumable), `python3 audio.py` makes the score, `./finish.sh` grades and encodes at 1080x1350, 24 fps.

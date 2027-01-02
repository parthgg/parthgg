# Pull the Thread

A 44-second motion explainer for **Purl**, a fictional AI tool that reads all your customer feedback and tells you what to fix next. One thread, one camera move, no cuts. 1920×1080, 60 fps: `pull-the-thread.mp4`.

| Time | What happens | Voice |
|---|---|---|
| 0:00 | A needle sews one message. More arrive. | One customer has a problem. Then another. |
| 0:04 | Every message winds into one knot: 12,480 and counting | Soon, it is all just noise. |
| 0:09 | The needle finds the loose end | Purl finds the thread. |
| 0:13 | Pull. The knot unravels into six sorted themes | It reads every message, and groups what belongs together. |
| 0:19 | The thread draws the chart; the cause is sewn in | Three thousand people. One cause. Your pay button is hiding. |
| 0:25 | The thread runs under the keyboard and pulls the button out | Behind the keyboard. Fix it once. |
| 0:30 | 3,112 sewing buttons, one for each person, become one smile | Then tell everyone who asked. |
| 0:36 | The smile's thread writes the name | Purl. Pull the thread. |

## How it is made

- `src/yarn.js`: the renderer (Three.js). Twisted fuzzy thread, woven cloth, felt, cast shadows, satin and running stitch, needle, sewing buttons. Stitches carry the time they are sewn, and the knot's strands slide along their own paths.
- `src/film.js`: the scenes, the timing and the camera. Motion blur comes from 5 to 14 exposures a frame.
- `audio/sound.py`: cuts the music on its bar lines, places the effects on the picture, ducks both under the voice. `audio/get_sound.py` downloads the recordings; `audio/vo.py` makes the voice (Kokoro).
- `stills/`: the three look frames the film grew from.

```
npm i && npx esbuild src/film.js --bundle --format=iife --outfile=build/film.js && node render.mjs
python3 audio/get_sound.py DIR_WITH_KENNEY_PACKS && KOKORO_DIR=... python3 audio/vo.py && python3 audio/sound.py
ffmpeg -i audio/mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=7 -ar 48000 audio/master.wav
```

## Credits

- Music: "Rainbows" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/. Edited for length and mixed with voice and effects. **This credit must go wherever the film is posted.**
- Sound effects: Kenney (kenney.nl), CC0, and Mixkit, Sound Effects Free License.
- Fonts: Bricolage Grotesque and Instrument Sans (licences in `fonts/`).

Purl, its people and its figures are fictional.

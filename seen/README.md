# Seen.

A 31-second launch film for **Wink**, a fictional AI that writes sales emails people reply to. It is one studio set and one camera move from the first frame to the last: every change of scene is paint, a fall or a hop, never a cut. 1920×1080, 60 fps: `seen.mp4`.

| Time | What happens | Voice |
|---|---|---|
| 0:00 | "Seen" lands. Its two e's are eyes, and they watch the cursor | Seen. Yes, seen. |
| 0:03 | Four people build a good email, then pull it into the same awful newsletter as everyone else | That's all your cold email gets when it sounds like everybody else's. |
| 0:08 | CHASE grows legs, runs, and is struck out | But you don't have to chase anymore. |
| 0:11 | The music stops. The mark drops in and winks | Because Wink writes every email for one person. |
| 0:15 | A turntable of three small worlds, one for each email | So it's easy to send, and hard to ignore. |
| 0:20 | Four steps, which fold into the app | It finds your people, reads up on them, writes the note, and picks the moment. |
| 0:27 | One click, and the wink lands on the last hit | Try Wink now, and get more than seen. |

- `src/world.js`: the studio. Materials, solid type, glass eyes, the paint, and a renderer that averages 8 to 12 exposures a frame, each with its own moment, lens position and light position, for real motion blur, focus and soft shadow. `src/film.js`: scenes, camera and timing. `src/kit.js`: easing and drawing helpers. Three.js.
- `audio/sound.py`: cuts the music on its beats and places the effects and voice. `audio/get_sound.py` downloads the recordings; `audio/vo.py` makes the voice (Kokoro).

```
npm i && npx esbuild src/film.js --bundle --format=iife --outfile=build/film.js && node render.mjs
python3 audio/get_sound.py DIR_WITH_KENNEY_PACKS && KOKORO_DIR=... python3 audio/vo.py && python3 audio/sound.py
ffmpeg -i audio/mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=7 -ar 48000 audio/master.wav
```

## Credits

- Music: "I Got a Stick Arr Bryan Teoh" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/. Edited and mixed with voice and effects. **This credit must go wherever the film is posted.**
- Sound effects: Kenney (kenney.nl), CC0, and Mixkit, Sound Effects Free License.
- Font: Schibsted Grotesk (licence in `fonts/`).

Wink, its people and its messages are fictional.

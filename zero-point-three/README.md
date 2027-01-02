# 0.3 Seconds

A 28-second motion explainer for **Nodd**, an invented approvals tool. You press Approve; the film goes inside
the 0.3 seconds before your finger lifts. 1920×1080, 60 fps, 120 BPM.

Colour runs from a cobalt night to daybreak. Every background is a slow mesh gradient, and the spark carries the hot
spectrum (amber, coral, pink, violet) into whatever it touches. The palette lives at the top of `src/core.js`.

**Watch:** [`zero-point-three.mp4`](zero-point-three.mp4)

| Time | Shot |
|---|---|
| 0.0 | 47 approvals waiting; the number shatters |
| 2.5 | Press. Time stops, the card opens up in 3D, and the camera flies through the "o" in Approve |
| 4.9 | The invoice is read line by line |
| 8.5 | The $14,400 total becomes a block and drops into a city-sized budget |
| 11.4 | 24 rules turn a lock until it is clear |
| 14.0 | Paid. Filed. Told. Shipped. |
| 17.5 | Back out through the "o"; the finger lifts at 0.300 s |
| 19.7 | One approval becomes a wall of them, which draws a tick |
| 22.3 | The spark writes the closing line and lands in the logo |

Everything is code: Canvas 2D and Three.js drawn frame by frame in headless Chromium, with motion blur built from
several sub-frames. Music and effects are synthesised in `audio/sound.py`. The voice is Kokoro (`af_heart`), a synthetic voice.

## Build

```sh
npm install
npx esbuild src/main.js --bundle --format=iife --outfile=build/film.js
node render.mjs --out build/frames            # add --draft --frames 75,312 for quick stills
KOKORO_DIR=/path/to/kokoro python3 audio/vo.py
python3 audio/sound.py
ffmpeg -i audio/mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=7 -ar 48000 audio/master.wav
ffmpeg -framerate 60 -i build/frames/%04d.jpg -i audio/master.wav -c:v libx264 -crf 19 -maxrate 13M -bufsize 24M -preset medium \
  -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart zero-point-three.mp4
```

Nodd, its people, companies and figures are fictional. The name has not been checked for trademarks or domains.
Fonts: Geist, Geist Mono and Instrument Serif (SIL Open Font License; see `fonts/`).

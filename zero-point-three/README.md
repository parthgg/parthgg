# 0.3 Seconds

A 40-second motion explainer for **Nodd**, an invented approvals tool. You press Approve; the film goes inside
the 0.3 seconds before your finger lifts. 1920×1080, 60 fps, 120 BPM.

Colour runs from a cobalt night to daybreak. Every background is a slow mesh gradient, and the spark carries the hot
spectrum (amber, coral, pink, violet) into whatever it touches. The palette lives at the top of `src/core.js`.

**Watch:** [`zero-point-three.mp4`](zero-point-three.mp4)

| Time | Shot |
|---|---|
| 0.0 | 47 approvals waiting; the number shatters |
| 3.0 | Press. Time stops, the card opens up in 3D, and the camera flies through the "o" in Approve |
| 6.0 | An eye drawn from the invoice's own words opens, reads every line and blinks; the camera falls into its pupil |
| 10.0 | The $14,400 total becomes a block and drops into a city-sized budget |
| 14.0 | 24 rules turn a lock until it is clear |
| 17.0 | Paid. Filed. Told. |
| 20.5 | Shipped: a truck drives the laptops across a 3D map, from the depot to the pin |
| 25.0 | Back out through the "o"; the finger lifts at 0.300 s |
| 29.5 | One approval becomes a wall of them, which draws a tick |
| 33.5 | The closing line, as type that acts out its words; the camera goes through the "t" into the logo |

Shots are written in story time; `src/timing.js` maps that to real seconds, so the pace is set in one place (the
sound reads the same map). The map and truck are in `src/truck.js`.

Everything is code: Canvas 2D and Three.js drawn frame by frame in headless Chromium, with motion blur built from
several sub-frames. The music is synthesised in `audio/sound.py`. Sound effects are
recordings from [Mixkit](https://mixkit.co/free-sound-effects/) (Mixkit Sound Effects Free License); `audio/get_sfx.py` lists and
downloads them, since the licence doesn't allow redistributing the files. The voice is Kokoro (`af_heart`), a synthetic voice.

## Build

```sh
npm install
npx esbuild src/main.js --bundle --format=iife --outfile=build/film.js
node render.mjs --out build/frames            # add --draft --frames 75,312 for quick stills
KOKORO_DIR=/path/to/kokoro python3 audio/vo.py
python3 audio/get_sfx.py
python3 audio/sound.py
ffmpeg -i audio/mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=7 -ar 48000 audio/master.wav
ffmpeg -framerate 60 -i build/frames/%04d.jpg -i audio/master.wav -c:v libx264 -crf 20 -maxrate 11M -bufsize 22M -preset medium \
  -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart zero-point-three.mp4
```

Nodd, its people, companies and figures are fictional. The name has not been checked for trademarks or domains.
Fonts: Geist, Geist Mono and Instrument Serif (SIL Open Font License; see `fonts/`).

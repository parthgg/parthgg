# PARTHGG Rush launch film

A 16 second, 1080p film cut to 120 BPM. All race footage is the real game: `rig.mjs` loads `../parthgg-rush/index.html`, moves the camera and steps the physics one frame at a time. The game's files are not changed.

| File | What it does |
|---|---|
| `parthgg-rush-launch.mp4` | The finished film |
| `shots.js` | Every shot: map, racers, staging and camera |
| `rig.mjs` | Films the shots into `plates/` |
| `film.html` | Titles, phones, wipes, logo and the edit |
| `audio.py` | Original music and sound effects |
| `render.mjs`, `build.sh` | Frames and the final MP4 |

Needs Node, Playwright with Chromium, ffmpeg, and Python with numpy and scipy. Run `npm install` in `../parthgg-rush` first, then:

```
./build.sh --film   # shoot everything, about 25 minutes on 4 CPU cores
./build.sh          # after editing titles or sound only
```

Font: Unbounded (SIL OFL, see `FONT-LICENSE`).

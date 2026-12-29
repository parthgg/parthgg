# PARTHGG Last Swing

An open-world web-swinging game for phone and computer browsers. A sunset island city, a second Earth falling out of the sky, and an original hero.

- **Free roam**: swing, wall-run, dive and explore with no clock.
- **Hold it back**: reach the lights on the skyline. Each one pushes the other Earth away and buys time.

## Play

Host this folder on any web server (GitHub Pages works). On your own computer: `npx serve .`, then open the address it prints. Opening `index.html` directly will not work, because browsers block it from loading its own files. three.js and the font load from the internet.

| | Keyboard and mouse | Touch | Controller |
| --- | --- | --- | --- |
| Move / look | WASD / mouse | left thumb / right thumb | sticks |
| Jump, hold to swing | Space or left click | Swing | A or RT |
| Dive | Shift | Dive | B or LT |
| Zip forward | E or right click | Zip | RB |
| Trick | F | Trick | X |

On a phone the game always plays in landscape, however you hold it. Fly into a wall to run along it. Let go of a swing on the way up to fly further.

## Files

- `index.html`: the whole game, no build step.
- `tex/`: scanned materials (`NAME_a` is colour, `NAME_n` is normal and roughness) and the photographed sky.
- `ppl/`: the hero's body (`hero.json`), six pedestrians (`p0` to `p5`) and scanned street props.
- `tools/`: the scripts that made those files from their free sources. The game does not need them.

## Credits

[three.js](https://threejs.org) (MIT). Materials, sky and street props from [Poly Haven](https://polyhaven.com) (CC0). Bodies, clothes and hair from [MakeHuman](http://www.makehumancommunity.org) (CC0), as packaged in `ara3d-data`; the hero's suit is original. Unbounded typeface (SIL Open Font License).

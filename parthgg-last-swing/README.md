# PARTHGG Last Swing

An open-world web-swinging game for phone and computer browsers. A sunset island city, a second Earth falling out of the sky, and an original hero.

- **Free roam**: swing, wall-run, dive and explore with no clock.
- **Hold it back**: reach the lights on the skyline. Each one pushes the other Earth away and buys time.

## Play

Host this folder on any web server (GitHub Pages works). On your own computer: `npx serve .`, then open the address it prints. Opening `index.html` directly loads the game without its scanned materials, because browsers block that. three.js and the font load from the internet.

| | Keyboard and mouse | Touch | Controller |
| --- | --- | --- | --- |
| Move / look | WASD / mouse | left thumb / right thumb | sticks |
| Jump, hold to swing | Space or left click | Swing | A or RT |
| Dive | Shift | Dive | B or LT |
| Zip forward | E or right click | Zip | RB |
| Trick | F | Trick | X |

Fly into a wall to run along it. Let go of a swing on the way up to fly further.

## Files

- `index.html`: the whole game, no build step.
- `tex/`: scanned materials. `NAME_a` is colour, `NAME_n` is normal and roughness.
- `bake-textures.py`: downloads and repacks those materials (needs Python and Pillow).

## Credits

[three.js](https://threejs.org) (MIT). Materials from [Poly Haven](https://polyhaven.com) (CC0). Unbounded typeface (SIL Open Font License).

# PARTHGG Rush

A 3D kart racer that runs in a phone browser. Six racers, three tracks (Button Bay, Dice Canyon, Neon Arcade), three laps, items, drifting and solid collisions. Always landscape; tilt the phone or drag to steer.

## Play

`index.html` is the finished game in one file. It needs an internet connection the first time, because three.js loads from a CDN.

Tilt steering only works over **https**, so host the folder somewhere (GitHub Pages works) and open it in Safari or Chrome. Touch steering works anywhere.

To try it on a computer: `npm start`, then open the address it prints.

## Change it

Edit the files in `src/`, then run `npm run build` to remake `index.html`. The build itself needs only Node.

| File | What it holds |
| --- | --- |
| `src/shell.html` | Page, menus, buttons and styles |
| `src/head.js` | Setup, saved progress, renderer, sharpness |
| `src/phys.js` | Track maths, tyres, suspension, driving |
| `src/world.js` | The three tracks, scenery, sky, lighting |
| `src/car.js` | The six racers and their karts |
| `src/solid.js` | Collisions, bumper posts, crates, cones, balls |
| `src/race.js` | Rules, items, rivals, camera, sound, controls |

## Test

`npm install`, `npx playwright install chromium`, then `npm test`. It plays full simulated races and reports any karts that overlap or get stuck.

## Credits

[three.js](https://threejs.org) (MIT). Unbounded typeface (SIL Open Font License).

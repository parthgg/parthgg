# PARTHGG Rush

A 3D kart racer that runs in a phone browser. Six racers, eight maps (Button Bay, Dice Canyon, Neon Arcade and five big ones: Rocket Mesa, Frost Peak, Candy Coast, Tiki Cove, Backyard RC), three laps, items, takedowns, racer powers, drifting and solid collisions. Always landscape; tilt the phone or drag to steer.

## Play

`index.html` is the finished game in one file. It needs an internet connection the first time, because three.js loads from a CDN.

Tilt steering only works over **https**, so host the folder somewhere (GitHub Pages works) and open it in Safari or Chrome. Touch steering works anywhere.

To try it on a computer: `npm start`, then open the address it prints.

## Play with friends

Up to six players, each on their own phone:

1. Tap **Friends**, then **Make a room**.
2. Tap **Invite**, or read out the 5-number code. Friends open the same web page, tap **Friends** and type it.
3. Everyone picks a different racer. The room's creator picks the track and speed, then starts the race. Computer racers fill empty places.

How it works: phones connect directly to each other (WebRTC). [PeerJS](https://peerjs.com) and its free public service introduce them by room code; nothing else is stored anywhere. Each phone drives its own kart, so steering never waits for the network, and the creator's phone runs the computer racers. If someone's phone goes quiet, the computer drives for them until they come back. If the creator leaves, everyone else finishes against the computer.

Good to know:

- It has to be on a public web page. It does not work inside a Claude artifact, which blocks these connections.
- The free matching service is sometimes down, and some mobile networks block direct connections. Wi-Fi is the safest choice.
- Players in a room can technically see each other's internet address, as with any direct connection. Share codes with people you know.
- There is no cheat protection.

## Change it

Edit the files in `src/`, then run `npm run build` to remake `index.html`. The build itself needs only Node.

| File | What it holds |
| --- | --- |
| `src/shell.html` | Page, menus, buttons and styles |
| `src/head.js` | Setup, saved progress, renderer, sharpness |
| `src/phys.js` | Track maths, tyres, suspension, driving |
| `src/world.js` | The first three maps, scenery, sky, lighting |
| `src/maps.js` | The five big maps, their landmarks, and the textured materials (rock, wood, metal, brick, ice), all drawn by code |
| `src/takedown.js` | Takedowns, reviving, and each racer's power |
| `src/motor.js` | Motor and exhaust sound, gearbox |
| `src/car.js` | The six racers and their karts |
| `src/solid.js` | Collisions, bumper posts, crates, cones, balls |
| `src/net.js` | Rooms, connections, friends' karts |
| `src/ui.js` | Menu and loading screens, paint shop, racer portraits, turntable |
| `src/race.js` | Rules, items, stars, upgrades, rivals, camera, other sounds, controls |

## Test

`npm install`, `npx playwright install chromium`, then `npm test`. It plays full simulated races and reports any karts that overlap or get stuck. `npm run test:net` checks multiplayer: several browser windows join a room through a local matching server, race, drop out and come back.

The small map pictures in `thumbs/` are taken from the game itself: `node test.mjs thumbs 0,1,2` remakes the ones you name, then build again.

## Credits

[three.js](https://threejs.org) (MIT). [PeerJS](https://peerjs.com) (MIT). Unbounded typeface (SIL Open Font License).

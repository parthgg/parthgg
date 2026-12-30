# Raat Riders (रात)

Ride a scooter through Chandigarh, Mumbai or Delhi at night. Each is an original map about 1.2 km across, inspired by the real city, with junctions, side streets, traffic lights and moving traffic. Crash and the rider falls, gets up, lifts the scooter and rides on. Missions, fights and multiplayer are not built yet.

## Run it

```
cd raat-riders
python3 -m http.server 8000
```

Open http://localhost:8000. Opening `index.html` directly as a file will not work, because browsers block 3D models loaded that way.

Drag to look around, scroll or pinch to zoom, keys 1 to 7 pick a rider. "Effects" switches each lighting effect on and off.

## Riding

| Action | Keyboard | Phone |
|---|---|---|
| Steer, gas, brake | W A S D or arrows, Space to brake | Left pad, Gas, Brake |
| Get on or off | E | Button on screen |
| Horn, reset, run, exit | H, R, Shift, Esc | Horn and Exit buttons |

Top speed is about 125 km/h. The map in the corner turns with you and shows the street name.

Physics and traffic checks: `node tools/test-phys.mjs` for the scooter, then `node tools/test-phys.mjs delhi` (or `mumbai`, `chandigarh`) for that city

## Files

| Path | What it does |
|---|---|
| `js/main.js` | Scene, riders, lights, camera, controls |
| `js/play.js` | Riding, walking, vehicles, map, chase camera, controls |
| `js/phys.js` | Physics: scooter, falling rider, collisions, traffic |
| `js/city.js` | The three city maps: roads, blocks, buildings, lanes, signals. Plain data, no drawing |
| `js/citymesh.js` | Draws a city, building blocks as you come near |
| `js/body.js` | Poses the riders |
| `js/materials.js` | Skin, cloth, wet road, snow, shop interiors |
| `js/post.js` | Ambient occlusion, motion blur, depth of field, bloom, colour grade |
| `js/street.js` | Shop signs, hoardings and lamp beams |
| `js/weather.js` | Sky, rain, snow, dust, steam, exhaust |
| `js/sound.js` | All sound, generated in code. Put real recordings in `SAMPLES` to replace a sound |
| `tools/` | Blender scripts that build the riders, scooter, auto-rickshaw, cars, motorbike, bus and truck |

## Credits

- three.js, MIT licence
- Wall and road textures, sky images: [Poly Haven](https://polyhaven.com), CC0
- Riders built with [MakeHuman](http://www.makehumancommunity.org) and MPFB. Base bodies, skins and most hair are CC0
- Clothes under CC BY, recoloured and resized for this game:
  - Elvaerwyn: hooded sweat jacket, untucked shirt
  - Mindfront: knitted sweater, trousers, biker boots, oxford shoes (CC BY 4.0)
  - punkduck: women's tight jeans, running shoes (CC BY 3.0), men's classic jeans (CC BY 4.0)
  - culturalibre: sneakers
- Clothes under CC0: MRT (ankle boots, wool trousers), Namuhekam (polo shirt), MakeHuman team (suit, work suit, shoes)
- Fonts: Khand, Mukta, Baloo 2, Baloo Paaji 2, SIL Open Font License

# Raat Riders (रात): art style

A realistic night street with seven riders and a scooter. This is the look for the open-world game; there is no gameplay yet.

## Run it

```
cd raat-riders
python3 -m http.server 8000
```

Open http://localhost:8000. Opening `index.html` directly as a file will not work, because browsers block 3D models loaded that way.

Drag to look around, scroll or pinch to zoom, keys 1 to 7 pick a rider. "Effects" switches each lighting effect on and off.

## Files

| Path | What it does |
|---|---|
| `js/main.js` | Scene, riders, lights, camera, controls |
| `js/materials.js` | Skin, cloth, wet road, snow, shop interiors |
| `js/post.js` | Ambient occlusion, motion blur, depth of field, bloom, colour grade |
| `js/street.js` | The street, signs, lamps, cables |
| `js/weather.js` | Sky, rain, snow, dust, steam, exhaust |
| `js/sound.js` | All sound, generated in code. Put real recordings in `SAMPLES` to replace a sound |
| `tools/` | Blender scripts that build the riders, scooter and auto-rickshaw |

## Credits

- three.js, MIT licence
- Street props, wall and road textures, sky images: [Poly Haven](https://polyhaven.com), CC0
- Riders built with [MakeHuman](http://www.makehumancommunity.org) and MPFB. Base bodies, skins and most hair are CC0
- Clothes under CC BY, recoloured and resized for this game:
  - Elvaerwyn: hooded sweat jacket, untucked shirt
  - Mindfront: knitted sweater, trousers, biker boots, oxford shoes (CC BY 4.0)
  - punkduck: women's tight jeans, running shoes (CC BY 3.0), men's classic jeans (CC BY 4.0)
  - culturalibre: sneakers
- Clothes under CC0: MRT (ankle boots, wool trousers), Namuhekam (polo shirt), MakeHuman team (suit, work suit, shoes)
- Fonts: Khand, Mukta, Baloo 2, Baloo Paaji 2, SIL Open Font License

# Maple syrup, 20-second spot

`maple-syrup.mp4`: 1920x1080, 30 fps, 20 s, silent.

Everything in the picture is computed by the code in `src/`: no assets, footage,
models, textures, or graphics/physics libraries. Only the C++ standard library,
OpenMP, and ffmpeg (for encoding) are used.

| Time | Shot |
|---|---|
| 0-6 s | Macro: a drop swells under a wooden dipper, necks, pinches off and falls |
| 6-14 s | The pour lands on the top pancake, spreads, and rolls over the edge |
| 14-20 s | Slow pull back to the whole stack |

## How it works

- `sim_drop.cpp`: drop formation. Axisymmetric free-surface solver: a chain of
  volume-conserving slices under gravity, viscosity and exact surface-energy
  gradients, including pinch-off and satellite droplets.
- `sim_pour.cpp`: the pour. 3D viscous MLS-MPM (particles + grid) with surface
  tension, colliding with the same stack geometry the renderer draws.
- `render.cpp`, `bvh.h`: path tracer. 8-wide BVH, refraction and wavelength-dependent
  absorption in the syrup, thin-lens depth of field, soft window lights, subsurface
  random walk in the butter, denoiser, tone curve.
- `scene.h`: shared procedural layout (pancakes, plate, butter, blueberries).

Run `./make.sh` to rebuild from scratch.

## Artistic liberties

- Both simulations are played back in slow motion; shot 1 uses a variable ramp.
- The syrup is thicker than room-temperature maple syrup (about 3-7 cm^2/s).
- Background bokeh is drawn analytically at the size the lens would give it.
- Light reaching food through syrup is absorbed but not bent, so there are no caustics.
- Where the simulated film thins to less than a grid cell on the pancake sides, the renderer
  keeps a glossy syrup coat on every spot the syrup has already touched.
- Shot 1 blends between saved solver snapshots, since slow motion runs finer than they do.

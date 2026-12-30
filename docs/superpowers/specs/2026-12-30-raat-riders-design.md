# Raat Riders: design

**Intent.** A browser open-world two-wheeler game in Indian cities at night. The player can ride anywhere, take delivery and bike-taxi jobs, fight other riders, or join a match. It is separate from PARTHGG Rush.

**Look.** Realistic: PBR materials, skin scattering, wet-road reflections, volumetric light, motion blur, colour grade. Always evening or night. Weather: after rain, rain, snow, fog.

**Must feel real.** Crashes throw the rider off with a ragdoll; the rider gets up and picks the scooter up. Fights are close and balanced.

**Must not.** Copy names, brands or characters from the game that inspired it.

## Approaches considered

| Way | Trade-off |
|---|---|
| three.js in the browser (picked) | Opens from a link on any device. Detail is limited by download size and phone GPUs |
| Unity or Unreal | More detail available, but a large install or slow web build |
| Stylised low-poly | Fastest, but the request is for realism |

## Order of work

1. Art style: riders, scooter, street, weather, sound (this step; needs approval)
2. Riding physics, crash, ragdoll, get up, pick up the scooter
3. First city district with traffic and free roam
4. Delivery and bike-taxi jobs, then street fights
5. The other two cities (Delhi, Mumbai, Chandigarh in total)
6. Quick matches, multiplayer and team deathmatch (needs public hosting)

## Left to the builder

Frame-rate targets, city layout, controls and network details, each settled at its own step.

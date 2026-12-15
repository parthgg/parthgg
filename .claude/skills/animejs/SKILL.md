---
name: animejs
description: Animate CSS, SVG, DOM, Canvas and WebGL values with Anime.js – timelines, staggers, easing. Use for web animations with sequencing and stagger effects, or when a project imports animejs.
---

# Anime.js

Source: https://github.com/juliangarnier/anime (MIT). Docs: https://animejs.com/documentation

A fast, lightweight animation engine for the web. Works with CSS, SVG, HTML, WebGL, WebGPU and Canvas2D objects. Imported as ES modules.

## When to use
- Choreographed web animations: staggers, timelines, SVG path/morph effects, looping UI motion.
- Animating plain JS object values that you then draw to a canvas.

## Install
```bash
npm install animejs
```

## Minimal example
```js
import { animate, stagger } from 'animejs';

animate('.square', {
  x: 320,
  rotate: { from: -180 },
  duration: 1250,
  delay: stagger(65, { from: 'center' }),
  ease: 'inOutQuint',
  loop: true,
  alternate: true,
});
```

## Pitfalls
- Major versions break APIs. v3 used a default `anime({...})` call with `targets` and `easing`; v4+ uses named imports (`animate`, `stagger`, `createTimeline`...) with `ease`. A v5 has been released; check the installed version in `package.json` and the release notes before writing code, and don't mix examples from different versions.
- Durations are in milliseconds.
- Use transforms (`x`, `y`, `scale`, `rotate`) over `left`/`top` for performance.
- Confirm exact option names in the docs rather than guessing.

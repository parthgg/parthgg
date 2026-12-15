---
name: lottie-web
description: Play After Effects animations exported as Lottie JSON (Bodymovin) on the web with lottie-web. Use when embedding or controlling .json/Lottie animations in a page, or when a project imports lottie-web.
---

# Lottie for Web (lottie-web)

Source: https://github.com/airbnb/lottie-web (MIT). Docs: https://airbnb.io/lottie/

Renders Adobe After Effects animations exported as JSON with the Bodymovin plugin, using SVG, Canvas or HTML renderers.

## When to use
- A designer supplies a Lottie `.json` file (from After Effects/Bodymovin or LottieFiles) and it must play in the browser.
- Not for authoring animation in code; use Motion, Anime.js etc. for that. Remotion also has Lottie support (see `remotion-markup` skill, `lottie.md`).

## Install
```bash
npm install lottie-web
```

## Minimal example
```js
import lottie from 'lottie-web'

const anim = lottie.loadAnimation({
  container: document.getElementById('anim'), // DOM element to render into
  renderer: 'svg',          // 'svg' | 'canvas' | 'html'
  loop: true,               // true | false | number
  autoplay: true,
  path: '/animations/data.json',  // or animationData: <imported JSON object>
})

anim.setSpeed(1.5)
anim.playSegments([0, 60], true)
```

## Instance methods
`play()`, `stop()`, `pause()`, `setSpeed(n)`, `goToAndStop(value, isFrame)`, `goToAndPlay(value, isFrame)`, `setDirection(1 | -1)`, `playSegments(segments, force)`, `setSubframe(bool)`, `getDuration(inFrames)`, `destroy()`.

## Pitfalls
- `path` and `animationData` are mutually exclusive.
- If the animation has repeaters and you call `loadAnimation` several times with the same `animationData`, deep-clone the object each time.
- Call `destroy()` when the element unmounts (React/Vue) to avoid leaks.
- If the export uses images, ship the exported `images/` folder alongside the JSON.
- Some After Effects features are unsupported; check the supported-features list in the docs when something renders wrong.

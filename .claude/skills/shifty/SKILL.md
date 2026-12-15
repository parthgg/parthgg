---
name: shifty
description: Low-level, promise-based tweening engine for TypeScript/JavaScript (Shifty). Use when building your own animation tool or needing a tiny tween primitive with playback control and lifecycle hooks, or when a project imports shifty.
---

# Shifty

Source: https://github.com/jeremyckahn/shifty (MIT). Docs: https://jeremyckahn.github.io/shifty/doc/

A lightweight tweening engine meant to be wrapped by higher-level tools. Provides fast tweens, per-tween playback control, lifecycle hooks and Promise support for async/await. Works in browsers and Node.

## When to use
- You need a minimal tween primitive (e.g. inside a custom animation system or a canvas renderer).
- For full UI animation features prefer Motion or Anime.js.

## Install
```bash
npm install shifty
```

## Minimal example
```js
import { tween } from 'shifty'

const el = document.querySelector('#tweenable')

const { tweenable } = await tween({
  from: { scale: 1, x: 0 },
  to: { x: 200 },
  duration: 500,
  easing: 'easeInOutQuad',
  render: ({ scale, x }) => {
    el.style.transform = `translateX(${x}px) scale(${scale})`
  },
})

await tweenable.tween({ to: { x: 0 } })      // reuse the same tweenable
await tweenable.tween({ to: { scale: 3 } })
```

## Pitfalls
- Shifty does not touch the DOM itself; all drawing happens in your `render` callback.
- Durations are in milliseconds.
- In Jest, Shifty can leave an open handle; in test setup call `shouldScheduleUpdate(false)` in `afterAll`.
- v3 has breaking changes from v2 (v2 is the legacy branch, needed only for Internet Explorer).

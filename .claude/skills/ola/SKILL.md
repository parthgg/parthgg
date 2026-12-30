---
name: ola
description: Smoothly interpolate numbers in real time with Ola, a tiny tweening library that stays smooth when the target changes mid-transition. Use for following a cursor, live sensor/graph values, or many independent smoothed values.
---

# Ola

Source: https://github.com/franciscop/ola (MIT)

Ola smoothly interpolates ("inbetweens") numbers over time. You set a target and read the current value whenever you need it; it is computed lazily from math, with no tick loop. Changing the target mid-transition stays smooth, with no harsh corners.

## When to use
- A value whose target changes often (cursor follow, live data, sliders) and must glide smoothly.
- Many independent animated numbers (e.g. 1000 dots).
- Not a timeline or sequencing tool; use Anime.js, Motion or TweenJS for choreography.

## Install
```bash
npm install ola
```

## Minimal example
```js
import Ola from "ola";

const pos = Ola({ x: 0, y: 0 }, 300);        // initial values, transition ms (default 300)

window.addEventListener("click", (e) => pos.set({ x: e.pageX, y: e.pageY }));

function frame() {
  ball.style.transform = `translate(${pos.x}px, ${pos.y}px)`;  // read = current value
  requestAnimationFrame(frame);
}
frame();
```

## API
- Create: `Ola(initial, time = 300)`; `initial` is a number, an object of numbers or an array of numbers.
- Update: `pos.set({ x: 100 })`, `pos.x = 100`, or `arr[i] = n`. `pos.set(values, ms)` also changes the duration for later transitions.
- Read: `pos.x`, `pos.get("x")`, `arr[i]`. `pos.$x` is the final target; `pos._x` holds transition details.

## Pitfalls
- Updates are not instant: reading right after `set` returns the old value.
- `Ola(20)` is an alias for `Ola({ value: 20 })`, so read and write `.value`. Don't mix both styles.
- You still need your own render loop (`requestAnimationFrame`) to paint; Ola only supplies values.
- Keep numbers reasonable (well under `Number.MAX_VALUE / 10`).

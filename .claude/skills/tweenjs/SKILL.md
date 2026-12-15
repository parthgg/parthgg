---
name: tweenjs
description: Chain tweens of object and CSS properties with CreateJS TweenJS (Tween, Timeline, Ease), often alongside EaselJS. Use when a project already uses CreateJS/EaselJS or Animate CC HTML5 output.
---

# TweenJS (CreateJS)

Source: https://github.com/CreateJS/TweenJS (MIT). Docs: http://createjs.com/docs/tweenjs/

A simple tweening library from the CreateJS suite. Built to work with EaselJS but not dependent on it. Tweens numeric object properties and CSS style properties with a chainable API.

## When to use
- Existing CreateJS/EaselJS projects or Adobe Animate HTML5 Canvas exports.
- For new projects, Motion, Anime.js or Shifty are more actively developed choices.

## Install
```bash
npm install tweenjs            # stable 1.0.x
# npm install @createjs/tweenjs  # 2.0 line, still beta
```
or load `tweenjs.min.js` from the CreateJS CDN (https://code.createjs.com/), which exposes a global `createjs`.

## Minimal example
```js
createjs.Tween.get(myTarget)
  .to({ x: 300 }, 400)
  .set({ label: 'hello!' })
  .wait(500)
  .to({ alpha: 0, visible: false }, 1000)
  .call(onComplete)
```
Options (second argument, all default false): `loop`, `useTicks` (duration in ticks instead of ms), `css`, `ignoreGlobalPause`.
```js
createjs.Tween.get(target, { loop: true, css: true }).to({ opacity: 0 }, 500, createjs.Ease.quadOut)
createjs.Tween.get(target, null, true)   // third arg true: remove existing tweens on target
```

## Key classes
- `Tween`: one chained tween. Steps (`to`, `wait`) have durations; actions (`call`, `set`, `play`, `pause`) run between steps.
- `Timeline`: groups tweens for shared control.
- `Ease`: easing functions taking a single 0–1 ratio.

## Pitfalls
- Actions run in order but not at precise times; tweens that `play`/`pause` each other can give indeterminate results.
- Tweens are driven by `createjs.Ticker`; if nothing updates, check the Ticker is running and that a stage `update()` happens on tick when using EaselJS.
- The npm package name and module format differ from the CDN global; check which one the project uses.

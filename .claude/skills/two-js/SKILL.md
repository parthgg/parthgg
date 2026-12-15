---
name: two-js
description: Draw and animate 2D vector graphics with Two.js, one API that renders to SVG, Canvas2D or WebGL (and headless in Node). Use for renderer-agnostic 2D drawings and generative animation, or when a project imports two.js.
---

# Two.js

Source: https://github.com/jonobr1/two.js (MIT). Docs: https://two.js.org/docs/two/

A 2D drawing API for modern browsers that is renderer agnostic: the same scene renders with SVG, Canvas2D or WebGL. Can also run headless in Node with `canvas`.

## When to use
- Generative art, 2D shape animation, or drawings that may need to switch renderer.
- For interactive editors with drag/drop and events per shape, Konva is usually a better fit.

## Install
```bash
npm install two.js
```

## Minimal example
```js
import Two from 'two.js'

const two = new Two({ fullscreen: true, autostart: true }).appendTo(document.body)
const rect = two.makeRectangle(two.width / 2, two.height / 2, 50, 50)

two.bind('update', () => {
  rect.rotation += 0.001
})
```
Choose a renderer with `new Two({ type: Two.Types.canvas })` (or `svg`, `webgl`).

## Headless (Node) rendering
```js
const { createCanvas, Image } = require('canvas')
const Two = require('two.js')
const canvas = createCanvas(800, 600)
Two.Utils.polyfill(canvas, Image)
const two = new Two({ width: 800, height: 600, domElement: canvas })
two.makeRectangle(400, 300, 50, 50).fill = 'rgb(255, 100, 100)'
two.render()
// canvas.toBuffer('image/png') -> write a frame
```

## Pitfalls
- In React, clean up on unmount: `two.unbind('update')`, `two.pause()`, and remove `two.renderer.domElement`.
- `rotation` is in radians.
- `two.load()` sanitizes SVG (strips stylesheets and active content); `two.interpret()` does not, so use it only with trusted DOM nodes.
- The main import pulls in every module; there is no real tree shaking yet.

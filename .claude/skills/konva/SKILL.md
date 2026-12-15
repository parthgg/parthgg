---
name: konva
description: Build interactive 2D canvas graphics with Konva – scene graph of shapes with events, drag and drop, transforms, animation and export (plus react-konva, vue-konva, svelte-konva, ng2-konva). Use for canvas editors, whiteboards, diagrams, annotation tools, or when a project imports konva.
---

# Konva

Source: https://github.com/konvajs/konva (MIT). Docs: https://konvajs.org/docs/ · API: https://konvajs.org/api/Konva.html

A 2D canvas framework with a scene graph: each shape has its own events, dragging, transforms, animation, caching and export.

## When to use
- Design editors, whiteboards, diagrams, image annotation/cropping, interactive maps.
- Framework bindings: `react-konva`, `vue-konva`, `svelte-konva`, `ng2-konva`.

## Install
```bash
npm install konva
# Node rendering also needs a backend: canvas, skia-canvas or @napi-rs/canvas
```

## Minimal example
```js
import Konva from 'konva'

const stage = new Konva.Stage({ container: 'app', width: 600, height: 400 })
const layer = new Konva.Layer()
const box = new Konva.Rect({ x: 50, y: 50, width: 120, height: 80, fill: '#00a8e8', draggable: true })
layer.add(box)
stage.add(layer)

// Tween a property
box.to({ x: 300, rotation: 45, duration: 0.6, easing: Konva.Easings.EaseInOut })

// Frame-by-frame animation
const anim = new Konva.Animation((frame) => {
  box.rotation((frame.time / 10) % 360)
}, layer)
anim.start()

// Export
const png = stage.toDataURL({ pixelRatio: 2 })
```

## Pitfalls
- Shapes go in Layers, Layers go in the Stage. Each Layer is its own canvas, so keep the layer count small (a few, not one per shape).
- Tween `duration` is in seconds; `Konva.Animation` frame times are in ms.
- For many static shapes, use `shape.cache()` or `listening(false)` to keep things fast.
- Use `Konva.Transformer` for resize/rotate handles instead of building your own.
- Smaller bundles: `import Konva from 'konva/lib/Core'` and import only the shapes/filters you need.
- In TypeScript, include `"dom"` in `compilerOptions.lib`.

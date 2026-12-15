---
name: lume
description: Build interactive 2D/3D scenes with LUME's HTML custom elements (<lume-scene>, <lume-box>, ...) rendered with CSS3D and/or WebGL (Three.js underneath). Use when making 3D web scenes declaratively in HTML or when a project imports lume.
---

# LUME

Source: https://github.com/lume/lume (MIT). Docs: https://docs.lume.io

A toolkit of HTML custom elements for rich, interactive 2D and 3D experiences, powered by CSS3D, WebGL (Three.js), or both. Works in plain HTML or with frameworks (Solid, React, etc.).

## When to use
- Declarative 3D scenes in HTML: models (glTF, FBX, OBJ...), lights, cameras, mixed DOM + WebGL.
- For flat 2D canvas work use Konva or Two.js; for full imperative 3D control use Three.js directly.

## Install
```bash
npm install lume
```
LUME is ESM-only (`"type": "module"`). Without a bundler, use an import map so `import 'lume'` resolves.

## Minimal example
```html
<lume-scene webgl style="width: 100%; height: 100%">
  <lume-ambient-light intensity="0.5"></lume-ambient-light>
  <lume-point-light position="200 -200 200" intensity="1"></lume-point-light>
  <lume-camera-rig distance="600"></lume-camera-rig>
  <lume-box id="box" size="100 100 100" mount-point="0.5 0.5 0.5" color="deeppink"></lume-box>
</lume-scene>

<script type="module">
  import 'lume'   // registers the <lume-*> elements

  const box = document.getElementById('box')
  // Function form runs every frame and returns the new value (degrees)
  box.rotation = (x, y, z) => [x, y + 1, z]
</script>
```

## Key ideas
- Attributes take space-separated vectors: `position="x y z"`, `size`, `rotation`, `scale`.
- `align-point` / `mount-point` (0–1 per axis) position children relative to the parent.
- `Motor.addRenderTask(fn)` runs code every frame; an element's `.three` gives the underlying Three.js object.
- Add `webgl` to `<lume-scene>` for WebGL rendering; without it, CSS3D is used.

## Pitfalls
- LUME is still pre-1.0 (alpha versions); element and attribute names can change. Check the docs/examples for the installed version.
- Give the scene a real size (the parent needs width/height), or nothing shows.
- The scene re-draws only when something changes; force redraws for external Three.js objects with `scene.drawScene()` inside a render task.

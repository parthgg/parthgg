---
name: motion-canvas
description: Build programmatic vector animations and explainer videos with Motion Canvas (TypeScript generators plus a live-preview editor). Use for code-driven animations synced to voice-over, or when a project uses @motion-canvas packages.
---

# Motion Canvas

Source: https://github.com/motion-canvas/motion-canvas (MIT). Docs: https://motion-canvas.io/docs/quickstart

Motion Canvas is a TypeScript library that describes animations with generator functions, plus a browser editor (Vite) that previews them in real time. It suits informative vector animations synced to a voice-over.

## When to use
- Explainer or tutorial videos built from code (shapes, text, code blocks, diagrams).
- The project already has `@motion-canvas/core` / `@motion-canvas/2d` in `package.json`.
- Prefer Remotion (see the `remotion-*` skills) when the video is React-component based; prefer Manim for math-heavy Python scenes.

## Set up
```bash
npm init @motion-canvas@latest   # needs Node 16+; prompts for name, TS/JS, exporters
cd <project-path>
npm install
npm start                        # editor at http://localhost:9000/
```
Pick the "Video (FFmpeg)" exporter if you want a finished video instead of an image sequence.

## Minimal scene
`src/scenes/example.tsx`:
```tsx
import {makeScene2D, Circle} from '@motion-canvas/2d';
import {all, createRef} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  const circle = createRef<Circle>();
  view.add(<Circle ref={circle} x={-300} width={140} height={140} fill="#e13238" />);

  yield* all(
    circle().position.x(300, 1).to(-300, 1),
    circle().fill('#e6a700', 1).to('#e13238', 1),
  );
});
```
`src/project.ts`:
```ts
import {makeProject} from '@motion-canvas/core';
import example from './scenes/example?scene';

export default makeProject({scenes: [example]});
```

## Key ideas
- A scene is `makeScene2D(function* (view) { ... })`. Use `yield*` to wait for an animation; `all(...)` runs animations in parallel, `sequence`/`chain` run them in order.
- Signals: `node().prop(value, seconds)` tweens a property; `.to(next, seconds)` chains another tween.
- Use `createRef<T>()` and call `ref()` to reach a node.

## Pitfalls
- The `?scene` suffix on the scene import is required; the editor will not work without it.
- Forgetting `yield*` (plain `yield` or no yield) means the animation never plays.
- Durations are in seconds, not milliseconds.
- Check the docs for the current API before writing larger scenes; do not guess node props.

---
name: motion
description: Animate UI in React, Vue or vanilla JS with Motion (formerly Framer Motion) – springs, gestures, layout and scroll animations. Use when adding web UI animation or when a project imports motion, motion/react, motion-v or framer-motion.
---

# Motion (formerly Framer Motion)

Source: https://github.com/motiondivision/motion (MIT). Docs: https://motion.dev/docs

A hybrid animation engine (JS + native browser APIs) for React, vanilla JavaScript and Vue. Includes gestures, springs, layout transitions, scroll-linked effects and timelines.

## When to use
- UI and component animation in web apps (enter/exit, hover/tap, layout changes, scroll effects).
- For a video render pipeline use Remotion instead; for canvas scene graphs use Konva or Two.js.

## Install
```bash
npm install motion      # React and vanilla JS
npm install motion-v    # Vue
```

## Minimal examples
React:
```jsx
import { motion } from "motion/react"

export function Box() {
  return <motion.div animate={{ x: 100 }} transition={{ type: "spring" }} />
}
```
Vanilla JS:
```js
import { animate } from "motion"
animate("#box", { x: 100 })
```
Vue:
```vue
<script setup>
import { motion } from "motion-v"
</script>
<template><motion.div :animate="{ x: 100 }" /></template>
```

## Pitfalls
- Framer Motion is now Motion: import from `motion/react`, not `framer-motion`, in new code. Migrate old imports when touching a file.
- Exit animations in React need `<AnimatePresence>` around the conditionally rendered element.
- Prefer transforms (`x`, `y`, `scale`, `rotate`) and `opacity` for smooth, GPU-accelerated animation.
- Respect reduced motion (`useReducedMotion` / `MotionConfig reducedMotion="user"`).
- Some examples and APIs on motion.dev are part of paid Motion+; check before relying on them.
- Motion also publishes its own agent skill and docs MCP server (`npx motion-ai`, `https://mcp.motion.dev`, `https://motion.dev/llms.txt`). Use the llms.txt or docs to confirm current APIs; only install their kit if the user asks.

---
name: gifenc
description: Encode animated GIFs in the browser or Node with gifenc (fast pure-JS encoder with quantize/applyPalette). Use when exporting canvas frames or generated animations to a GIF file.
---

# gifenc

Source: https://github.com/mattdesl/gifenc (MIT)

A fast, small, pure-JavaScript GIF encoder for browser and Node (ESM + CJS). Supports animation, transparency, per-frame palettes and web workers. Includes a fast color quantizer and palette mapper.

## When to use
- Turning canvas frames (Konva, Two.js, Canvas2D, p5, etc.) into an animated GIF client-side or in Node.
- Best for flat, vector-style graphics. There is no dithering, so photos and video look banded; use FFmpeg for those.

## Install
```bash
npm install gifenc
```

## Minimal animated GIF from a canvas
```js
import { GIFEncoder, quantize, applyPalette } from 'gifenc'

const gif = GIFEncoder()
for (let i = 0; i < frameCount; i++) {
  drawFrame(ctx, i)                                   // your drawing code
  const { data, width, height } = ctx.getImageData(0, 0, w, h)
  const palette = quantize(data, 256)                 // RGBA -> <=256 colors
  const index = applyPalette(data, palette)           // pixels -> palette indices
  gif.writeFrame(index, width, height, { palette, delay: 1000 / 30 })
}
gif.finish()                                           // required end-of-stream
const bytes = gif.bytes()                              // Uint8Array GIF file

// Browser download
const url = URL.createObjectURL(new Blob([bytes], { type: 'image/gif' }))
```

## API notes
- `quantize(rgba, maxColors, { format })`: `format` is `"rgb565"` (default), `"rgb444"` (faster) or `"rgba4444"` (alpha).
- `applyPalette(rgba, palette, format)`: use the same format as `quantize`.
- `writeFrame(index, w, h, opts)`: `palette` (required on first frame), `delay` (ms), `repeat` (0 forever, -1 once, n times), `transparent`, `transparentIndex`, `dispose`.
- `bytes()` copies; `bytesView()` does not.

## Pitfalls
- Forgetting `gif.finish()` produces a broken file.
- For transparency, quantize with `rgba4444`, then set `transparent: true` and the right `transparentIndex`.
- GIF delays are stored in hundredths of a second, so very small delays get rounded and browsers clamp very fast frames.
- For many large frames, encode in web workers to keep the UI responsive.

---
name: manim
description: Create precise math and explainer animations in Python with Manim Community Edition (3Blue1Brown style). Use for math, physics or algorithm explainer videos, or when a project imports from manim.
---

# Manim (Community Edition)

Source: https://github.com/ManimCommunity/manim (MIT). Docs: https://docs.manim.community/

Python animation engine for explanatory math videos. Scenes are Python classes rendered to video by the `manim` CLI.

## When to use
- Math, geometry, graphs, equations (LaTeX) and algorithm explainers.
- For JS/TS projects prefer Motion Canvas or Remotion.

## Install
Follow the OS-specific guide: https://docs.manim.community/en/stable/installation.html (needs system dependencies such as FFmpeg; LaTeX for `MathTex`/`Tex`). A Docker image `manimcommunity/manim` also exists. Try online at https://try.manim.community/.

## Minimal scene
`example.py`:
```python
from manim import *

class SquareToCircle(Scene):
    def construct(self):
        circle = Circle()
        square = Square()
        square.flip(RIGHT)
        square.rotate(-3 * TAU / 8)
        circle.set_fill(PINK, opacity=0.5)

        self.play(Create(square))
        self.play(Transform(square, circle))
        self.play(FadeOut(square))
```
Render:
```bash
manim -p -ql example.py SquareToCircle   # -p preview, -ql low quality (fast)
```
Useful flags: `-s` last frame only, `-n <n>` skip to the n-th animation, `-qh` / `-qk` higher quality.

## Pitfalls
- ManimCE and 3b1b/manim (ManimGL) are different packages with different APIs and install steps. Use `from manim import *` (CE); don't copy ManimGL code (`from manimlib import *`).
- `Tex`/`MathTex` fail without a LaTeX install.
- After `Transform(a, b)`, keep referring to `a` (it now looks like `b`); use `ReplacementTransform` if you want `b` on screen.
- Render low quality while iterating, high quality only at the end.

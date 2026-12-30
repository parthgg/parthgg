# parthgg

## Claude Code skills: animation and motion

This repo ships [Agent Skills](https://code.claude.com/docs/en/skills) in
[`.claude/skills/`](.claude/skills/). Claude Code loads them automatically when you work
in this repo, and picks the right one based on what you ask (or call one directly,
e.g. `/remotion-create`, `/konva`).

To use them in another project, copy the folders you want into that project's
`.claude/skills/`, or into `~/.claude/skills/` to have them everywhere.

| Skill | Library | Use it for |
| --- | --- | --- |
| `remotion-*` (14 skills) | [Remotion](https://github.com/remotion-dev/skills) | Videos made with React: create, markup, captions, render, studio, maps, upgrade, and more. Official skills from Remotion; start with `remotion-best-practices`. |
| `motion-canvas` | [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | Code-driven explainer animations in TypeScript with a live editor |
| `motion` | [Motion](https://github.com/motiondivision/motion) | UI animation in React, Vue and JS (formerly Framer Motion) |
| `animejs` | [Anime.js](https://github.com/juliangarnier/anime) | Web animations with timelines and staggers |
| `ola` | [Ola](https://github.com/franciscop/ola) | Smoothly interpolating live numbers |
| `shifty` | [Shifty](https://github.com/jeremyckahn/shifty) | Minimal, promise-based tweening engine |
| `tweenjs` | [TweenJS](https://github.com/CreateJS/TweenJS) | Chained tweens in CreateJS/EaselJS projects |
| `two-js` | [Two.js](https://github.com/jonobr1/two.js) | 2D drawing on SVG, Canvas or WebGL |
| `konva` | [Konva](https://github.com/konvajs/konva) | Interactive canvas editors, whiteboards, diagrams |
| `lume` | [LUME](https://github.com/lume/lume) | 3D scenes with HTML custom elements |
| `lottie-web` | [lottie-web](https://github.com/airbnb/lottie-web) | Playing After Effects / Lottie JSON animations |
| `manim` | [Manim](https://github.com/ManimCommunity/manim) | Math explainer videos in Python |
| `gifenc` | [gifenc](https://github.com/mattdesl/gifenc) | Exporting frames to animated GIFs |

Licensing and sources: see [`.claude/skills/THIRD_PARTY.md`](.claude/skills/THIRD_PARTY.md).
The Remotion skills are copied from Remotion's repo, which has no license file;
the other 12 are short notes written for this repo from each library's MIT-licensed docs.

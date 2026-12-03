import React from "react";
import { AbsoluteFill, Audio, Composition, OffthreadVideo, Sequence, interpolate, staticFile } from "remotion";
import script from "../public/script.json";
import { FPS, H, W, clamp } from "./theme";
import {
  CtaScene,
  HookScene,
  IolScene,
  LifestyleScene,
  NightScene,
  RetinaScene,
  RightScene,
  ToricScene,
  TypesScene,
} from "./scenes";
import { Subtitle, Watermark } from "./ui";
import { SHOW_CAPTIONS, SHOW_TEXT } from "./theme";
import { Caption, PunjabiCaptions } from "./captions";
import { BrollScene } from "./broll";

/** A b-roll cut inside one voice line: starts `at` seconds into the line, plays clip seconds [start,end]. */
type Shot = { src: string; at: number; start: number; end: number };
type Beat = {
  id: string;
  roman: string;
  dur: number;
  broll?: string;
  brollStart?: number;
  brollEnd?: number;
  brollMode?: "full" | "backdrop";
  shots?: Shot[];
  captions?: Caption[];
};

const SCENES: Record<string, React.FC> = {
  hook: HookScene,
  iol: IolScene,
  types: TypesScene,
  retina: RetinaScene,
  toric: ToricScene,
  night: NightScene,
  lifestyle: LifestyleScene,
  right: RightScene,
  cta: CtaScene,
};

const TAIL = 0.25; // breathing room after each line (s)
const END = 145; // outro.mp4: brand outro from the Bajwa gynae reel (3.3s + 1.5s hold)

const timeline = () => {
  let from = 0;
  return (script as Beat[]).map((b) => {
    const vo = Math.ceil(b.dur * FPS);
    const len = Math.ceil((b.dur + TAIL) * FPS);
    const item = { ...b, from, len, vo };
    from += len;
    return item;
  });
};

const total = () => {
  const t = timeline();
  const last = t[t.length - 1];
  return last.from + last.len + END;
};

export const MyComposition = () => (
  <Composition
    id="BajwaEyeReel"
    component={Reel}
    durationInFrames={total()}
    fps={FPS}
    width={W}
    height={H}
  />
);

export const Reel: React.FC = () => {
  const t = timeline();
  const endFrom = t[t.length - 1].from + t[t.length - 1].len;
  const dur = endFrom + END;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio
        src={staticFile("pad.mp3")}
        volume={(f) => interpolate(f, [0, 20, dur - 30, dur], [0, 0.22, 0.22, 0], clamp)}
      />
      {t.map((b) => {
        const Scene = SCENES[b.id];
        return (
          <Sequence key={b.id} from={b.from} durationInFrames={b.len} name={b.id}>
            {b.shots ? (
              b.shots.map((s, i) => {
                const from = Math.round(s.at * FPS);
                const next = i + 1 < b.shots!.length ? Math.round(b.shots![i + 1].at * FPS) : b.len;
                return (
                  <Sequence key={s.src + i} from={from} durationInFrames={next - from} name={`${b.id}-${i + 1}`}>
                    <BrollScene id={b.id} src={s.src} start={s.start} end={s.end} />
                  </Sequence>
                );
              })
            ) : b.broll && b.brollMode === "backdrop" ? (
              <>
                <BrollScene id={b.id} src={b.broll} start={b.brollStart} end={b.brollEnd} blur={14} headline={false} />
                <LifestyleScene bg="transparent" />
              </>
            ) : b.broll ? (
              <BrollScene id={b.id} src={b.broll} start={b.brollStart} end={b.brollEnd} />
            ) : (
              <Scene />
            )}
            {SHOW_TEXT ? <Subtitle text={b.roman} voFrames={b.vo} /> : null}
            {SHOW_CAPTIONS && b.captions ? <PunjabiCaptions captions={b.captions} /> : null}
            <Watermark />
            <Audio src={staticFile(`vo_${b.id}.mp3`)} />
          </Sequence>
        );
      })}
      <Sequence from={endFrom} durationInFrames={END} name="end">
        <OffthreadVideo src={staticFile("outro.mp4")} muted style={{ width: "100%", height: "100%" }} />
      </Sequence>
    </AbsoluteFill>
  );
};

import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  random,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { C, FONT, clamp } from "./theme";

export type Seg = { t: string; c?: string };

/** Slow cinematic push-in + fade, applied to every scene like the reference's b-roll. */
export const Shot: React.FC<{
  children: React.ReactNode;
  bg?: string;
  push?: number;
}> = ({ children, bg = C.bg, push = 0.08 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          scale: interpolate(frame, [0, durationInFrames], [1, 1 + push], clamp),
          opacity: interpolate(frame, [0, 8], [0, 1], clamp),
        }}
      >
        {children}
      </AbsoluteFill>
      <Vignette />
      <Grain />
    </AbsoluteFill>
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.75) 100%)",
      pointerEvents: "none",
    }}
  />
);

export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: 0.09, mixBlendMode: "overlay" }}>
      <svg width="100%" height="100%">
        <filter id="g">
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.9"
            numOctaves="2"
            seed={frame % 17}
          />
        </filter>
        <rect width="100%" height="100%" filter="url(#g)" />
      </svg>
    </AbsoluteFill>
  );
};

/** Big kinetic headline near the top. */
export const Headline: React.FC<{ segs: Seg[]; delay?: number; top?: number }> = ({
  segs,
  delay = 4,
  top = 230,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 70,
        right: 70,
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: 78,
        lineHeight: 1.12,
        whiteSpace: "pre-line",
        letterSpacing: -1.5,
        color: C.text,
        textShadow: "0 6px 30px rgba(0,0,0,0.65)",
        opacity: interpolate(frame, [delay, delay + 10], [0, 1], clamp),
        translate: interpolate(frame, [delay, delay + 14], ["0px 40px", "0px 0px"], {
          ...clamp,
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      {segs.map((s, i) => (
        <span key={i} style={{ color: s.c ?? C.text }}>
          {s.t}
        </span>
      ))}
    </div>
  );
};

/** Roman-Urdu subtitle, chunked across the scene. */
export const Subtitle: React.FC<{ text: string; voFrames: number }> = ({
  text,
  voFrames,
}) => {
  const frame = useCurrentFrame();
  const words = text.split(" ");
  const per = 5;
  const chunks: string[] = [];
  for (let i = 0; i < words.length; i += per) chunks.push(words.slice(i, i + per).join(" "));
  // weight by characters so chunk timing follows speech roughly
  const total = chunks.reduce((a, c) => a + c.length, 0);
  let acc = 0;
  let idx = chunks.length - 1;
  for (let i = 0; i < chunks.length; i++) {
    acc += chunks[i].length;
    if (frame < (acc / total) * voFrames) {
      idx = i;
      break;
    }
  }
  return (
    <div
      style={{
        position: "absolute",
        bottom: 300,
        left: 80,
        right: 80,
        textAlign: "center",
      }}
    >
      <span
        style={{
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 46,
          color: "#fff",
          background: "rgba(0,0,0,0.55)",
          padding: "10px 22px",
          borderRadius: 14,
          lineHeight: 1.5,
          boxDecorationBreak: "clone",
          WebkitBoxDecorationBreak: "clone",
        }}
      >
        {chunks[idx]}
      </span>
    </div>
  );
};

export const Watermark: React.FC = () => (
  <div
    style={{
      position: "absolute",
      bottom: 150,
      width: "100%",
      textAlign: "center",
      fontFamily: FONT,
      fontWeight: 700,
      fontSize: 30,
      letterSpacing: 1,
      color: "rgba(255,255,255,0.55)",
    }}
  >
    bajwahospital.in · Bajwa Hospital, Batala
  </div>
);

/** Floating glowing dust, gives depth to the dark scenes. */
export const Dust: React.FC<{ color?: string; n?: number }> = ({
  color = "rgba(143,208,255,0.45)",
  n = 40,
}) => {
  const frame = useCurrentFrame();
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {new Array(n).fill(0).map((_, i) => {
        const x = random(`x${i}`) * 1080;
        const y = (random(`y${i}`) * 1920 - frame * (0.4 + random(`s${i}`) * 1.2) + 1920 * 4) % 1920;
        const r = 1.5 + random(`r${i}`) * 4;
        return <circle key={i} cx={x} cy={y} r={r} fill={color} opacity={0.3 + random(`o${i}`) * 0.6} />;
      })}
    </svg>
  );
};

export const HEART_PATH =
  "M 0 250 C -50 200 -320 60 -320 -100 C -320 -230 -200 -300 -110 -300 C -50 -300 -15 -270 0 -230 C 15 -270 50 -300 110 -300 C 200 -300 320 -230 320 -100 C 320 60 50 200 0 250 Z";

/** Heartbeat scale: double "lub-dub" thump every `period` seconds. */
export const beat = (t: number, period = 0.85, amp = 0.06) => {
  const p = t % period;
  const thump = (x: number) => (x >= 0 ? Math.exp(-x * 18) : 0);
  return 1 + amp * Math.max(thump(p), 0.6 * thump(p - 0.2));
};

/** ECG path across the width with PQRST complexes. */
export const ecgPath = (y: number, spacing = 360, amp = 1) => {
  let d = `M -40 ${y}`;
  for (let x0 = 0; x0 < 1120; x0 += spacing) {
    d += ` L ${x0 + 60} ${y} q 15 ${-25 * amp} 30 0 L ${x0 + 120} ${y} l 10 ${20 * amp} l 14 ${-170 * amp} l 16 ${210 * amp} l 12 ${-60 * amp} L ${x0 + 200} ${y} q 30 ${-45 * amp} 60 0`;
  }
  return d + ` L 1120 ${y}`;
};

import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, SHOW_TEXT, clamp } from "./theme";
import { Grain, Headline, Seg, Vignette } from "./ui";

/** On-screen headline per beat, used when the scene is AI b-roll footage. */
export const BROLL_HEADLINES: Record<string, Seg[]> = {
  hook: [{ t: "Cataract surgery\nplanned?\n" }, { t: "Choose the lens wisely.", c: C.pinkSoft }],
  iol: [{ t: "A new artificial lens:\n" }, { t: "the IOL", c: C.sky }],
  types: [{ t: "Many lens types.\n" }, { t: "Pricier ≠ right for you", c: C.pinkSoft }],
  retina: [{ t: "Retina or glaucoma issue?\n" }, { t: "Simpler can be better.", c: C.greenSoft }],
  toric: [{ t: "High cylinder number?\n" }, { t: "A toric lens", c: C.pinkSoft }, { t: " can help" }],
  night: [{ t: "Drive a lot at night?\n" }, { t: "Glare & halos matter.", c: C.amber }],
  lifestyle: [{ t: "Your lens should match\n" }, { t: "your eyes & your life", c: C.sky }],
  right: [{ t: "The right lens fits\n" }, { t: "YOUR eyes", c: C.greenSoft }],
  cta: [{ t: "Questions to ask before\nchoosing your lens?\n" }, { t: "Comment “LENS”", c: C.pinkSoft }],
};

/**
 * Full-bleed AI b-roll clip with the reference reel's slow push-in, plus headline.
 * The [start,end] segment of the clip (seconds) is time-stretched to fill the scene.
 * (Source clips have the generator watermark removed with ffmpeg delogo.)
 */
export const BrollScene: React.FC<{
  id: string;
  src: string;
  start?: number;
  end?: number;
  blur?: number;
  headline?: boolean;
}> = ({ id, src, start = 0, end = 5.97, blur = 0, headline = true }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const rate = (end - start) / (durationInFrames / fps);
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          scale: interpolate(frame, [0, durationInFrames], [1.04, 1.12], clamp),
          opacity: interpolate(frame, [0, 6], [0, 1], clamp),
          filter: blur ? `blur(${blur}px) brightness(0.6)` : undefined,
        }}
      >
        <OffthreadVideo
          src={staticFile(src)}
          muted
          trimBefore={Math.round(start * fps)}
          playbackRate={rate}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>
      {/* darken top & bottom so text stays readable on any footage */}
      <AbsoluteFill
        style={{
          background:
            SHOW_TEXT
              ? "linear-gradient(180deg, rgba(0,0,0,0.72) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.7) 100%)"
              : "linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 80%, rgba(0,0,0,0.45) 100%)",
        }}
      />
      <Vignette />
      <Grain />
      {headline && SHOW_TEXT ? <Headline segs={BROLL_HEADLINES[id]} /> : null}
    </AbsoluteFill>
  );
};

import React from "react";
import { Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, clamp } from "./theme";

// Baloo Paaji 2 ExtraBold (SIL OFL), bundled locally so renders need no network.
export const fontFamily = "Baloo Paaji 2";
const fontHandle = delayRender("Loading Baloo Paaji 2");
Promise.all(
  [
    ["BalooPaaji2-ExtraBold-gurmukhi.woff2", "U+0951-0952, U+0964-0965, U+0A01-0A76, U+200C-200D, U+20B9, U+25CC, U+262C, U+A830-A839"],
    ["BalooPaaji2-ExtraBold-latin.woff2", "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"],
  ].map(([file, range]) => {
    const face = new FontFace(fontFamily, `url(${staticFile(`fonts/${file}`)}) format("woff2")`, { weight: "800", unicodeRange: range });
    document.fonts.add(face);
    return face.load();
  }),
).then(() => continueRender(fontHandle));

export type Caption = { text: string; start: number; end: number };

/** Words that get the brand pink highlight. */
const HIGHLIGHT = ["ਲੈਂਜ਼", "ਮੋਤੀਏ", "ਆਪ੍ਰੇਸ਼ਨ", "ਆਈ-ਓ-ਐੱਲ", "ਮਹਿੰਗਾ", "ਸਹੀ", "ਗਲੇਅਰ", "ਹੇਲੋਜ਼", "ਟੋਰਿਕ", "ਮੋਨੋਫੋਕਲ", "ਮਲਟੀਫੋਕਲ", "ਰੈਟੀਨਾ", "ਗਲੂਕੋਮਾ", "ਕਮੈਂਟ"];

/**
 * Reel-style Gurmukhi captions: one short phrase at a time, popping in,
 * placed above Instagram's bottom UI and clear of the right-hand buttons.
 */
export const PunjabiCaptions: React.FC<{ captions: Caption[] }> = ({ captions }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cap = captions.find((c) => t >= c.start && t < c.end);
  if (!cap) return null;
  const local = frame - Math.round(cap.start * fps);
  return (
    <div
      style={{
        position: "absolute",
        bottom: 330, // lower third, just above Instagram's username/caption overlay
        left: 80,
        right: 140,
        display: "flex",
        justifyContent: "center",
        textAlign: "center",
      }}
    >
      <div
        style={{
          fontFamily,
          fontWeight: 800,
          fontSize: 84,
          lineHeight: 1.25,
          color: "#fff",
          WebkitTextStroke: "10px rgba(0,0,0,0.9)",
          paintOrder: "stroke fill",
          textShadow: "0 8px 24px rgba(0,0,0,0.55)",
          scale: interpolate(local, [0, 5], [0.86, 1], { ...clamp, easing: Easing.bezier(0.2, 1.4, 0.4, 1) }),
          opacity: interpolate(local, [0, 3], [0, 1], clamp),
        }}
      >
        {cap.text.split(" ").map((w, i) => (
          <span key={i} style={{ color: HIGHLIGHT.includes(w) ? C.pinkSoft : "#fff" }}>
            {w}{" "}
          </span>
        ))}
      </div>
    </div>
  );
};

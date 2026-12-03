import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { C, FONT } from "./theme";

const stroke: React.CSSProperties = {
  WebkitTextStroke: "10px rgba(2,10,28,0.95)",
  paintOrder: "stroke fill",
  textShadow: "0 8px 24px rgba(0,0,0,0.6)",
};

/** 1080x1920 reel cover: logo + English headline on top. Headline sits inside Instagram's 3:4 grid crop (y 240-1680). */
export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ background: "#0b1a3a", fontFamily: FONT }}>
    {/* photo pushed down to open navy space for the headline */}
    <Img src={staticFile("thumb_base.png")} style={{ position: "absolute", top: 230, width: 1080, height: 1918 }} />
    <AbsoluteFill
      style={{
        background:
          "linear-gradient(180deg, #08142e 0%, rgba(8,20,46,0.95) 14%, rgba(10,29,61,0.55) 24%, rgba(10,29,61,0) 34%)",
      }}
    />
    {/* logo */}
    <div style={{ position: "absolute", top: 60, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#fff", borderRadius: 22, padding: "16px 32px", boxShadow: "0 10px 30px rgba(0,0,0,0.4)" }}>
        <Img src={staticFile("logo.png")} style={{ width: 420, display: "block" }} />
      </div>
    </div>
    {/* headline */}
    <div style={{ position: "absolute", left: 40, right: 40, top: 255, textAlign: "center", color: "#fff", fontWeight: 900, letterSpacing: -2 }}>
      <div style={{ fontSize: 118, lineHeight: 1.04, ...stroke }}>
        <span style={{ color: C.pinkSoft }}>Expensive</span> Lens
        <br />= Right Lens?
      </div>
      <div style={{ fontSize: 46, fontWeight: 700, letterSpacing: 0, marginTop: 16, color: "#e8eefc", ...stroke, WebkitTextStroke: "8px rgba(2,10,28,0.95)" }}>
        Watch this before cataract surgery
      </div>
    </div>
    {/* tag */}
    <div style={{ position: "absolute", top: 1540, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          background: C.pink,
          color: "#fff",
          fontSize: 46,
          fontWeight: 800,
          padding: "12px 40px",
          borderRadius: 999,
          boxShadow: "0 10px 30px rgba(0,0,0,0.35)",
        }}
      >
        Dr. Bajwa's Advice
      </div>
    </div>
  </AbsoluteFill>
);

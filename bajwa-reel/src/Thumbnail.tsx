import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { fontFamily } from "./captions";
import { C } from "./theme";

const stroke: React.CSSProperties = {
  WebkitTextStroke: "12px rgba(2,10,28,0.95)",
  paintOrder: "stroke fill",
  textShadow: "0 8px 24px rgba(0,0,0,0.6)",
};

/** 1080x1920 reel cover. Text sits in the lower area, inside Instagram's 3:4 grid crop (y 240-1680). */
export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ background: C.navy, fontFamily }}>
    <Img src={staticFile("thumb_base.png")} style={{ width: 1080, height: 1920, objectFit: "cover" }} />
    {/* navy fade so the headline reads over the kurta */}
    <AbsoluteFill
      style={{
        background:
          "linear-gradient(180deg, rgba(10,29,61,0) 55%, rgba(10,29,61,0.82) 67%, rgba(6,16,38,0.97) 86%, #050b18 100%)",
      }}
    />
    {/* tag */}
    <div style={{ position: "absolute", top: 300, right: 56, display: "flex" }}>
      <div
        style={{
          background: C.pink,
          color: "#fff",
          fontSize: 46,
          fontWeight: 800,
          padding: "10px 34px 4px",
          borderRadius: 999,
          boxShadow: "0 10px 30px rgba(231,29,78,0.45)",
        }}
      >
        ਡਾ. ਬਾਜਵਾ ਦੀ ਸਲਾਹ
      </div>
    </div>
    {/* headline */}
    <div style={{ position: "absolute", left: 40, right: 40, top: 1215, textAlign: "center", color: "#fff", fontWeight: 800 }}>
      <div style={{ fontSize: 158, lineHeight: 1.12, ...stroke }}>
        <span style={{ color: C.pinkSoft }}>ਮਹਿੰਗਾ</span> ਲੈਂਜ਼ =
        <br />
        ਸਹੀ ਲੈਂਜ਼?
      </div>
      <div style={{ fontSize: 50, marginTop: 14, color: "#e8eefc", ...stroke, WebkitTextStroke: "8px rgba(2,10,28,0.95)" }}>
        ਮੋਤੀਏ ਦੇ ਆਪ੍ਰੇਸ਼ਨ ਤੋਂ ਪਹਿਲਾਂ ਜ਼ਰੂਰ ਦੇਖੋ
      </div>
    </div>
    {/* logo */}
    <div style={{ position: "absolute", bottom: 50, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#fff", borderRadius: 22, padding: "18px 34px", boxShadow: "0 10px 30px rgba(0,0,0,0.4)" }}>
        <Img src={staticFile("logo.png")} style={{ width: 470, display: "block" }} />
      </div>
    </div>
  </AbsoluteFill>
);

import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { C, FONT, SHOW_TEXT, clamp } from "./theme";
import { Dust, Headline, Shot } from "./ui";

const ease = Easing.bezier(0.16, 1, 0.3, 1);

/* ================= shared drawings ================= */

/** Close-up human eye. `cloud` = cataract haze over the pupil (0..1). */
const Eye: React.FC<{ cx?: number; cy?: number; s?: number; cloud?: number; id?: string }> = ({
  cx = 540,
  cy = 960,
  s = 1,
  cloud = 0,
  id = "e",
}) => {
  const frame = useCurrentFrame();
  const R = 200;
  const pupil = 72 + Math.sin(frame / 25) * 3;
  return (
    <g transform={`translate(${cx} ${cy}) scale(${s})`}>
      <defs>
        <radialGradient id={`${id}sk`} cx="50%" cy="50%" r="60%">
          <stop offset="0%" stopColor="#8a5a43" />
          <stop offset="100%" stopColor="#2a160e" />
        </radialGradient>
        <radialGradient id={`${id}sc`} cx="50%" cy="45%" r="60%">
          <stop offset="0%" stopColor="#fbf6f2" />
          <stop offset="80%" stopColor="#e6d6cc" />
          <stop offset="100%" stopColor="#b99a8c" />
        </radialGradient>
        <radialGradient id={`${id}ir`} cx="50%" cy="50%" r="50%">
          <stop offset="30%" stopColor="#c98a3c" />
          <stop offset="70%" stopColor="#6b3a17" />
          <stop offset="100%" stopColor="#2a1406" />
        </radialGradient>
        <radialGradient id={`${id}cl`} cx="45%" cy="45%" r="55%">
          <stop offset="0%" stopColor="#ffffff" stopOpacity={0.95} />
          <stop offset="70%" stopColor="#dfe8ee" stopOpacity={0.8} />
          <stop offset="100%" stopColor="#c7d3dc" stopOpacity={0} />
        </radialGradient>
        <clipPath id={`${id}clip`}>
          <path d="M -470 0 Q 0 -420 470 0 Q 0 400 -470 0 Z" />
        </clipPath>
      </defs>
      <rect x={-1400} y={-1400} width={2800} height={2800} fill={`url(#${id}sk)`} />
      {/* crease lines */}
      <path d="M -500 -60 Q 0 -500 500 -60" fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={10} />
      <path d="M -480 70 Q 0 440 480 70" fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={6} />
      <g clipPath={`url(#${id}clip)`}>
        <rect x={-500} y={-450} width={1000} height={900} fill={`url(#${id}sc)`} />
        <circle r={R} fill={`url(#${id}ir)`} />
        {new Array(120).fill(0).map((_, i) => {
          const a = (i / 120) * Math.PI * 2;
          const r0 = 80 + random(`f${i}`) * 20;
          const r1 = 150 + random(`g${i}`) * 48;
          return (
            <line
              key={i}
              x1={Math.cos(a) * r0}
              y1={Math.sin(a) * r0}
              x2={Math.cos(a) * r1}
              y2={Math.sin(a) * r1}
              stroke={random(`c${i}`) > 0.5 ? "#e8a95a" : "#4a2208"}
              strokeWidth={2 + random(`w${i}`) * 3}
              opacity={0.55}
            />
          );
        })}
        <circle r={R} fill="none" stroke="#1a0b03" strokeWidth={14} />
        <circle r={pupil} fill="#050302" />
        <circle r={pupil * 1.05} fill={`url(#${id}cl)`} opacity={cloud} />
        <ellipse cx={-70} cy={-80} rx={46} ry={30} fill="#fff" opacity={0.85} />
        <ellipse cx={60} cy={70} rx={14} ry={9} fill="#fff" opacity={0.5} />
        {/* lid shadow */}
        <path d="M -470 0 Q 0 -420 470 0 L 470 -420 L -470 -420 Z" fill="rgba(0,0,0,0.0)" />
        <path d="M -470 -10 Q 0 -400 470 -10" fill="none" stroke="rgba(40,20,10,0.45)" strokeWidth={60} />
      </g>
      <path d="M -470 0 Q 0 -420 470 0" fill="none" stroke="#1b0c06" strokeWidth={9} />
      {/* lashes */}
      {new Array(26).fill(0).map((_, i) => {
        const t = i / 25;
        const x = -440 + t * 880;
        const y = -((1 - (2 * t - 1) ** 2) * 205) - 5;
        return <path key={i} d={`M ${x} ${y} q ${(t - 0.5) * 40} -40 ${(t - 0.5) * 70} -58`} stroke="#120804" strokeWidth={6} fill="none" strokeLinecap="round" />;
      })}
    </g>
  );
};

type IolKind = "mono" | "toric" | "multi";

/** Intraocular lens: glassy optic + two C-loop haptics. */
const Iol: React.FC<{ x: number; y: number; s?: number; kind?: IolKind; rot?: number; glow?: string }> = ({
  x,
  y,
  s = 1,
  kind = "mono",
  rot = 0,
  glow = C.sky,
}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <defs>
      <radialGradient id={`opt${kind}`} cx="40%" cy="35%" r="70%">
        <stop offset="0%" stopColor="#ffffff" stopOpacity={0.75} />
        <stop offset="60%" stopColor="#cfe8ff" stopOpacity={0.25} />
        <stop offset="100%" stopColor="#9cc9f0" stopOpacity={0.5} />
      </radialGradient>
      <filter id={`ig${kind}`}>
        <feGaussianBlur stdDeviation="10" />
      </filter>
    </defs>
    <circle r={110} fill={glow} opacity={0.25} filter={`url(#ig${kind})`} />
    <path d="M 70 -80 C 160 -150 240 -60 190 40" fill="none" stroke="rgba(230,243,255,0.85)" strokeWidth={10} strokeLinecap="round" />
    <path d="M -70 80 C -160 150 -240 60 -190 -40" fill="none" stroke="rgba(230,243,255,0.85)" strokeWidth={10} strokeLinecap="round" />
    <circle r={100} fill={`url(#opt${kind})`} stroke="rgba(255,255,255,0.9)" strokeWidth={4} />
    {kind === "multi" &&
      [25, 42, 58, 72, 85].map((r) => <circle key={r} r={r} fill="none" stroke="rgba(255,255,255,0.55)" strokeWidth={2.5} />)}
    {kind === "toric" &&
      [-1, 1].map((sg) => (
        <g key={sg}>
          {[0, 1, 2].map((k) => (
            <circle key={k} cx={sg * (62 + k * 12)} cy={0} r={5} fill="#ffffff" />
          ))}
        </g>
      ))}
    <ellipse cx={-38} cy={-42} rx={30} ry={16} fill="#fff" opacity={0.7} transform="rotate(-35 -38 -42)" />
  </g>
);

const Chip: React.FC<{ text: string; color: string; start: number; size?: number }> = ({ text, color, start, size = 40 }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: size,
        color: "#fff",
        padding: "14px 28px",
        borderRadius: 999,
        background: `${color}33`,
        border: `2px solid ${color}`,
        opacity: interpolate(frame, [start, start + 10], [0, 1], clamp),
        scale: interpolate(frame, [start, start + 14], [0.7, 1], { ...clamp, easing: ease }),
      }}
    >
      {text}
    </div>
  );
};

const Row: React.FC<{ top: number; children: React.ReactNode }> = ({ top, children }) => (
  <div style={{ position: "absolute", top, left: 60, right: 60, display: "flex", flexWrap: "wrap", gap: 20, justifyContent: "center" }}>
    {children}
  </div>
);

const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
    {children}
  </svg>
);

/* ================= 1. Hook ================= */
export const HookScene: React.FC = () => (
  <Shot bg={C.bg} push={0.14}>
    <Svg>
      <Eye cloud={0.9} s={1.05} id="h" />
    </Svg>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,11,24,0.92) 0%, rgba(5,11,24,0) 28%, rgba(5,11,24,0) 70%, rgba(5,11,24,0.92) 100%)" }} />
    <Headline segs={[{ t: "Cataract surgery\nplanned?\n" }, { t: "Choose the lens wisely.", c: C.pinkSoft }]} />
  </Shot>
);

/* ================= 2. What is an IOL ================= */
export const IolScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const cloud = interpolate(frame, [d * 0.15, d * 0.45], [0.9, 0], clamp);
  const t = interpolate(frame, [d * 0.35, d * 0.85], [0, 1], { ...clamp, easing: ease });
  return (
    <Shot bg={C.bg} push={0.06}>
      <Svg>
        <Eye cloud={cloud} s={1.05} id="i" />
        <Iol x={540} y={interpolate(t, [0, 1], [1500, 960])} s={interpolate(t, [0, 1], [1.4, 0.62])} rot={interpolate(t, [0, 1], [-40, 0])} />
      </Svg>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,11,24,0.92) 0%, rgba(5,11,24,0) 28%, rgba(5,11,24,0) 72%, rgba(5,11,24,0.85) 100%)" }} />
      <Row top={1330}>
        <Chip text="Cloudy lens out" color={C.amber} start={10} />
        <Chip text="New IOL in" color={C.sky} start={Math.round(d * 0.45)} />
      </Row>
      <Headline segs={[{ t: "A new artificial lens:\n" }, { t: "the IOL", c: C.sky }]} />
    </Shot>
  );
};

/* ================= 3. Lens types ================= */
export const TypesScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const lenses: { kind: IolKind; label: string; price: string; x: number }[] = [
    { kind: "mono", label: "Monofocal", price: "₹", x: 200 },
    { kind: "toric", label: "Toric", price: "₹₹", x: 540 },
    { kind: "multi", label: "Multifocal", price: "₹₹₹", x: 880 },
  ];
  const strike = interpolate(frame, [d * 0.62, d * 0.75], [0, 1], { ...clamp, easing: ease });
  return (
    <Shot bg="radial-gradient(circle at 50% 50%, #112a52 0%, #050b18 75%)">
      <Dust />
      <Svg>
        {lenses.map((l, i) => {
          const o = interpolate(frame, [6 + i * 12, 18 + i * 12], [0, 1], clamp);
          const bob = Math.sin((frame + i * 20) / 18) * 12;
          return (
            <g key={l.kind} opacity={o}>
              <Iol x={l.x} y={860 + bob} s={0.62} kind={l.kind} rot={-20 + i * 15} />
              <text x={l.x} y={1060} textAnchor="middle" fill="#fff" fontFamily={FONT} fontWeight={800} fontSize={42}>
                {l.label}
              </text>
              <text x={l.x} y={1120} textAnchor="middle" fill={C.amber} fontFamily={FONT} fontWeight={800} fontSize={40}>
                {l.price}
              </text>
            </g>
          );
        })}
      </Svg>
      <div
        style={{
          position: "absolute",
          top: 1220,
          width: "100%",
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 800,
          fontSize: 54,
          color: "#fff",
          opacity: interpolate(frame, [d * 0.45, d * 0.55], [0, 1], clamp),
        }}
      >
        <span style={{ position: "relative", display: "inline-block" }}>
          Most expensive = best
          <span
            style={{
              position: "absolute",
              left: -10,
              top: "52%",
              height: 8,
              borderRadius: 4,
              background: C.pink,
              width: `${strike * 104}%`,
            }}
          />
        </span>
      </div>
      <Headline segs={[{ t: "Many lens types.\n" }, { t: "Pricier ≠ right for you", c: C.pinkSoft }]} />
    </Shot>
  );
};

/* ================= 4. Retina / glaucoma ================= */
export const RetinaScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const vessels = [
    "M 690 900 C 600 820 480 780 330 800",
    "M 690 900 C 620 760 520 700 380 690",
    "M 690 920 C 600 1000 480 1050 330 1040",
    "M 690 920 C 620 1080 520 1140 400 1180",
    "M 700 890 C 760 780 800 720 830 640",
    "M 700 930 C 770 1040 800 1110 830 1200",
    "M 480 780 C 440 840 420 880 400 930",
    "M 470 1050 C 430 1000 410 980 380 960",
  ];
  return (
    <Shot bg="#000">
      <Svg>
        <defs>
          <radialGradient id="fund" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#e2793a" />
            <stop offset="70%" stopColor="#b2411c" />
            <stop offset="100%" stopColor="#3a0c04" />
          </radialGradient>
          <radialGradient id="disc" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#fff4d0" />
            <stop offset="100%" stopColor="#f0a85a" />
          </radialGradient>
          <filter id="sb">
            <feGaussianBlur stdDeviation="2" />
          </filter>
        </defs>
        <circle cx={540} cy={920} r={430} fill="url(#fund)" />
        <g filter="url(#sb)">
          {vessels.map((v, i) => (
            <path key={i} d={v} fill="none" stroke="#7a1606" strokeWidth={i < 4 ? 12 : 8} strokeLinecap="round" opacity={0.85} />
          ))}
        </g>
        <circle cx={695} cy={910} r={62} fill="url(#disc)" />
        <circle cx={700} cy={910} r={28} fill="#fffbe8" opacity={0.8} />
        <circle cx={470} cy={925} r={34} fill="#6a1a08" opacity={0.6} />
        {/* exam scan ring */}
        <circle
          cx={540}
          cy={920}
          r={interpolate(frame % 45, [0, 45], [60, 430])}
          fill="none"
          stroke={C.sky}
          strokeWidth={4}
          opacity={interpolate(frame % 45, [0, 45], [0.8, 0])}
        />
        <circle cx={540} cy={920} r={430} fill="none" stroke="rgba(255,255,255,0.15)" strokeWidth={3} />
      </Svg>
      <Row top={1340}>
        <Chip text="Retina problem" color={C.amber} start={12} />
        <Chip text="Glaucoma" color={C.amber} start={22} />
      </Row>
      <Row top={1440}>
        <Chip text="Monofocal often better" color={C.green} start={Math.round(d * 0.55)} size={44} />
      </Row>
      <Headline segs={[{ t: "Retina or glaucoma\nissue? " }, { t: "Simpler\ncan be better.", c: C.greenSoft }]} top={200} />
    </Shot>
  );
};

/* ================= 5. Toric for astigmatism ================= */
export const ToricScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const sharp = interpolate(frame, [d * 0.45, d * 0.75], [0, 1], { ...clamp, easing: ease });
  const rows = ["E", "F P", "T O Z", "L P E D"];
  return (
    <Shot bg="radial-gradient(circle at 50% 50%, #0f2547 0%, #050b18 75%)">
      <div
        style={{
          position: "absolute",
          top: 560,
          left: 190,
          width: 700,
          height: 560,
          borderRadius: 30,
          background: "#f6f7f9",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 14,
          boxShadow: "0 30px 80px rgba(0,0,0,0.5)",
        }}
      >
        <svg width={0} height={0}>
          <filter id="astig">
            <feGaussianBlur stdDeviation={`${(1 - sharp) * 10} ${(1 - sharp) * 1.5}`} />
          </filter>
        </svg>
        {rows.map((r, i) => (
          <div
            key={r}
            style={{
              fontFamily: FONT,
              fontWeight: 800,
              fontSize: [150, 100, 72, 52][i],
              letterSpacing: [0, 20, 16, 12][i],
              color: "#0a1d3d",
              filter: "url(#astig)",
              lineHeight: 1,
            }}
          >
            {r}
          </div>
        ))}
      </div>
      <Svg>
        <g opacity={interpolate(frame, [d * 0.2, d * 0.35], [0, 1], clamp)}>
          <Iol x={540} y={1300} s={0.55} kind="toric" rot={interpolate(frame, [d * 0.25, d * 0.6], [-60, 0], { ...clamp, easing: ease })} glow={C.pink} />
          <line x1={360} y1={1300} x2={720} y2={1300} stroke={C.pinkSoft} strokeWidth={3} strokeDasharray="10 10" opacity={0.8} />
        </g>
      </Svg>
      <Row top={1395}>
        <Chip text="Less dependence on glasses" color={C.green} start={Math.round(d * 0.7)} />
      </Row>
      <Headline segs={[{ t: "High cylinder number?\n" }, { t: "A toric lens", c: C.pinkSoft }, { t: " can help" }]} />
    </Shot>
  );
};

/* ================= 6. Night driving: glare & halos ================= */
export const NightScene: React.FC = () => {
  const frame = useCurrentFrame();
  const lights = [
    { x: 470, y: 1060, r: 18, c: "#f4fbff" },
    { x: 560, y: 1060, r: 18, c: "#f4fbff" },
    { x: 250, y: 760, r: 14, c: "#ffb347" },
    { x: 820, y: 700, r: 14, c: "#ffb347" },
    { x: 660, y: 880, r: 9, c: "#ffb347" },
    { x: 380, y: 900, r: 9, c: "#ffb347" },
  ];
  return (
    <Shot bg="linear-gradient(180deg, #02040a 0%, #07101f 55%, #0b0b0e 100%)">
      <Svg>
        <defs>
          <filter id="bl">
            <feGaussianBlur stdDeviation="14" />
          </filter>
        </defs>
        {/* road */}
        <path d="M 515 1000 L 565 1000 L 1080 1920 L 0 1920 Z" fill="#14161b" />
        {new Array(6).fill(0).map((_, i) => {
          const p = ((i / 6 + frame / 60) % 1) ** 2;
          const y = 1010 + p * 900;
          const w = 3 + p * 22;
          return <rect key={i} x={540 - w / 2} y={y} width={w} height={10 + p * 120} fill="#d9d9d9" opacity={0.7} />;
        })}
        {lights.map((l, i) => {
          const pulse = 1 + Math.sin(frame / 10 + i) * 0.08;
          return (
            <g key={i}>
              <circle cx={l.x} cy={l.y} r={l.r * 6 * pulse} fill={l.c} opacity={0.35} filter="url(#bl)" />
              <circle cx={l.x} cy={l.y} r={l.r * 5.5 * pulse} fill="none" stroke={l.c} strokeWidth={5} opacity={0.55} />
              <circle cx={l.x} cy={l.y} r={l.r * 7 * pulse} fill="none" stroke={l.c} strokeWidth={2} opacity={0.3} />
              {new Array(8).fill(0).map((_, k) => {
                const a = (k / 8) * Math.PI * 2 + frame / 200;
                const len = l.r * (k % 2 ? 4 : 8);
                return <line key={k} x1={l.x} y1={l.y} x2={l.x + Math.cos(a) * len} y2={l.y + Math.sin(a) * len} stroke={l.c} strokeWidth={2} opacity={0.7} />;
              })}
              <circle cx={l.x} cy={l.y} r={l.r} fill="#fff" />
            </g>
          );
        })}
        {/* windscreen / dashboard */}
        <path d="M 0 1560 Q 540 1440 1080 1560 L 1080 1920 L 0 1920 Z" fill="#050608" />
        {new Array(60).fill(0).map((_, i) => (
          <circle key={i} cx={random(`rx${i}`) * 1080} cy={300 + random(`ry${i}`) * 1200} r={2 + random(`rr${i}`) * 5} fill="rgba(200,220,255,0.25)" />
        ))}
      </Svg>
      <Row top={1300}>
        <Chip text="Glare" color={C.amber} start={14} />
        <Chip text="Halos" color={C.amber} start={24} />
      </Row>
      <Headline segs={[{ t: "Drive a lot at night?\n" }, { t: "Glare & halos matter.", c: C.amber }]} />
    </Shot>
  );
};

/* ================= 7. Lifestyle-based choice ================= */
const Card: React.FC<{ i: number; title: string; sub: string; children: React.ReactNode }> = ({ i, title, sub, children }) => {
  const frame = useCurrentFrame();
  const st = 10 + i * 30;
  return (
    <div
      style={{
        width: 880,
        height: 230,
        borderRadius: 36,
        background: "linear-gradient(135deg, rgba(255,255,255,0.12), rgba(255,255,255,0.04))",
        border: "2px solid rgba(255,255,255,0.18)",
        display: "flex",
        alignItems: "center",
        padding: "0 46px",
        gap: 40,
        opacity: interpolate(frame, [st, st + 12], [0, 1], clamp),
        translate: interpolate(frame, [st, st + 18], ["120px 0px", "0px 0px"], { ...clamp, easing: ease }),
      }}
    >
      <svg viewBox="-80 -80 160 160" width={150} height={150}>
        {children}
      </svg>
      <div style={{ fontFamily: FONT, color: "#fff" }}>
        <div style={{ fontWeight: 800, fontSize: 52 }}>{title}</div>
        <div style={{ fontWeight: 600, fontSize: 32, color: "rgba(255,255,255,0.7)", marginTop: 6 }}>{sub}</div>
      </div>
    </div>
  );
};

export const LifestyleScene: React.FC<{ bg?: string }> = ({ bg = "radial-gradient(circle at 50% 40%, #12305e 0%, #050b18 75%)" }) => (
  <Shot bg={bg}>
    <div style={{ position: "absolute", top: 640, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 36 }}>
      <Card i={0} title="Eye check-up" sub="Retina, pressure, cylinder">
        <path d="M -70 0 Q 0 -60 70 0 Q 0 60 -70 0 Z" fill="none" stroke={C.sky} strokeWidth={8} />
        <circle r={24} fill={C.sky} />
      </Card>
      <Card i={1} title="Your work" sub="Reading, screens, fine work">
        <rect x={-62} y={-48} width={124} height={80} rx={8} fill="none" stroke={C.pinkSoft} strokeWidth={8} />
        <line x1={-30} y1={56} x2={30} y2={56} stroke={C.pinkSoft} strokeWidth={8} strokeLinecap="round" />
      </Card>
      <Card i={2} title="Daily routine" sub="Driving, outdoors, night">
        <circle r={58} fill="none" stroke={C.amber} strokeWidth={8} />
        <circle r={14} fill={C.amber} />
        <line x1={0} y1={14} x2={0} y2={58} stroke={C.amber} strokeWidth={8} />
        <line x1={-14} y1={0} x2={-56} y2={-14} stroke={C.amber} strokeWidth={8} />
        <line x1={14} y1={0} x2={56} y2={-14} stroke={C.amber} strokeWidth={8} />
      </Card>
    </div>
    {SHOW_TEXT ? <Headline segs={[{ t: "Your lens should match\n" }, { t: "your eyes & your life", c: C.sky }]} /> : null}
  </Shot>
);

/* ================= 8. The right lens ================= */
export const RightScene: React.FC = () => {
  const frame = useCurrentFrame();
  const chk = interpolate(frame, [25, 50], [0, 1], { ...clamp, easing: ease });
  return (
    <Shot bg={C.bg} push={0.1}>
      <Svg>
        <Eye cloud={0} s={1.05} id="r" />
        <g opacity={chk} transform={`translate(820 640) scale(${0.6 + chk * 0.4})`}>
          <circle r={84} fill={C.green} />
          <path d="M -38 0 L -10 30 L 42 -28" fill="none" stroke="#fff" strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" />
        </g>
      </Svg>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,11,24,0.92) 0%, rgba(5,11,24,0) 28%, rgba(5,11,24,0) 72%, rgba(5,11,24,0.85) 100%)" }} />
      <Headline segs={[{ t: "The right lens is right\nfor " }, { t: "YOUR eyes", c: C.greenSoft }, { t: " —\nnot just the priciest" }]} />
    </Shot>
  );
};

/* ================= 9. CTA ================= */
export const CtaScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const word = "LENS";
  const typed = Math.floor(interpolate(frame, [d * 0.55, d * 0.78], [0, word.length], clamp));
  const sent = frame > d * 0.84;
  return (
    <Shot bg="radial-gradient(circle at 50% 50%, #3a0c1e 0%, #050b18 75%)" push={0.04}>
      <Dust color="rgba(255,111,143,0.45)" />
      <Svg>
        <Iol x={540} y={860} s={0.9} kind="multi" rot={Math.sin(frame / 30) * 10} glow={C.pink} />
        {sent &&
          new Array(10).fill(0).map((_, i) => {
            const t = frame - d * 0.84;
            const x = 300 + random(`hx${i}`) * 480;
            const y = 1220 - t * (10 + random(`hy${i}`) * 12);
            return <circle key={i} cx={x} cy={y} r={10 + random(`hr${i}`) * 10} fill={C.pinkSoft} opacity={Math.max(0, 1 - t / 25)} />;
          })}
      </Svg>
      <div
        style={{
          position: "absolute",
          top: 1180,
          left: 90,
          right: 90,
          height: 130,
          borderRadius: 65,
          background: "rgba(255,255,255,0.1)",
          border: "2px solid rgba(255,255,255,0.3)",
          display: "flex",
          alignItems: "center",
          padding: "0 44px",
          fontFamily: FONT,
          fontSize: 54,
          fontWeight: 800,
          color: "#fff",
          justifyContent: "space-between",
          opacity: interpolate(frame, [10, 22], [0, 1], clamp),
        }}
      >
        <span>
          {typed === 0 ? <span style={{ color: "rgba(255,255,255,0.45)", fontWeight: 600 }}>Add a comment…</span> : word.slice(0, typed)}
          {!sent && frame % 20 < 10 ? <span style={{ color: C.pink }}>|</span> : null}
        </span>
        <span style={{ color: typed === word.length ? "#4da3ff" : "rgba(255,255,255,0.35)", fontSize: 40 }}>Post</span>
      </div>
      <Headline segs={[{ t: "Questions to ask before\nchoosing your lens?\n" }, { t: "Comment “LENS”", c: C.pinkSoft }]} />
    </Shot>
  );
};

/* ================= 10. End card ================= */
export const EndScene: React.FC = () => {
  const frame = useCurrentFrame();
  const line = (i: number) => ({
    opacity: interpolate(frame, [8 + i * 5, 18 + i * 5], [0, 1], clamp),
    translate: interpolate(frame, [8 + i * 5, 22 + i * 5], ["0px 24px", "0px 0px"], { ...clamp, easing: ease }),
  });
  const docs = [
    { src: "dr-rs.png", name: "Dr. R.S. Bajwa", sub: "Phaco Surgeon · 40+ yrs" },
    { src: "dr-suraj.png", name: "Dr. Suraj Bajwa", sub: "Phaco & Retina Specialist" },
  ];
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #ffffff 0%, #eef2f8 100%)", alignItems: "center", fontFamily: FONT }}>
      <Img src={staticFile("logo.png")} style={{ width: 760, marginTop: 230, ...line(0) }} />
      <div style={{ ...line(1), marginTop: 26, fontSize: 44, fontWeight: 700, color: C.pink }}>Eye Care · Cataract · Premium IOL</div>
      <div style={{ display: "flex", gap: 30, marginTop: 50 }}>
        {docs.map((d, i) => (
          <div key={d.src} style={{ ...line(2 + i), width: 440, borderRadius: 36, overflow: "hidden", background: C.navy, display: "flex", flexDirection: "column", alignItems: "center" }}>
            <Img src={staticFile(d.src)} style={{ width: 440, height: 440, objectFit: "cover", objectPosition: "top", background: "linear-gradient(180deg,#1b3566,#0a1d3d)" }} />
            <div style={{ padding: "22px 10px 26px", textAlign: "center", color: "#fff" }}>
              <div style={{ fontSize: 40, fontWeight: 800 }}>{d.name}</div>
              <div style={{ fontSize: 28, fontWeight: 600, opacity: 0.8, marginTop: 4 }}>{d.sub}</div>
            </div>
          </div>
        ))}
      </div>
      <div style={{ ...line(4), marginTop: 54, fontSize: 36, fontWeight: 600, color: "#1f2a44", textAlign: "center", lineHeight: 1.4 }}>
        377, Qadian Road, Urban Estate
        <br />
        Batala, Punjab
      </div>
      <div style={{ ...line(5), marginTop: 30, fontSize: 56, fontWeight: 800, color: "#fff", background: C.pink, padding: "18px 50px", borderRadius: 999 }}>
        Call 98140 99455
      </div>
      <div style={{ ...line(6), marginTop: 26, fontSize: 32, fontWeight: 600, color: "#55607a" }}>bajwahospital.in</div>
    </AbsoluteFill>
  );
};

export const W = 1080;
export const H = 1920;
export const FPS = 30;

// Bajwa Hospital (Batala) brand: navy + pink-red, from bajwahospital.in
export const C = {
  bg: "#050b18",
  navy: "#0a1d3d",
  navyDeep: "#021c47",
  pink: "#e71d4e",
  pinkSoft: "#ff6f8f",
  green: "#22b35e",
  greenSoft: "#7ef0a8",
  sky: "#8fd0ff",
  amber: "#f2c14e",
  text: "#ffffff",
};

export const FONT = "Inter, 'Inter Display', system-ui, sans-serif";

export const clamp = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

/** On-screen headlines & subtitles. Off: footage plays clean, like the reference reel. */
export const SHOW_TEXT = false;

/** Punjabi (Gurmukhi) captions timed to the voiceover. */
export const SHOW_CAPTIONS = true;
